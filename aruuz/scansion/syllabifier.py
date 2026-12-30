"""Whole-word scansion for unknown words of six letters or more.

A letter is a consonant or a long vowel by its place. Each long vowel opens a
syllable with the consonant before it. The leftover consonant clusters carry
the unwritten short vowels, and the usual cut of each cluster comes first.
"""

from __future__ import annotations

from typing import List, Optional, Sequence, Tuple

from aruuz.utils.araab import ARABIC_DIACRITICS, remove_araab

SHORT = "-"
LONG = "="
FLEX = "x"

_HAMZA = "ء"
_GLIDES = frozenset("ویے")
_HEH = frozenset("ہه")
_LONG_VOWELS = frozenset("اویے")
_VERB_ENDINGS = frozenset("تن")
_SHORT_VOWEL_MARKS = frozenset((
    "\u064E",  # zabar
    "\u0650",  # zer
    "\u064F",  # pesh
    "\u064B",  # do zabar
    "\u064D",  # do zer
))
_LONG_VOWEL_LETTERS = frozenset("اآیوے")
_NASAL_LETTERS = frozenset("نں")
_VOWEL_LETTERS = frozenset("اآیوےئؤ")

CONSONANT = 0
VOWEL = 1
SILENT_HE = 2

FIRST, INNER, LAST, WHOLE = range(4)

# Usual cut first. A leftover consonant after the syllable onset is the cluster.
_CUTS = {
    FIRST: {
        1: (SHORT,),
        2: (LONG,),
        3: (LONG + SHORT, SHORT + LONG),
        4: (LONG + LONG, SHORT + LONG + SHORT, LONG + SHORT + SHORT),
    },
    INNER: {
        1: (SHORT,),
        2: (LONG, SHORT + SHORT),
        3: (LONG + SHORT, SHORT + LONG),
    },
    LAST: {
        1: (SHORT,),
        2: (LONG,),
        3: (SHORT + LONG, LONG + SHORT),
        4: (SHORT + LONG + SHORT, LONG + LONG),
    },
    WHOLE: {
        1: (SHORT,),
        2: (LONG,),
        3: (SHORT + LONG, LONG + SHORT),
        4: (LONG + LONG, SHORT + LONG + SHORT),
        5: (LONG + SHORT + LONG, SHORT + LONG + LONG, LONG + LONG + SHORT),
    },
}


def syllabify(word: str, trace: Optional[List[str]] = None) -> str:
    """Return the usual whole-word reading."""
    readings = syllabify_readings(word, trace=trace)
    return readings[0] if readings else ""


def syllabify_readings(word: str, trace: Optional[List[str]] = None) -> List[str]:
    """Return whole-word readings, the usual cut first."""
    if trace is None:
        trace = []
    counted = _readings_for(word)
    dropped = _drop_nasal_after_long_vowel(word)
    readings: List[str] = []
    if dropped:
        # A noon after a long vowel usually only nasalizes it, so that reading
        # comes first and the counted spelling stays beside it.
        readings.extend(_readings_for(dropped))
        trace.append(f"SYL| NASAL_AFTER_LONG_VOWEL: dropped={dropped}")
    for code in counted:
        if code not in readings:
            readings.append(code)
    if readings:
        trace.append(f"SYL| READINGS: {','.join(readings)}")
    return readings


def _readings_for(word: str) -> List[str]:
    sounds = _sounds_of(word)
    if not sounds:
        return []
    return _cluster_readings(sounds)


def _bare_letters(word: str) -> List[str]:
    bare = remove_araab((word or "").replace("\u06BE", "").replace("\u06BA", ""))
    letters: List[str] = []
    for char in bare:
        if char == "آ":
            letters.extend((_HAMZA, "ا"))
        elif char == "ؤ":
            letters.extend((_HAMZA, "و"))
        elif char.isalpha() or char == _HAMZA:
            letters.append("ہ" if char in "ۂۀ" else char)
    # waw-e-ma'dula: خواری, غمخواری
    i = 0
    while i <= len(letters) - 3:
        if letters[i:i + 3] == ["خ", "و", "ا"] and len(letters) > 3:
            del letters[i + 1]
        i += 1
    return letters


