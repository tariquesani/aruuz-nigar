"""
Pruned search for the meters a line fits.

CodeTree builds every combination of word readings before it matches, so its
cost multiplies with each word. This search walks the same combinations in the same order, but drops a
beginning as soon as no meter can continue it and remembers beginnings that
lead nowhere. It returns the paths CodeTree.find_meter() returns.

Fuzzy and free-verse matching still use CodeTree.
"""
from functools import lru_cache
from typing import Dict, List, Set, Tuple

from aruuz.models import Lines, codeLocation, scanPath
from aruuz.meters import (
    METERS_VARIED, NUM_METERS, NUM_RUBAI_METERS, NUM_VARIED_METERS,
    METERS, RUBAI_METERS, USAGE,
)
from aruuz.tree.code_tree import CodeTree
from aruuz.tree.state_machine import original_hindi_meter, zamzama_meter

_ROOT = CodeTree(codeLocation(code="root"))
_ALL_METERS: Tuple[int, ...] = tuple(
    [i for i in range(NUM_METERS) if USAGE[i] == 1]
    + [i for i in range(NUM_METERS) if USAGE[i] == 0]
    + list(range(NUM_METERS, NUM_METERS + NUM_RUBAI_METERS))
)
_SPECIAL_BASE = NUM_METERS + NUM_VARIED_METERS + NUM_RUBAI_METERS

# Beats (long = 2, short = 1) of the special meters -> index among them.
# One uncounted short may follow the last long.
_HINDI_BEATS = {30: 0, 22: 1, 32: 2, 14: 3, 16: 4, 10: 5, 24: 6, 8: 7}
_ZAMZAMA_BEATS = {32: 8, 24: 9, 16: 10}


def _pattern(meter: int) -> str:
    if meter < NUM_METERS:
        return METERS[meter]
    if meter < NUM_METERS + NUM_VARIED_METERS:
        return METERS_VARIED[meter - NUM_METERS]
    return RUBAI_METERS[meter - NUM_METERS - NUM_VARIED_METERS]


def _variations(pattern: str) -> Tuple[str, ...]:
    """The four forms CodeTree._is_match() accepts for a pattern."""
    m = pattern.replace("/", "")
    return (m.replace("+", ""), m.replace("+", "") + "-", m.replace("+", "-") + "-", m.replace("+", "-"))


@lru_cache(maxsize=1)
def _table():
    """
    Every form of every meter, side by side as bits of one number.

    Returns (of_meter, at, short_end, breaks):
    - of_meter: for each bit, the bit of its meter in _ALL_METERS;
    - at[position][syllable]: the forms with that syllable there;
    - short_end: the forms that add a final short, for words that can end so;
    - breaks[n]: the forms whose pattern has its half-line break at n.
    """
    of_meter: List[int] = []
    at: List[Dict[str, int]] = []
    short_end = 0
    breaks: Dict[int, int] = {}
    for k, meter in enumerate(_ALL_METERS):
        flat = _pattern(meter).replace("/", "")
        for v, form in enumerate(_variations(flat)):
            bit = 1 << len(of_meter)
            of_meter.append(1 << k)
            if v in (1, 2):
                short_end |= bit
            for p, c in enumerate(form):
                while len(at) <= p:
                    at.append({"-": 0, "=": 0, "x": 0})
                at[p][c] |= bit
                at[p]["x"] |= bit
            for p, c in enumerate(flat):
                if c == "+" and p + 1 < len(flat):
                    breaks[p] = breaks.get(p, 0) | bit
    return of_meter, at, short_end, breaks


@lru_cache(maxsize=100_000)
def _accepting(position: int, word_code: str) -> int:
    """
    The meters `word_code` can stand in at syllable `position`, as bits in the
    order of _ALL_METERS. The same test as CodeTree._is_match, for all meters
    at once.
    """
    of_meter, at, short_end, breaks = _table()
    end = position + len(word_code)
    if end == 0:
        return 0
    if end > len(at):
        return 0
    forms = -1
    if not word_code:
        # an empty code (a و already joined) fits wherever the line has got to
        forms = at[position - 1]["x"]
    for p, c in enumerate(word_code, position):
        forms &= at[p].get(c, 0)
    if len(word_code) >= 2 and word_code[-1] != "-":
        forms &= ~breaks.get(end - 1, 0)
    if word_code and word_code[-1] != "-":
        forms &= ~short_end
    meters = 0
    while forms:
        low = forms & -forms
        meters |= of_meter[low.bit_length() - 1]
        forms ^= low
    return meters


