"""
Izafats the text leaves out.

Modern printing often omits the zer: داغ فراق صحبت شب for داغِ فراقِ صحبتِ شب.
Such a line fits no meter, or not the poem's. Once the other lines have
settled the poem's bahr, this module reads the line again in that bahr with
an izafat supplied where one could stand, up to MAX_IZAFAT in one line.

It is a guess about the text, so the caller has to ask for it and is told
which words were joined. Offered to every line and every meter, the same
readings would let faulty lines pass.
"""

from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple, TYPE_CHECKING

from aruuz.meters import METER_NAMES, METERS
from aruuz.models import Lines, Words
from aruuz.utils.araab import remove_araab

if TYPE_CHECKING:
    from aruuz.models import LineScansionResult
    from .meter_matching import MeterMatcher

MAX_IZAFAT = 3

_ZER = "\u0650"
_HAMZA_ABOVE = "\u0654"
# The text says how the word ends: an izafat already, or another vowel or none
_FINAL_MARKS = (_ZER, _HAMZA_ABOVE, "\u064B", "\u064C", "\u064D", "\u064E", "\u064F", "\u0652")
# The construction is Persian, so both words must have come through it.
_BORROWED = frozenset({"عربی", "فارسی", "ترکی", "اوستائی", "پہلوی"})
# For words whose origin the dictionary does not give
_URDU_ENDINGS = ("تا", "تے", "تی", "نا", "نے", "نی", "وں", "یں", "یے", "ئے", "گا", "گے", "گی")
_URDU_WORDS = frozenset(
    "کا کی کے کو سے میں پر نے ہے ہیں تھا تھی تھے ہو ہوں ہوا ہوئی ہوئے تو بھی نہ نہیں مت وہ یہ جو "
    "جس اس ان کس کیا کیوں کب جب تب اب کہ اور و یا پھر ہم تم مجھ تجھ میرا میری میرے تیرا تیری تیرے "
    "اپنا اپنی اپنے ہی سب کچھ کوئی کسی ایک دو گر اگر مگر لیکن جہاں".split()
)
# A zer cannot be added to these without another letter (ئے)
_VOWEL_END = frozenset("اآوےۓئںء")

Step = Tuple[str, bool]  # code, takes an unmarked izafat


def _is_borrowed(word: Words, bare: str) -> bool:
    if bare in _URDU_WORDS:
        return False
    origins = {lang.strip() for lang in word.language or [] if lang and lang.strip()}
    return bool(origins & _BORROWED) if origins else not bare.endswith(_URDU_ENDINGS)


def _may_join(word: Words, following: Words) -> bool:
    bare, after = remove_araab(word.word), remove_araab(following.word)
    if len(bare) < 2 or bare[-1] in _VOWEL_END or word.word.endswith(_FINAL_MARKS):
        return False
    return _is_borrowed(word, bare) and _is_borrowed(following, after)


def _marked(text: str) -> str:
    """The word with its izafat written: قطرۂ, else a zer."""
    if text.endswith("ہ") and len(text) > 2 and text[-2] not in "اآوی":
        return text + _HAMZA_ABOVE
    return text + _ZER


def _forms(meter_names: Iterable[str]) -> List[str]:
    """The four forms the matcher accepts of every pattern with these names."""
    forms: Dict[str, None] = {}
    names = set(meter_names)
    for name, pattern in zip(METER_NAMES, METERS):
        if name in names:
            flat = pattern.replace("/", "")
            for form in (flat.replace("+", ""), flat.replace("+", "-")):
                forms[form] = forms[form + "-"] = None
    return list(forms)


def _candidates(options: Sequence[Sequence[Step]], form: str) -> Set[Tuple[int, ...]]:
    """The sets of places where an izafat could make the words spell `form`."""
    reached: Dict[int, Set[Tuple[int, ...]]] = {0: {()}}
    for place, steps in enumerate(options):
        ahead: Dict[int, Set[Tuple[int, ...]]] = {}
        for at, sets in reached.items():
            for code, izafat in steps:
                end = at + len(code)
                if end > len(form) or any(c not in (m, "x") for c, m in zip(code, form[at:end])):
                    continue
                ahead.setdefault(end, set()).update(
                    places + (place,) if izafat else places
                    for places in sets
                    if len(places) < MAX_IZAFAT or not izafat
                )
        reached = ahead
    return {places for places in reached.get(len(form), ()) if places}


def read_with_izafat(
    matcher: "MeterMatcher", line: Lines, line_index: int, meter_names: Iterable[str]
) -> Optional[Tuple["LineScansionResult", List[int]]]:
    """
    Read a line in one of the given meters by supplying izafats.

    Args:
        matcher: the scanner's MeterMatcher
        line: a line that has already been matched, so its words have codes
        line_index: its place in the poem
        meter_names: the poem's bahr and its accepted variants

    Returns:
        (result, places of the words that take the izafat), or None if the
        line cannot be read so.
    """
    words = line.words_list
    joins = {i for i in range(len(words) - 1) if _may_join(words[i], words[i + 1])}
    if not joins:
        return None

    names = set(meter_names)
    marked = _with_izafats(line, joins)
    matcher.prepare_line(marked)
    options: List[List[Step]] = []
    for i, word in enumerate(words):
        steps = [(code, False) for code in [*word.code, *word.taqti_word_graft]]
        if i in joins:
            steps += [(code, True) for code in marked.words_list[i].code]
        options.append(list(dict.fromkeys(steps)))

    # The search above is only a shortlist: whether a code may stand there, and
    # what code a word has beside these izafats, is for a fresh scan to say.
    shortlist = set().union(*(_candidates(options, form) for form in _forms(names)))
    for places in sorted(shortlist, key=lambda p: (len(p), p)):
        for result in matcher.match_line_to_meters(_with_izafats(line, places), line_index):
            if result.meter_name in names:
                result.original_line = line.original_line
                return result, list(places)
    return None


def _with_izafats(line: Lines, places: Iterable[int]) -> Lines:
    """A fresh copy of the line, its words cut as before, with izafats written."""
    copy = Lines("")
    copy.original_line = line.original_line
    for i, word in enumerate(line.words_list):
        fresh = Words()
        fresh.word = _marked(word.word) if i in places else word.word
        copy.words_list.append(fresh)
    return copy
