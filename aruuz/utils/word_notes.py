"""
Plain-language notes on how the engine weighed a word.

    word_notes(word)                 -> [{"key", "title", "text"}]
    blame_hints(word, codes, needed) -> [{"key", "title", "text"}]

word_notes reads the steps the scanner recorded on a Words object (which
source gave the code, which prosodic rule changed it) and explains each one.
blame_hints looks at a word that keeps a line out of its bahr and says which
classical rule could give it the weight the bahr needs there.

Codes run first syllable first: = long, - short, x either.
"""
import re
from typing import Any, Dict, List, Sequence

from aruuz.utils.araab import remove_araab

Note = Dict[str, str]

LONG_VOWELS = "اویے"
# ن after a long vowel and before a consonant: the usual noon-ghunna spot
_GHUNNA_SPOT = re.compile("[\u0627\u0648\u06cc\u06d2]\u0646(?=[^\u0627\u0622\u0648\u06cc\u06d2\u0626\u06c1\u06be\u06ba])")


def _note(key: str, title: str, text: str) -> Note:
    return {"key": key, "title": title, "text": text}


def _steps(word: Any) -> List[str]:
    return list(getattr(word, "scansion_generation_steps", []) or []) + list(
        getattr(word, "prosodic_transformation_steps", []) or []
    )


def _source(word: Any) -> str:
    """Where the word's codes came from: database, derived, compound or heuristic.
    (assignment_method is overwritten to "already_assigned" on later passes,
    so read the recorded steps instead.)"""
    steps = _steps(word)
    if any(s.startswith("DERIVED_FROM_DICTIONARY_FORM") or s.startswith("IZAFAT_HAMZA_AFTER_CONSONANT") for s in steps):
        return "derived"
    if getattr(word, "id", None) or any(s.startswith("ASSIGNED_CODE_CANDIDATES_DATABASE") for s in steps):
        return "database"
    if any(s.startswith("ASSIGNED_CODE_CANDIDATES_COMPOUND_SPLIT") for s in steps):
        return "compound_split"
    return "heuristic"


def word_notes(word: Any) -> List[Note]:
    """Why the engine gave `word` the weights it did."""
    steps = _steps(word)
    has = lambda prefix: any(s.startswith(prefix) for s in steps)  # noqa: E731
    method = _source(word)
    bare = remove_araab(getattr(word, "word", "") or "")
    out: List[Note] = []

    if has("IZAFAT_HAMZA_AFTER_CONSONANT"):
        base = next(s.split("base=", 1)[1] for s in steps if s.startswith("IZAFAT_HAMZA_AFTER_CONSONANT"))
        out.append(_note(
            "izafat-hamza",
            "Izafat on a hamza (ئِ)",
            f"Written ئِ after a consonant, the word is {base} with an izafat: the long ی shortens to a "
            "short i and the izafat adds its own syllable, as in تریاکئِ: tir-yā-kī becomes tir-yā-ki-ye (= = - x).",
        ))
    elif has("DERIVED_FROM_DICTIONARY_FORM"):
        out.append(_note(
            "derived",
            "Derived from a dictionary form",
            "Not in the dictionary as written, so it was weighed from its base word plus an ending, "
            "as کھینچا is the base کھینچ with the ending ا. The closing consonant of the base opens the "
            "ending's syllable: khē(n)ch (= -) + ā gives khē(n)-chā (= =).",
        ))
    elif method == "database":
        out.append(_note("dictionary", "From the dictionary", "Weight taken from the word list."))
    elif method == "compound_split":
        out.append(_note("compound", "Split into parts", "Weighed as a compound of dictionary words."))
    elif method == "heuristic":
        out.append(_note(
            "heuristic",
            "Not in the dictionary",
            "Weighed by spelling rules alone, so it is a guess: check it if the line misses.",
        ))

    if has("NOON_GHUNNA_READING") or (method != "database" and _GHUNNA_SPOT.search(bare)):
        out.append(_note(
            "ghunna",
            "Noon ghunna (نونِ غنّہ)",
            "A ن between a long vowel and a consonant is usually nasal: it colours the vowel and has no "
            "weight. So کھینچا is khē(n)-chā (= =), not khē-n-chā; likewise پانچ، باندھ، اونٹ.",
        ))
    elif bare.endswith("ں"):
        out.append(_note("ghunna-final", "Final noon ghunna (ں)", "The final ں is nasal and has no weight."))

    if has("APPLIED_IZAFAT_ADJUSTMENT"):
        if bare.endswith(("ی", "ئ")):
            text = ("Izafat after ی: the ی shortens (ī → i) and the izafat ye adds a syllable that may be "
                    "long or short (x). dil-e, sāqī-e → sā-qi-ye.")
        elif bare.endswith(("ا", "و")):
            text = "Izafat after ا or و is written ئے/ۓ: the vowel keeps its length and the izafat adds a flexible syllable."
        else:
            text = "The izafat zer joins the last consonant into a new short syllable, which the meter may lengthen (x)."
        out.append(_note("izafat", "Izafat (اضافت)", text))
    if has("ADJUSTED_PREVIOUS_WORD_CODE_FOR_CONJUNCTION_ATAF") or has("CLEARED_SCANSION_CODES_FOR_CONJUNCTION"):
        out.append(_note("ataf", "ʿAtf (و joining words)", "The و of 'and' is read with the word before it (dil-o-jān)."))
    if has("GRAFTED_WITH_FOLLOWING_VOWEL_INITIAL_WORD"):
        out.append(_note("wasl", "Wasl", "The last consonant carries over into the next word, which starts with a vowel."))
    if has("MERGED_AL_WITH_PREVIOUS_WORD") or has("EXTENDED_PREVIOUS_WORD_TO_ABSORB_AL"):
        out.append(_note("al", "Arabic al", "The ال is not pronounced on its own; its sound joins the word before."))
    if bare.endswith("ہ") and (has("APPLIED_WORD_FINAL_SILENT_HEH_RULE") or has("APPLIED_WORD_FINAL_VOWEL_H_RULE")):
        out.append(_note("heh", "Final ہ", "A final ہ after a short vowel is silent and adds no weight (کہ، نہ)."))

    codes = [c for c in (getattr(word, "code", None) or []) if c]
    if any(c.endswith("x") for c in codes) and bare[-1:] in LONG_VOWELS + "ہ":
        out.append(_note(
            "final-vowel",
            "Flexible final vowel",
            "A long vowel at the end of a word may be shortened to fit the meter, so it scans as either (x).",
        ))
    return out


