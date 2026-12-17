"""
Text processing utilities.

This module handles cleaning and processing of Urdu text.
"""

import re
from typing import Pattern

# Patterns for replacements
_ALEF_MAD_PATTERN: Pattern[str] = re.compile("(\u0627)(\u0653)")  # ا + madd -> آ
_HEH_GOAL_PATTERN: Pattern[str] = re.compile("(\u06C2)")  # ہ with hamza above -> ۂ

# Characters to strip from lines (punctuation and noise)
_STRIP_CHARS = [
    ",", "\"", "*", "'", "-", "۔", "،", "?", "!", "ؔ", "؟", "‘", "(", ")", "؛",
    ";", "\u200B", "\u200C", "\u200D", "\uFEFF", ".", "ؒ", "؎", "=", "ؑ", "ؓ",
    "\uFDFD", "\uFDFA", ":", "’"
]


# Precomposed or Arabic letter forms -> the forms used in the dictionary.
_LETTER_FOLD = str.maketrans({
    "\u06D3": "\u0626\u06D2",  # ۓ  -> ئے
    "\u06C0": "\u06C1\u0654",  # ۀ  -> ۂ (heh + hamza: izafat)
    "\u0643": "\u06A9",         # ك  -> ک
    "\u064A": "\u06CC",         # ي  -> ی
    "\u0647": "\u06C1",         # ه  -> ہ
})


def clean_word(word: str) -> str:
    """
    Clean an Urdu word by applying character-level replacements.

    - Replace final ئ with یٔ
    - Replace ا + madd (\u0653) with آ
    - Replace \u06C2 with \u06C1\u0654
    - Fold ۓ, ۀ and Arabic ك ي ه into Urdu forms (_LETTER_FOLD)
    - Move a word-final izafat zer after a shadda
    """
    if not word:
        return ""

    cleaned = word

    # Fold letter forms the dictionary does not use into the forms it does.
    # Without this, words typed with them miss the lookup and fall back to
    # heuristics (e.g. براۓ scanned -=- instead of -=x).
    cleaned = cleaned.translate(_LETTER_FOLD)

    # A word-final shadda after the izafat zer (قِّ) hides the zer from the
    # izafat check, which looks at the last mark. Put the zer last (قِّ -> قِّ).
    if cleaned.endswith("\u0650\u0651"):
        cleaned = cleaned[:-2] + "\u0651\u0650"

    # If word ends with ئ, replace with یٔ
    if cleaned.endswith("ئ"):
        cleaned = cleaned[:-1] + "یٔ"

    # Apply regex replacements
    cleaned = _ALEF_MAD_PATTERN.sub("آ", cleaned)
    cleaned = _HEH_GOAL_PATTERN.sub("\u06C1\u0654", cleaned)  # ۂ

    return cleaned


def clean_line(line: str) -> str:
    """
    Clean a line of Urdu text by removing punctuation and zero-width characters.

    Args:
        line: Input line of Urdu text

    Returns:
        Cleaned line with unwanted characters removed.
    """
    if not line:
        return ""

    cleaned = line
    for ch in _STRIP_CHARS:
        cleaned = cleaned.replace(ch, "")

    return cleaned


def handle_noon_followed_by_stop(words: list[str]) -> list[str]:
    """
    Split words that contain noon (ن or ں) immediately followed by a stop consonant.

    If a word contains "ن" or "ں" immediately followed by a stop consonant
    (ک، گ، ت، د، پ، ب، چ، ج), split it into two parts:
    1. Everything up to and including the stop consonant
    2. The remaining suffix
    3. Excludes word-initial "ان" - this is a special case that should not be split

    Args:
        words: List of Urdu words

    Returns:
        List of words with matching words split into two parts.
        Word order is preserved.
    """
    # Stop consonants: ک، گ، ت، د، پ، ب، چ، ج
    stop_consonants = "کگتدپبچج"

    result = []
    for word in words:
        if not word:
            result.append(word)
            continue
        
        # Find noon followed by a stop consonant, excluding word-initial "ان"
        found_split = False
        # Not the best way to do this, but it works for now, A better way would be
        # to use is_post_vocalic_nasal function from ChatGPT thread.
        for i in range(len(word) - 1):
            if (
                word[i] in ("ن", "ں")
                and word[i + 1] in stop_consonants
                and not (i == 0 and word[i] == "ن")        # block نکما, نمک
                and not (i == 1 and word.startswith("ان")) # excludes word-initial "ان"
            ):

                # Split at position after stop consonant
                # First part: everything up to and including stop consonant
                first_part = word[:i + 2]
                # Second part: remaining suffix
                second_part = word[i + 2:]
                
                # Do not allow splits that produce vowel-less fragments
                if second_part and not any(ch in "اآییوے" for ch in second_part):
                    continue

                result.append(first_part)
                if second_part:
                    result.append(second_part)
                found_split = True
                break
        
        # If no split found, add word unchanged
        if not found_split:
            result.append(word)
    
    return result


__all__ = ["clean_word", "clean_line", "handle_noon_followed_by_stop"]

