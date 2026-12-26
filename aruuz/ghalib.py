"""
Ghalib's divan as a scanned corpus.

    divan()                 the dataset (aruuz/data/ghalib/divan.json)
    index()                 one summary row per ghazal (bahr, fit, rhyme)
    ghazal(number)          full classical view of one ghazal, with blame
                            for lines that miss the ghazal's bahr
    engine_fingerprint()    hash of the engine's code and dictionary; caches
                            built by another engine version are ignored

The summary index is committed (aruuz/data/ghalib/index.json) so listing
pages load at once; it records the fingerprint it was built with and is
rebuilt by scripts/precompute_ghalib.py. Full views are built on demand and
cached in memory and in aruuz/data/ghalib/cache/ (not committed).
"""
import hashlib
import json
import os
import threading
from collections import OrderedDict
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

PACKAGE_DIR = Path(__file__).resolve().parent
DATA_DIR = PACKAGE_DIR / "data" / "ghalib"
DIVAN_PATH = DATA_DIR / "divan.json"
INDEX_PATH = DATA_DIR / "index.json"
CACHE_DIR = DATA_DIR / "cache"

_MEMORY_LIMIT = 64
_memory: "OrderedDict[int, Dict[str, Any]]" = OrderedDict()
_lock = threading.Lock()


# Files that do not change how a line scans (kept out of the fingerprint so
# editing them does not throw the scan cache away).
_NOT_ENGINE = {"ghalib.py", "poets.py", "feedback.py", "prosody_atlas.py", "utils/meter_summaries.py", "utils/logging_config.py"}


@lru_cache(maxsize=1)
def engine_fingerprint() -> str:
    """Short hash of every engine source file, the dictionary's contents and the divan text.
    Computed once per process: restart the server after changing the engine."""
    h = hashlib.sha1()
    for path in sorted(PACKAGE_DIR.rglob("*.py")):
        rel = path.relative_to(PACKAGE_DIR)
        if "data" in rel.parts or rel.as_posix() in _NOT_ENGINE:
            continue
        h.update(path.relative_to(PACKAGE_DIR).as_posix().encode())
        h.update(path.read_bytes().replace(b"\r\n", b"\n"))
    db = PACKAGE_DIR / "database" / "aruuz_nigar.db"
    if db.exists():
        h.update(db.read_bytes())  # ~10 MB, ~40 ms once per process; size alone misses same-size edits
    if DIVAN_PATH.exists():  # an edit to the verse text also invalidates its scans
        h.update(DIVAN_PATH.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:12]