def blame_hints(word: Any, codes: Sequence[str], needed: str) -> List[Note]:
    """Rules that could give `word` the weight `needed` it lacks."""
    bare = remove_araab(getattr(word, "word", "") or "")
    raw = getattr(word, "word", "") or ""
    lengths = {len(c) for c in codes if c}
    out: List[Note] = []
    if not lengths:
        return out
    shortest, longest = min(lengths), max(lengths)

    if len(needed) < shortest and _GHUNNA_SPOT.search(bare):
        out.append(_note(
            "ghunna",
            "Is the ن a noon ghunna?",
            "The bahr wants one syllable fewer. If the ن after the long vowel is nasal it has no weight "
            "(khē(n)-chā = =), and the word fits.",
        ))
    if len(needed) > longest and (raw.endswith("\u0650") or bare.endswith("ئ")):
        out.append(_note(
            "izafat",
            "Read the izafat as a syllable",
            "The bahr wants one syllable more. The izafat zer (or ئِ) adds a syllable of its own: "
            "tir-yā-ki-ye, not tir-yā-kī.",
        ))
    if len(needed) > longest and bare[-1:] in "یے" and not raw.endswith("\u0650"):
        out.append(_note(
            "izafat-missing",
            "Missing izafat?",
            "The bahr wants one syllable more. If an izafat is meant here, mark it with a zer or ئِ so the "
            "engine reads the extra syllable.",
        ))
    if len(needed) == longest and needed.endswith("-") and bare[-1:] in LONG_VOWELS:
        out.append(_note(
            "final-vowel",
            "Shorten the final vowel",
            "The bahr wants a short last syllable. A word-final long vowel may be shortened in verse.",
        ))
    if len(needed) == shortest - 1 and bare.endswith("ہ"):
        out.append(_note("heh", "Silent final ہ", "If the final ہ is silent it drops a syllable."))
    if len(needed) == shortest - 1 and bare.endswith("ن") and not bare.endswith("ں"):
        out.append(_note(
            "ghunna-final",
            "Should the final ن be ں?",
            "The bahr wants one syllable fewer. Poets often write a final ن as ں, as آسماں for آسمان, "
            "and a noon ghunna has no weight.",
        ))
    if _source(word) == "heuristic":
        out.append(_note(
            "heuristic",
            "Not in the dictionary",
            "The engine guessed this word's weight from its spelling; the guess may be what is wrong.",
        ))
    if not out:
        diff = len(needed) - shortest
        if diff:
            out.append(_note(
                "length",
                "Different number of syllables",
                f"Scanned with {shortest} syllable{'s' if shortest != 1 else ''}; the bahr has room for {len(needed)} here.",
            ))
        else:
            out.append(_note(
                "weight",
                "Same syllables, different weights",
                "The syllable count is right but a long and a short are swapped; check the vowels "
                "(a zabar, zer or pesh may be missing, or a letter is doubled with tashdeed).",
            ))
    return out
