"""
Relations between meters: families and permitted variants.

The engine lists every variant of a bahr as its own meter, so a ghazal whose
lines end in فَعِلن (--=) and فعلن (==) looks like two different meters. In
classical prosody that is one bahr: تسکینِ اوسط lets three moving letters in a
row (two shorts before a long) drop the middle vowel, so "--" may become "="
(فَعِلُن → فَعْلُن, مُفْتَعِلُن → مُفْعُولُن). Poets mix such forms freely within
one ghazal (Ghalib does constantly).

This module is presentation and analysis logic only: it never changes which
meters the engine matches.

    taskeen_siblings(i)      meters reachable from meter i by تسکینِ اوسط
    are_siblings(a, b)       same, by name
    bahr_family(name)        "رمل مثمن سالم مخبون محذوف" -> ("رمل", "مثمن")
    flat_code(pattern)       pattern without "/" and "+"
"""
from functools import lru_cache
from typing import Dict, FrozenSet, List, Optional, Tuple

from aruuz.meters import METERS, METER_NAMES, NUM_METERS, DUPLICATE_METER_INDICES

# The canonical bahr names that open every regular meter name.
BAHR_NAMES = (
    "ہزج", "رجز", "رمل", "متقارب", "متدارک", "کامل", "وافر", "بسیط", "طویل",
    "مدید", "خفیف", "مضارع", "مجتث", "منسرح", "مقتضب", "سریع", "قریب", "جدید",
    "مشاکل", "جمیل", "سالم", "غریب",
)
SIZE_NAMES = ("مربع", "مسدس", "مثمن", "مسبع", "معشر")
SIZE_FEET = {"مربع": 4, "مسدس": 6, "مثمن": 8, "مسبع": 7, "معشر": 10}


def flat_code(pattern: str) -> str:
    return pattern.replace("/", "").replace("+", "")


def taskeen_forms(code: str, limit: int = 4) -> FrozenSet[str]:
    """
    Every code reachable by turning up to `limit` "--" pairs into "=".

    The pair must be followed by a long or end the line: in --= (فَعِلُن) the
    two shorts are the 1st and 2nd of three moving letters, which is where the
    rule applies.
    """
    seen = {code}
    frontier = [code]
    for _ in range(limit):
        nxt = []
        for c in frontier:
            for i in range(len(c) - 1):
                if c[i] == "-" and c[i + 1] == "-":
                    d = c[:i] + "=" + c[i + 2:]
                    if d not in seen:
                        seen.add(d)
                        nxt.append(d)
        frontier = nxt
    return frozenset(seen)


@lru_cache(maxsize=1)
def _sibling_table() -> Dict[int, FrozenSet[int]]:
    flats = {i: flat_code(METERS[i]) for i in range(NUM_METERS) if i not in DUPLICATE_METER_INDICES}
    forms = {i: taskeen_forms(c) for i, c in flats.items()}
    table: Dict[int, set] = {i: set() for i in flats}
    for i in flats:
        for j in flats:
            if i == j or flats[i] == flats[j]:
                continue
            # same number of halves (both مضاعف or neither)
            if ("+" in METERS[i]) != ("+" in METERS[j]):
                continue
            if flats[j] in forms[i] or flats[i] in forms[j]:
                table[i].add(j)
                table[j].add(i)
    return {i: frozenset(s) for i, s in table.items()}


@lru_cache(maxsize=1)
def _indices_by_name() -> Dict[str, List[int]]:
    out: Dict[str, List[int]] = {}
    for i, n in enumerate(METER_NAMES):
        if i not in DUPLICATE_METER_INDICES:
            out.setdefault(n, []).append(i)
    return out


def taskeen_siblings(index: int) -> FrozenSet[int]:
    return _sibling_table().get(index, frozenset())


def sibling_names(name: str) -> FrozenSet[str]:
    """Names of meters that are تسکینِ اوسط variants of meter `name`."""
    out = set()
    for i in _indices_by_name().get(name, []):
        out.update(METER_NAMES[j] for j in taskeen_siblings(i))
    out.discard(name)
    return frozenset(out)


def are_siblings(a: str, b: str) -> bool:
    return a != b and b in sibling_names(a)


def bahr_family(name: str) -> Tuple[str, str]:
    """
    ("رمل", "مثمن") for "رمل مثمن سالم مخبون محذوف".

    Special meters ("بحرِ ہندی/ متقارب …") give ("ہندی", size) and
    ("زمزمہ", size); rubāʿī meters give ("رباعی", "").
    """
    if not name:
        return ("", "")
    if "رباعی" in name:
        return ("رباعی", "")
    words = name.replace("/", " ").split()
    if name.startswith("بحرِ ہندی"):
        base = "ہندی"
    elif name.startswith("بحرِ زمزمہ"):
        base = "زمزمہ"
    else:
        base = next((w for w in words if w in BAHR_NAMES), words[0])
    size = next((w for w in words if w in SIZE_NAMES), "")
    return (base, size)


def index_of(name: str) -> Optional[int]:
    ids = _indices_by_name().get(name)
    return ids[0] if ids else None
