"""
Readers' verdicts on the engine's guesses (an unmarked izafat, ...).

Stored one JSON object per line in aruuz/data/feedback/feedback.jsonl (not
committed). Each verdict is keyed by poet, ghazal, line, word and kind, so the
tallies show which guesses readers accept and which they reject.
"""
import json
import threading
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Optional

PATH = Path(__file__).resolve().parent / "data" / "feedback" / "feedback.jsonl"
KINDS = {"izafat"}
VERDICTS = {"right", "wrong"}
_lock = threading.Lock()


def _key(poet: str, ghazal: int, line: int, word: int, kind: str) -> str:
    return f"{poet}:{ghazal}:{line}:{word}:{kind}"


def record(data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Store one verdict; returns the new tally for its guess, or None if invalid."""
    try:
        poet = str(data.get("poet") or "ghalib")[:40]
        ghazal, line, word = int(data["ghazal"]), int(data["line"]), int(data["word"])
        kind, verdict = str(data["kind"]), str(data["verdict"])
    except (KeyError, TypeError, ValueError):
        return None
    if kind not in KINDS or verdict not in VERDICTS or not poet.replace("-", "").isalnum():
        return None
    row = {"t": int(time.time()), "poet": poet, "ghazal": ghazal, "line": line, "word": word,
           "kind": kind, "verdict": verdict, "text": str(data.get("text", ""))[:200]}
    with _lock:
        PATH.parent.mkdir(parents=True, exist_ok=True)
        with PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return tallies(poet, ghazal).get(_key(poet, ghazal, line, word, kind), {})


def tallies(poet: Optional[str] = None, ghazal: Optional[int] = None) -> Dict[str, Dict[str, int]]:
    """{key: {"right": n, "wrong": m}} for every guess (optionally one poet / ghazal)."""
    out: Dict[str, Counter] = {}
    if not PATH.exists():
        return {}
    with _lock:
        lines = PATH.read_text(encoding="utf-8").splitlines()
    for raw in lines:
        try:
            r = json.loads(raw)
        except ValueError:
            continue
        if poet and r.get("poet") != poet:
            continue
        if ghazal is not None and r.get("ghazal") != ghazal:
            continue
        k = _key(r["poet"], r["ghazal"], r["line"], r["word"], r["kind"])
        out.setdefault(k, Counter())[r["verdict"]] += 1
    return {k: dict(v) for k, v in out.items()}
