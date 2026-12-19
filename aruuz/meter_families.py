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


# ---------------------------------------------------------------------------
# تسکینِ اوسط and تخنیق applied to a meter pattern while matching
# ---------------------------------------------------------------------------

def _variations(pattern: str) -> List[str]:
    """The four forms the matcher accepts for a pattern with "/" removed."""
    m = pattern.replace("/", "")
    return [m.replace("+", ""), m.replace("+", "") + "-", m.replace("+", "-") + "-", m.replace("+", "-")]


def _fits(pattern: str, code: str) -> bool:
    for m in _variations(pattern):
        if len(m) == len(code) and all(c == "x" or c == p for p, c in zip(m, code)):
            return True
    return False


@lru_cache(maxsize=4096)
def taskeen_patterns(pattern: str, limit: int = 16) -> Tuple[Tuple[str, Tuple[Tuple[str, int, int], ...]], ...]:
    """
    Forms of a meter pattern under تسکینِ اوسط and تخنیق.

    Three moving letters in a row (two shorts and the first letter of a
    long, "--=") may lose the middle vowel, so the two shorts become one
    long: "--=" -> "==". Inside one foot that is تسکینِ اوسط (فَعِلن -> فعْلن);
    when the two shorts sit in two feet it is تخنیق (مفعولُ مفاعیلن ->
    مفعولن مفعولن). The merged long stays in the first short's foot. The
    rule never crosses the half-line break ("+").

    Returns (form, applied) pairs, without the pattern itself; `applied`
    lists (kind, foot index, second foot index) per change.
    """
    syl: List[Tuple[str, int, int]] = []   # (weight, foot, half)
    foot = half = 0
    for ch in pattern:
        if ch == "/":
            foot += 1
        elif ch == "+":
            foot += 1
            half += 1
        else:
            syl.append((ch, foot, half))
    sites = [i for i in range(len(syl) - 2)
             if syl[i][0] == "-" and syl[i + 1][0] == "-" and syl[i + 2][0] == "="
             and syl[i][2] == syl[i + 2][2]]
    out = []
    n = len(sites)
    for mask in range(1, 1 << n):
        chosen = [sites[k] for k in range(n) if mask >> k & 1]
        if any(b - a < 2 for a, b in zip(chosen, chosen[1:])):
            continue
        drop = {i + 1 for i in chosen}
        merged = set(chosen)
        applied = tuple(("takhniq" if syl[i][1] != syl[i + 1][1] else "taskeen", syl[i][1], syl[i + 1][1])
                        for i in chosen)
        # rebuild with separators: walk feet
        feet: Dict[int, str] = {}
        halves: Dict[int, int] = {}
        for i, (w, f, h) in enumerate(syl):
            halves[f] = h
            if i in drop:
                feet.setdefault(f, "")
                continue
            feet[f] = feet.get(f, "") + ("=" if i in merged else w)
        parts = []
        order = sorted(feet)
        for k, f in enumerate(order):
            if k:
                parts.append("+" if halves[f] != halves[order[k - 1]] else "/")
            parts.append(feet[f])
        form = "".join(parts)
        out.append((form, applied))
        if len(out) >= limit:
            break
    return tuple(out)


def taskeen_match(pattern: str, code: str) -> Optional[Tuple[str, Tuple[Tuple[str, int, int], ...]]]:
    """The first تسکین/تخنیق form of `pattern` that `code` fits, if the plain pattern does not."""
    if _fits(pattern, code):
        return None
    for form, applied in taskeen_patterns(pattern):
        if _fits(form, code):
            return form, applied
    return None