def _sounds_of(word: str) -> List[Tuple[str, int]]:
    letters = _bare_letters(word)
    if not letters:
        return []
    kinds = [CONSONANT] * len(letters)
    for i in range(len(letters) - 1, -1, -1):
        following = kinds[i + 1] if i + 1 < len(letters) else None
        kinds[i] = _kind(letters, i, following)
    # Of two vowels in a row, a following he or non-alif vowel is a consonant.
    for i in range(1, len(letters)):
        if kinds[i - 1] == VOWEL and (
            kinds[i] == SILENT_HE or (kinds[i] == VOWEL and letters[i] != "ا")
        ):
            kinds[i] = CONSONANT
    return list(zip(letters, kinds))


def _kind(letters: Sequence[str], i: int, following: Optional[int]) -> int:
    letter = letters[i]
    if i == 0:
        return CONSONANT
    before = letters[i - 1]
    if letter == "ا":
        return CONSONANT if before == "ا" else VOWEL
    if letter in _GLIDES:
        opens = following in (VOWEL, SILENT_HE)
        return CONSONANT if opens else VOWEL
    if letter in _HEH and i == len(letters) - 1 and before not in _LONG_VOWELS and before != "آ":
        return SILENT_HE
    return CONSONANT


def _cluster_readings(sounds: Sequence[Tuple[str, int]]) -> List[str]:
    slots: List[Tuple[str, ...]] = []
    size, place = 0, FIRST
    for i, (letter, kind) in enumerate(sounds):
        if kind == CONSONANT:
            size += 1
            continue
        final = i == len(sounds) - 1
        cuts = _cuts(place, max(size - 1, 0))
        if (
            final
            and size == 4
            and place == FIRST
            and letter in _GLIDES | {"ا"}
            and i > 0
            and sounds[i - 1][0] in _VERB_ENDINGS
        ):
            cuts = tuple(reversed(cuts))
        vowel = FLEX if final else LONG
        if kind == SILENT_HE:
            slots.append(cuts)
            slots.append((FLEX,))
        else:
            slots.append(cuts)
            slots.append((vowel,))
        size, place = 0, INNER
    else:
        slots.append(_cuts(WHOLE if place == FIRST else LAST, size))

    usual = [cuts[0] for cuts in slots]
    readings = ["".join(usual)]
    for i, cuts in enumerate(slots):
        for cut in cuts[1:]:
            candidate = "".join([*usual[:i], cut, *usual[i + 1:]])
            if candidate and candidate not in readings:
                readings.append(candidate)
    return [code for code in readings if code]


def _cuts(place: int, size: int) -> Tuple[str, ...]:
    if size == 0:
        return ("",)
    known = _CUTS[place]
    if size in known:
        return known[size]
    return tuple(LONG + rest for rest in _cuts(place, size - 2))


def _letters_with_marks(word: str) -> List[Tuple[str, str, int, int]]:
    """Return (letter, marks, start, end) for each letter, keeping its diacritics."""
    text = word or ""
    groups: List[Tuple[str, str, int, int]] = []
    i = 0
    while i < len(text):
        char = text[i]
        if char in ARABIC_DIACRITICS:
            i += 1
            continue
        start = i
        i += 1
        marks = []
        while i < len(text) and text[i] in ARABIC_DIACRITICS:
            marks.append(text[i])
            i += 1
        groups.append((char, "".join(marks), start, i))
    return groups


def _drop_nasal_after_long_vowel(word: str) -> Optional[str]:
    """Drop a noon that only nasalizes a preceding long vowel.

    A noon that carries a short vowel is pronounced, as in دانِش, so it stays.
    """
    text = word or ""
    letters = _letters_with_marks(text)
    for i, (char, marks, start, end) in enumerate(letters):
        if char not in _NASAL_LETTERS or i == 0 or i + 1 >= len(letters):
            continue
        if _SHORT_VOWEL_MARKS.intersection(marks):
            continue
        if letters[i - 1][0] not in _LONG_VOWEL_LETTERS:
            continue
        following = letters[i + 1][0]
        if following in _VOWEL_LETTERS or following == "ھ":
            continue
        return text[:start] + text[end:]
    return None