def _readings(line: Lines) -> List[List[codeLocation]]:
    """The distinct codes of each word, up to the first word that has none."""
    out: List[List[codeLocation]] = []
    for w, word in enumerate(line.words_list):
        seen: Set[str] = set()
        locs = []
        for ref, code in enumerate(list(word.code) + list(word.taqti_word_graft)):
            if code not in seen:
                seen.add(code)
                locs.append(codeLocation(code=code, code_ref=ref, word_ref=w, word=word.word))
        if not locs:
            break
        out.append(locs)
    return out


def _path(locations: List[codeLocation], meters: List[int], root: codeLocation) -> scanPath:
    path = scanPath()
    path.location = [root] + locations
    path.meters = meters
    return path


def _regular(words: List[List[codeLocation]]) -> List[scanPath]:
    found: List[scanPath] = []
    dead: Set[Tuple[int, int, int]] = set()
    chosen: List[codeLocation] = []

    def walk(w: int, position: int, meters: int) -> bool:
        """True if some continuation reached the end of the line."""
        if w == len(words):
            left = [m for k, m in enumerate(_ALL_METERS) if meters >> k & 1]
            fits = _ROOT._check_code_length("".join(c.code for c in chosen), left)
            if fits:
                found.append(_path(list(chosen), fits, codeLocation(code="root")))
            return True
        state = (w, position, meters)
        if state in dead:
            return False
        reached = False
        for loc in words[w]:
            left = meters & _accepting(position, loc.code)
            if left:
                chosen.append(loc)
                reached = walk(w + 1, position + len(loc.code), left) or reached
                chosen.pop()
        if not reached:
            dead.add(state)
        return reached

    if words:
        walk(0, 0, (1 << len(_ALL_METERS)) - 1)
    return found


def _special(words: List[List[codeLocation]], step, beats: Dict[int, int]) -> List[Tuple[Tuple[int, ...], scanPath]]:
    """
    Paths that a state machine accepts, grouped by the choice of word codes.

    A flexible syllable is tried short, then long; as the last syllable of
    the line it is long. Each path carries the resolved codes.
    """
    most = max(beats) + 1
    last_word = len(words) - 1
    dead: Set[Tuple[int, int, int, bool, bool]] = set()
    resolved: List[codeLocation] = []
    found: List[Tuple[Tuple[int, ...], scanPath]] = []
    refs: List[int] = []

    def spell(code: str, final: bool, state: int, total: int, last_long: bool, before_long: bool):
        """Every way to read the word's syllables: (text, state, beats, last long, second last long)."""
        ends = [("", state, total, last_long, before_long)]  # an empty code keeps both
        for k, syllable in enumerate(code):
            options = syllable if syllable != "x" else ("=" if final and k == len(code) - 1 else "-=")
            step_ends = []
            for text, st, tot, last, _ in ends:
                for s in options:
                    nxt = step(s, st)
                    now = tot + (2 if s == "=" else 1)
                    if nxt != -1 and now <= most:
                        step_ends.append((text + s, nxt, now, s == "=", last))
            ends = step_ends
        return ends

    def walk(w: int, state: int, total: int, last_long: bool, before_long: bool) -> bool:
        key = (w, state, total, last_long, before_long)
        if key in dead:
            return False
        hit = False
        for i, loc in enumerate(words[w]):
            for text, st, tot, last, before in spell(loc.code, w == last_word, state, total, last_long, before_long):
                resolved.append(codeLocation(code=text, code_ref=loc.code_ref, word_ref=loc.word_ref, word=loc.word))
                refs.append(i)
                if w == last_word:
                    meter = beats.get(tot) if last else (beats.get(tot - 1) if before else None)
                    if meter is not None:
                        hit = True
                        # a word with an empty code (a joined و) is left out, as
                        # PatternTree leaves it out
                        spoken = [c for c in resolved if c.code]
                        found.append((tuple(refs), _path(spoken, [_SPECIAL_BASE + meter], codeLocation(word="root"))))
                else:
                    hit = walk(w + 1, st, tot, last, before) or hit
                resolved.pop()
                refs.pop()
        if not hit:
            dead.add(key)
        return hit

    if words:
        walk(0, 0, 0, False, False)
    return found


def find_meters(line: Lines) -> List[scanPath]:
    """Every reading of the line that fits a meter, regular meters first."""
    words = _readings(line)
    paths = _regular(words)
    special = [(refs, 0, p) for refs, p in _special(words, original_hindi_meter, _HINDI_BEATS)]
    special += [(refs, 1, p) for refs, p in _special(words, zamzama_meter, _ZAMZAMA_BEATS)]
    special.sort(key=lambda item: item[:2])
    paths += [p for _, _, p in special]
    return paths
