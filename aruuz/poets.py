"""
Other poets' ghazals as scanned corpora (Iqbal, Mir, Dagh, ...).

Each poet lives in aruuz/data/poets/<slug>/: divan.json (from
scripts/import_rekhta_poets.py), index.json (committed summary rows, rebuilt by
scripts/precompute_poets.py) and cache/ (full views, not committed). The views
have the same shape as Ghalib's (aruuz/ghalib.py), so the studio reuses its
ghazal pages.

    poets()                 one row per poet with totals
    index(slug)             summary rows for one poet's ghazals
    ghazal(slug, number)    full classical view of one ghazal
"""
import hashlib
import json
import threading
from collections import OrderedDict
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

from aruuz import ghalib

DATA_DIR = Path(__file__).resolve().parent / "data" / "poets"
_MEMORY_LIMIT = 64
_memory: "OrderedDict[tuple, Dict[str, Any]]" = OrderedDict()
_lock = threading.Lock()


def slugs() -> List[str]:
    if not DATA_DIR.exists():
        return []
    return sorted(p.name for p in DATA_DIR.iterdir() if (p / "divan.json").exists())


def _valid(slug: str) -> bool:
    return slug in slugs()


@lru_cache(maxsize=32)
def divan(slug: str) -> Dict[str, Any]:
    return json.loads((DATA_DIR / slug / "divan.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=32)
def fingerprint(slug: str) -> str:
    """The engine's fingerprint plus this poet's text."""
    h = hashlib.sha1(ghalib.engine_fingerprint().encode())
    h.update((DATA_DIR / slug / "divan.json").read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:12]


def _by_number(slug: str) -> Dict[int, Dict[str, Any]]:
    return {g["number"]: g for g in divan(slug)["ghazals"]}


def build_ghazal(slug: str, number: int) -> Dict[str, Any]:
    """Scan one ghazal from scratch, in the shape of ghalib.build_ghazal."""
    from aruuz.utils.taqti_view import build_poem_view
    from aruuz.utils.meter_blame import blame_line
    from aruuz.meter_families import bahr_family

    g = _by_number(slug)[number]
    lines = ghalib.lines_of(g)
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
    return {
        "poet": slug,
        "number": number,
        "radeef_section": g.get("radeef_section", ""),
        "title": g.get("title", ""),
        "matla": g["shers"][0],
        "num_shers": len(g["shers"]),
        "num_lines": len(lines),
        "meter_name": dom["meter_name"] if dom else None,
        "meter_roman": dom["meter_roman"] if dom else None,
        "bahr": family[0],
        "size": family[1],
        "feet": [f["name"] for f in dom["feet"]] if dom else [],
        "lines_fit": sum(1 for l in view["lines"] if l.get("fits_dominant")),
        "lines_scanned": sum(1 for l in view["lines"] if l.get("scanned")),
        "rhyme": ghalib._rhyme(lines),
        "notes": [],
        "view": view,
        "engine": fingerprint(slug),
    }


def ghazal(slug: str, number: int) -> Optional[Dict[str, Any]]:
    if not _valid(slug) or number not in _by_number(slug):
        return None
    fp = fingerprint(slug)
    key = (slug, number)
    with _lock:
        hit = _memory.get(key)
        if hit is not None and hit.get("engine") == fp:
            _memory.move_to_end(key)
            return hit
    path = DATA_DIR / slug / "cache" / f"{number}.json"
    full = None
    if path.exists():
        try:
            cached = json.loads(path.read_text(encoding="utf-8"))
            full = cached if cached.get("engine") == fp else None
        except (OSError, ValueError):
            full = None
    if full is None:
        full = build_ghazal(slug, number)
        ghalib._write_atomic(path, json.dumps(full, ensure_ascii=False, separators=(",", ":")))
    with _lock:
        _memory[key] = full
        while len(_memory) > _MEMORY_LIMIT:
            _memory.popitem(last=False)
    return full


def _committed_index(slug: str) -> Dict[str, Any]:
    path = DATA_DIR / slug / "index.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"engine": None, "ghazals": []}


def _totals(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    lines = sum(r["num_lines"] for r in rows)
    fit = sum(r["lines_fit"] for r in rows)
    return {
        "ghazals": len(rows),
        "shers": sum(r["num_shers"] for r in rows),
        "lines": lines,
        "lines_fit": fit,
        "fit_rate": round(fit / (lines or 1), 4),
    }


def index(slug: str) -> Optional[Dict[str, Any]]:
    if not _valid(slug):
        return None
    data = _committed_index(slug)
    rows = data.get("ghazals", [])
    d = divan(slug)
    return {
        "poet": d["poet"],
        "source": d["source"],
        "engine": data.get("engine"),
        "stale": data.get("engine") != fingerprint(slug),
        "totals": _totals(rows),
        "ghazals": rows,
    }


def poets() -> Dict[str, Any]:
    """Every poet with totals and their most used bahrs; Ghalib first."""
    out = []
    g = ghalib.index()
    out.append({"slug": "ghalib", "name": "مرزا غالب", "name_en": "Mirza Ghalib", "years": "1797–1869",
                "totals": g["totals"], "top_bahrs": _top_bahrs(g["ghazals"])})
    for slug in slugs():
        d = divan(slug)
        rows = _committed_index(slug).get("ghazals", [])
        out.append({**d["poet"], "totals": _totals(rows), "top_bahrs": _top_bahrs(rows)})
    return {"poets": out}


def _top_bahrs(rows: List[Dict[str, Any]], n: int = 3) -> List[Dict[str, Any]]:
    count: Dict[str, int] = {}
    for r in rows:
        if r.get("bahr"):
            count[r["bahr"]] = count.get(r["bahr"], 0) + 1
    return [{"bahr": b, "ghazals": c} for b, c in sorted(count.items(), key=lambda x: -x[1])[:n]]


def write_index(slug: str, full_views: List[Dict[str, Any]]) -> None:
    rows = sorted(({k: v for k, v in f.items() if k not in ("view", "notes")} for f in full_views),
                  key=lambda r: r["number"])
    (DATA_DIR / slug / "index.json").write_text(
        json.dumps({"engine": fingerprint(slug), "ghazals": rows}, ensure_ascii=False, indent=0),
        encoding="utf-8",
    )
