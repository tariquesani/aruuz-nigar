"""
Verb forms the dictionary lacks, read from the infinitive it has.

سمجھتے is not in the dictionary but سمجھنا (-=x) is. Both are the stem سمجھ
and one more syllable, so they weigh the same: sa-majh-te, not sam-jha-te.
"""

from typing import List, Optional, Tuple

from aruuz.database.word_lookup import WordLookup
from aruuz.models import Words

# Endings that, like the نا of the infinitive, are one syllable opening with
# a consonant.
_ENDINGS = ("تیں", "نیں", "تا", "تے", "تی", "نے", "نی")


def _infinitive_codes(stem: str, lookup: WordLookup) -> List[str]:
    probe = Words()
    probe.word = stem + "نا"
    probe = lookup.find_word(probe)
    return [code for code in dict.fromkeys(probe.code) if code]


def verb_readings(bare: str, lookup: Optional[WordLookup]) -> Tuple[List[str], str]:
    """
    (codes, infinitive) for a verb form, or ([], "").

    Call it only for a word the dictionary lacks: a word it has, such as خدیو
    or پلیو, is never a verb form by accident of its last letters.

    Args:
        bare: the word without diacritics
        lookup: the dictionary; None gives no readings
    """
    if lookup is None:
        return [], ""
    for ending in _ENDINGS:
        if bare.endswith(ending) and len(bare) >= len(ending) + 2:
            stem = bare[: -len(ending)]
            # Inside the word a syllable the dictionary marks "x" is long (kar in
            # کرنے); the ending's own vowel is word-final, so it is flexible.
            codes = [code[:-1].replace("x", "=") + "x" for code in _infinitive_codes(stem, lookup)]
            return list(dict.fromkeys(codes)), stem + "نا" if codes else ""
    if bare.endswith("یو") and len(bare) >= 4:
        stem = bare[:-2]
        # رکھیو is rakh-yo or ra-khi-yo; only for a stem of one closed
        # syllable. A stem like دھ (دھنا is -x) is short and has neither.
        if any(len(code) == 2 and code[0] != "-" for code in _infinitive_codes(stem, lookup)) and stem[-1] not in "اویے":
            return ["=x", "--x"], stem + "نا"
    return [], ""