@lru_cache(maxsize=1)
def divan() -> Dict[str, Any]:
    return json.loads(DIVAN_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _by_number() -> Dict[int, Dict[str, Any]]:
    return {g["number"]: g for g in divan()["ghazals"]}


def lines_of(g: Dict[str, Any]) -> List[str]:
    return [m for sher in g["shers"] for m in sher]


def _rhyme(lines: List[str]) -> Optional[Dict[str, Any]]:
    from aruuz.rhyme.radeef import check_radeef
    from aruuz.rhyme.kafiya import check_kafiya

    try:
        text = "\n".join(lines)
        rad = check_radeef(text, has_matla=True)
        kaf = check_kafiya(text, radeef_result=rad, has_matla=True)
    except Exception:
        return None
    return {
        "radeef": rad.get("detected_radeef") or "",
        "radeef_pass": bool(rad.get("pass")),
        "qafiya_suffix": kaf.get("reference_suffix_script") or "",
        "qafiya_words": {
            str(r["line_no"] - 1): {"word": r.get("word"), "status": r.get("status")}
            for r in kaf.get("results", []) if r.get("word")
        },
    }


def build_ghazal(number: int) -> Dict[str, Any]:
    """Scan one ghazal from scratch (no caches)."""
    from aruuz.utils.taqti_view import build_poem_view
    from aruuz.utils.meter_blame import blame_line
    from aruuz.meter_families import bahr_family

    g = _by_number()[number]
    lines = lines_of(g)
    view = build_poem_view(lines)
    dom = view["dominant"]
    if dom:
        for text, line in zip(lines, view["lines"]):
            if not line.get("fits_dominant"):
                try:
                    line["blame"] = blame_line(text, dom["meter_name"])
                except Exception:
                    line["blame"] = None
    family = bahr_family(dom["meter_name"]) if dom else ("", "")
    fit = sum(1 for l in view["lines"] if l.get("fits_dominant"))
    return {
        "number": number,
        "radeef_section": g["radeef_section"],
        "matla": g["shers"][0],
        "num_shers": len(g["shers"]),
        "num_lines": len(lines),
        "meter_name": dom["meter_name"] if dom else None,
        "meter_roman": dom["meter_roman"] if dom else None,
        "bahr": family[0],
        "size": family[1],
        "feet": [f["name"] for f in dom["feet"]] if dom else [],
        "lines_fit": fit,
        "lines_scanned": sum(1 for l in view["lines"] if l.get("scanned")),
        "rhyme": _rhyme(lines),
        "notes": g.get("notes", []),
        "view": view,
        "engine": engine_fingerprint(),
    }


def summary_of(full: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in full.items() if k not in ("view", "notes")}


def ghazal(number: int) -> Optional[Dict[str, Any]]:
    """Full view of one ghazal, from memory, disk cache, or a fresh scan."""
    if number not in _by_number():
        return None
    fp = engine_fingerprint()
    with _lock:
        hit = _memory.get(number)
        if hit is not None and hit.get("engine") == fp:
            _memory.move_to_end(number)
            return hit
    path = CACHE_DIR / f"{number}.json"
    full = None
    if path.exists():
        try:
            cached = json.loads(path.read_text(encoding="utf-8"))
            if cached.get("engine") == fp:
                full = cached
        except (OSError, ValueError):
            full = None
    if full is None:
        # one build per ghazal at a time: a second request waits for the first
        with _build_lock(number):
            with _lock:
                hit = _memory.get(number)
            if hit is not None and hit.get("engine") == fp:
                return hit
            full = build_ghazal(number)
            _write_atomic(path, json.dumps(full, ensure_ascii=False, separators=(",", ":")))
    with _lock:
        _memory[number] = full
        while len(_memory) > _MEMORY_LIMIT:
            _memory.popitem(last=False)
    return full


_build_locks: Dict[int, threading.Lock] = {}


def _build_lock(number: int) -> threading.Lock:
    with _lock:
        return _build_locks.setdefault(number, threading.Lock())


def _write_atomic(path: Path, text: str) -> None:
    """Write via a temp file and rename, so a reader never sees half a file."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, path)
    except OSError:
        pass  # read-only install: the memory cache still works


@lru_cache(maxsize=1)
def _committed_index() -> Dict[str, Any]:
    if INDEX_PATH.exists():
        return json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    return {"engine": None, "ghazals": []}


def index() -> Dict[str, Any]:
    """
    Summary rows for all ghazals plus corpus totals.

    "stale" is true when the committed index was built by a different
    engine version; rows are still usable for browsing.
    """
    data = _committed_index()
    rows = data.get("ghazals", [])
    lines = sum(r["num_lines"] for r in rows) or 1
    return {
        "source": divan()["source"],
        "engine": data.get("engine"),
        "stale": data.get("engine") != engine_fingerprint(),
        "totals": {
            "ghazals": len(rows),
            "shers": sum(r["num_shers"] for r in rows),
            "lines": sum(r["num_lines"] for r in rows),
            "lines_fit": sum(r["lines_fit"] for r in rows),
            "fit_rate": round(sum(r["lines_fit"] for r in rows) / lines, 4),
        },
        "ghazals": rows,
    }


def write_index(full_views: List[Dict[str, Any]]) -> None:
    rows = sorted((summary_of(f) for f in full_views), key=lambda r: r["number"])
    INDEX_PATH.write_text(
        json.dumps({"engine": engine_fingerprint(), "ghazals": rows}, ensure_ascii=False, indent=0),
        encoding="utf-8",
    )
    _committed_index.cache_clear()
