"""
Find which word keeps a line out of a meter.

For a line that does not scan in a given meter, try each word in turn as
"unknown" (any code of 1-5 syllables). If the line then fits, that word is
the one to look at, and the slice of the meter it would occupy is the code
it needs there. Used for engine diagnostics (which dictionary entries are
wrong) and for islah feedback (which word breaks the meter, and what weight
would fit).

    blame_line(line_text, meter_name)  -> {"fits": bool, "suspects": [...]}
"""
from functools import lru_cache
from typing import Dict, List, Optional, Sequence, Tuple

from aruuz.meters import METERS, METER_NAMES, RUBAI_METERS, RUBAI_METER_NAMES, NUM_METERS


def _meter_forms(pattern: str) -> List[str]:
    """The flat codes the engine accepts for a meter pattern."""
    plain = pattern.replace("/", "")
    forms = {plain.replace("+", ""), plain.replace("+", "") + "-"}
    if "+" in plain:
        forms.add(plain.replace("+", "-"))
        forms.add(plain.replace("+", "-") + "-")
    return sorted(forms)


def meter_forms_by_name(name: str) -> List[str]:
    out: List[str] = []
    for i, n in enumerate(METER_NAMES):
        if n == name:
            out += _meter_forms(METERS[i])
    for i, n in enumerate(RUBAI_METER_NAMES):
        if n == name:
            out += _meter_forms(RUBAI_METERS[i])
    return sorted(set(out))


def _char_ok(c: str, m: str) -> bool:
    return c == m or c == "x" or m == "x"


def _fits(word_codes: Sequence[Sequence[str]], meter: str, wild: int = -1) -> Optional[List[Tuple[int, int]]]:
    """
    Spans (start, end) of each word in `meter` if the words can tile it.

    word_codes[i] is the list of alternative codes for word i; the word at
    index `wild` may take any slice of 1-5 syllables.
    """
    n = len(word_codes)

    @lru_cache(maxsize=None)
    def go(i: int, pos: int) -> Optional[Tuple[Tuple[int, int], ...]]:
        if i == n:
            return () if pos == len(meter) else None
        if i == wild:
            options = ["?" * k for k in range(1, 6)]
        else:
            options = word_codes[i]
        for code in options:
            end = pos + len(code)
            if end > len(meter):
                continue
            if code[0] != "?" and not all(_char_ok(c, m) for c, m in zip(code, meter[pos:end])):
                continue
            rest = go(i + 1, end)
            if rest is not None:
                return ((pos, end),) + rest
        return None

    res = go(0, 0)
    return list(res) if res is not None else None


def _line_word_codes(line_text: str):
    from aruuz.models import Lines
    from aruuz.scansion import Scansion

    scanner = Scansion()
    line = Lines(line_text)
    for w in line.words_list:
        scanner.assign_scansion_to_word(w)
    # apply the line-level prosodic rules (izafat, ataf, wasl, …) as the engine does
    try:
        scanner.match_line_to_meters(line, 0)
    except Exception:
        pass
    words = []
    for w in line.words_list:
        codes = [c for c in (list(w.code) + list(getattr(w, "taqti_word_graft", []) or [])) if c]
        words.append((w.word, sorted(set(codes)) or ["x"], w))
    return words


def blame_line(line_text: str, meter_name: str) -> Dict:
    """
    Which words, re-weighed alone, would let this line fit `meter_name`.

    Returns {"fits": True} if it already fits; otherwise
    {"fits": False, "suspects": [{"index", "word", "codes", "needed", "notes", "hints"}]},
    where "needed" is the meter slice the word would have to fill, "notes"
    say how the engine weighed the word and "hints" which rule could give it
    the needed weight (see aruuz.utils.word_notes).
    """
    words = _line_word_codes(line_text)
    from aruuz.utils.word_notes import blame_hints, word_notes

    codes = [c for _, c, _ in words]
    forms = meter_forms_by_name(meter_name)
    for f in forms:
        if _fits(codes, f) is not None:
            return {"fits": True, "suspects": []}
    suspects = []
    for i, (word, wcodes, wobj) in enumerate(words):
        for f in forms:
            spans = _fits(codes, f, wild=i)
            if spans is not None:
                a, b = spans[i]
                needed = f[a:b]
                suspects.append({
                    "index": i,
                    "word": word,
                    "codes": wcodes,
                    "needed": needed,
                    "notes": word_notes(wobj),
                    "hints": blame_hints(wobj, wcodes, needed),
                })
                break
    return {"fits": False, "suspects": suspects}
