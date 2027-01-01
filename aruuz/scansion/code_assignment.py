"""
Code Assignment Logic

Main heuristic-based code assignment function.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from aruuz.models import Words

from aruuz.utils.araab import ARABIC_DIACRITICS, remove_araab
from .length_scanners import (
    length_one_scan, length_two_scan, length_three_scan,
    length_four_scan, length_five_scan
)
from .syllabifier import syllabify_readings
from .word_analysis import is_vowel_plus_h

_HEH_LETTERS = frozenset("ہه")
_LONG_ALIF = frozenset("اآ")
_LONG_VOWELS = frozenset("اویے")
_GLIDE_LETTERS = frozenset("ویےئؤ")
_ZABAR = "\u064E"
_ZER = "\u0650"
_PESH = "\u064F"
_KHARI_ZABAR = "\u0670"
_SHORT_VOWEL_MARKS = frozenset((_ZABAR, _ZER, _PESH))


def compute_scansion(word: 'Words') -> str:
    """
    Main method that assigns scansion code to a word using heuristics.
    
    This method processes the word, removes special characters,
    splits into syllables if taqti is available, and calls appropriate
    length-based scan methods.
    
    Args:
        word: Words object containing word and taqti information
        
    Returns:
        Scansion code string (e.g., "=-=", "x", etc.)
    """
    # Initialize tracking properties
    word.heuristic_scanner_used = None
    word.heuristic_taqti_used = False
    word.scan_alternate_codes = []
    
    # Create trace list for length_*_scan functions
    trace_steps = []
    
    # Remove araab and special characters
    word1 = remove_araab(word.word)
    word1 = word1.replace("\u06BE", "").replace("\u06BA", "")  # Remove ھ and ں
    
    code = ""
    
    # Handle simple cases first
    if len(word1) == 1:
        word.heuristic_scanner_used = "length_one_scan"
        # SINGLE_SYLLABLE: standalone one-character word
        # Reason: independent syllable, no surrounding context
        code = length_one_scan(word.word, trace=trace_steps)
        word.scan_trace_steps = trace_steps.copy()
        word.scansion_generation_steps.append("APPLIED_LENGTH_ONE_SCAN")
        return code
    elif len(word1) == 2:
        word.heuristic_scanner_used = "length_two_scan"
        code = length_two_scan(word.word, trace=trace_steps)
        word.scan_trace_steps = trace_steps.copy()
        word.scansion_generation_steps.append("APPLIED_LENGTH_TWO_SCAN")
        return code
    
    # For longer words, use taqti if available
    if word.taqti and len(word.taqti) > 0:
        word.heuristic_taqti_used = True
        residue = word.taqti[-1].strip()
        # Remove ھ and ں from taqti
        residue = residue.replace("\u06BE", "").replace("\u06BA", "")
        
        # Split by '+' or space
        delimiters = ['+', ' ']
        sub_strings = []
        current = ""
        for char in residue:
            if char in delimiters:
                if current.strip():
                    sub_strings.append(current.strip())
                current = ""
            else:
                current += char
        if current.strip():
            sub_strings.append(current.strip())
        
        # Append step for taqti segmentation (only if segments exist)
        if sub_strings:
            word.scansion_generation_steps.append(f"USED_TAQTI_BASED_HEURISTIC_SEGMENTATION:count={len(sub_strings)}")
        
        # Process each substring
        for seg_index, sub_string in enumerate(sub_strings):
            if not sub_string:
                continue
            
            # Add trace message for taqti substring processing
            trace_steps.append(f"PROCESSING_TAQTI_SUBSTRING: substr={sub_string}")
            
            # Remove ھ and ں for length calculation
            stripped_len = len(remove_araab(sub_string.replace("\u06BE", "").replace("\u06BA", "")))
            
            if stripped_len == 1:
                if word.heuristic_scanner_used is None:
                    word.heuristic_scanner_used = "length_one_scan"
                # SINGLE_SYLLABLE: taqti residue of length 1
                # Reason: fragment produced after syllabic split; treated like standalone mora
                code += length_one_scan(sub_string, trace=trace_steps)
            elif stripped_len == 2:
                if word.heuristic_scanner_used is None:
                    word.heuristic_scanner_used = "length_two_scan"
                # Add trace messages for manual length-2 processing
                trace_steps.append(f"L2S| INPUT_SUBSTRING: substr={sub_string}")
                sub_string_no_aspirate = sub_string.replace("\u06BE", "").replace("\u06BA", "")
                trace_steps.append(f"L2S| AFTER_REMOVING_HAY_AND_NUN: result={sub_string_no_aspirate}")
                stripped = remove_araab(sub_string_no_aspirate)
                # Case 1: alif madd (special long, splittable)
                if stripped and stripped[0] == 'آ':
                    code += "=-"
                    trace_steps.append("L2S| DETECTED_ALIF_MADD_START: return_code=-=")
                # Case 2: inherent long vowel. The vowel is the second letter:
                # a و or ی that opens the syllable is a consonant (وَح in وحشی).
                elif stripped[1:] in _LONG_VOWELS:
                    code += "="
                    trace_steps.append(f"L2S| DETECTED_INHERENT_LONG_VOWEL: return_code==")
                # Case 3: closed syllable (چَش in چشمہ) is long, as in
                # length_two_scan()
                elif _is_closed_syllable(sub_string_no_aspirate, sub_strings[seg_index + 1:], word):
                    code += "="
                    trace_steps.append("L2S| DETECTED_CLOSED_SYLLABLE: return_code==")
                # Case 4: anything else may be long or short
                else:
                    code += "x"
                    trace_steps.append("L2S| DETECTED_CLOSED_SHORT_VOWEL_SYLLABLE: return_code=x")
            elif stripped_len == 3:
                if word.heuristic_scanner_used is None:
                    word.heuristic_scanner_used = "length_three_scan"
                code += length_three_scan(sub_string, trace=trace_steps)
            elif stripped_len == 4:
                if word.heuristic_scanner_used is None:
                    word.heuristic_scanner_used = "length_four_scan"
                code += length_four_scan(sub_string, trace=trace_steps)
            elif stripped_len >= 5:
                if word.heuristic_scanner_used is None:
                    word.heuristic_scanner_used = "length_five_scan"
                code += length_five_scan(sub_string, trace=trace_steps)
        
        # Handle word-end flexible syllable
        word_end_rule_applied = False
        silent_he_applied = False
        if code and (code[-1] == '=' or code[-1] == 'x'):
            he_kind = _final_he_kind(word, word1, sub_strings)
            if he_kind == "silent":
                code = code[:-1] + "x"
                word_end_rule_applied = True
                silent_he_applied = True
            elif he_kind == "pronounced":
                code = code[:-1] + "="
                word_end_rule_applied = True
            elif len(word1) > 0 and is_vowel_plus_h(word1[-1]):
                # Check language for Arabic/Persian rules
                if word.language and len(word.language) > 0:
                    is_arabic = any(lang == "عربی" for lang in word.language) and not word.modified
                    is_persian = any(lang == "فارسی" for lang in word.language) and word1[-1] == 'ا' and not word.modified
                    
                    if is_arabic or is_persian:
                        code = code[:-1] + "="
                        word_end_rule_applied = True
                    else:
                        code = code[:-1] + "x"
                        word_end_rule_applied = True
                else:
                    code = code[:-1] + "x"
                    word_end_rule_applied = True
        
        # Append step for word-final rule if it was applied
        if silent_he_applied:
            word.scansion_generation_steps.append("APPLIED_WORD_FINAL_SILENT_HEH_RULE")
        elif word_end_rule_applied:
            word.scansion_generation_steps.append("APPLIED_WORD_FINAL_VOWEL_H_RULE")
        
        # Append scanner step (once per word) if not already appended for early returns
        if word.heuristic_scanner_used:
            # Check if any scanner step already exists
            scanner_steps_exist = any(
                any(scanner in step for scanner in [
                    "length_one_scan", "length_two_scan", "length_three_scan",
                    "length_four_scan", "length_five_scan", "syllabifier"
                ]) for step in word.scansion_generation_steps
            )
            if not scanner_steps_exist:
                word.scansion_generation_steps.append(f"APPLIED_HEURISTIC_SCANNER_USED:scanner={word.heuristic_scanner_used}")
    else:
        # No taqti available - use heuristics based on word length
        if len(word1) == 3:
            word.heuristic_scanner_used = "length_three_scan"
            code = length_three_scan(word.word, trace=trace_steps)
            word.scansion_generation_steps.append("APPLIED_LENGTH_THREE_SCAN")
        elif len(word1) == 4:
            word.heuristic_scanner_used = "length_four_scan"
            code = length_four_scan(word.word, trace=trace_steps)
            word.scansion_generation_steps.append("APPLIED_LENGTH_FOUR_SCAN")
        elif len(word1) >= 6:
            # Six letters and more used to go through the five-letter branches,
            # which read only indices 0..4. Scan the whole word, and keep the
            # older five-letter code beside that reading.
            word.heuristic_scanner_used = "syllabifier"
            readings = syllabify_readings(word.word, trace=trace_steps)
            code = readings[0] if readings else ""
            old_alternates: List[str] = []
            old_code = length_five_scan(word.word, trace=trace_steps, alternates=old_alternates)
            alternates = []
            for item in readings[1:] + [old_code] + old_alternates:
                if item and item != code and item not in alternates:
                    alternates.append(item)
            if not code:
                code = old_code
                alternates = [alt for alt in old_alternates if alt and alt != code]
                word.heuristic_scanner_used = "length_five_scan"
            word.scan_alternate_codes = alternates
            word.scansion_generation_steps.append("APPLIED_SYLLABIFIER")
        elif len(word1) >= 5:
            word.heuristic_scanner_used = "length_five_scan"
            alternates: List[str] = []
            code = length_five_scan(word.word, trace=trace_steps, alternates=alternates)
            word.scan_alternate_codes = [alt for alt in alternates if alt and alt != code]
            word.scansion_generation_steps.append("APPLIED_LENGTH_FIVE_SCAN")
        else:
            code = "-"  # Default fallback

        # Unknown words have no taqti. A final silent ہ is still flexible.
        code, silent_he_applied = _apply_silent_he_to_code(word, word1, code, None)
        if silent_he_applied:
            word.scan_alternate_codes = [
                _apply_silent_he_to_code(word, word1, alt, None)[0]
                for alt in word.scan_alternate_codes
            ]
            word.scansion_generation_steps.append("APPLIED_WORD_FINAL_SILENT_HEH_RULE")
    
    # Copy trace to word before returning
    word.scan_trace_steps = trace_steps.copy()
    return code


def _is_closed_syllable(segment: str, following: List[str], word: 'Words') -> bool:
    """
    True if a two-letter taqti segment is consonant + vowel + consonant.

    Three kinds stay flexible, because verse also uses them open:
    - a final ہ, which may be silent (ہ in نالہ);
    - a consonant that is doubled across the syllables (اُم + مید, ٹَل + لے),
      or that ہ follows (اُن + ہوں);
    - ن or م in a word that is not Persian or Arabic, where it may only
      colour the vowel (سَن + وَر, سَم + بھال). زِن + دَگی stays long.
    """
    bare = remove_araab(segment)
    if len(bare) != 2 or bare[1] in _HEH_LETTERS or segment.rstrip()[-1] in _SHORT_VOWEL_MARKS:
        return False
    if not following:
        return True
    opens = remove_araab(following[0])[:1]
    if opens == bare[1] or opens in _HEH_LETTERS:
        return False
    # The language of this entry: گندا has a Persian and a local one. Rows of
    # the variations table give none and belong to the first entry.
    languages = word.language or [""]
    entry = len(word.taqti) - 1
    language = languages[entry] if 0 <= entry < len(languages) else languages[0]
    return language in ("عربی", "فارسی") or bare[1] not in "نم"


def _letter_marks(text: str) -> list[tuple[str, str]]:
    """Split text into letters and the diacritics written on each letter."""
    pairs: list[tuple[str, str]] = []
    for char in text:
        if char in ARABIC_DIACRITICS:
            if pairs:
                letter, marks = pairs[-1]
                pairs[-1] = (letter, marks + char)
            continue
        # Skip spaces, "+" and stray symbols left in dictionary entries.
        if not char.isalpha():
            continue
        pairs.append((char, ""))
    return pairs


def _final_he_letters(word: 'Words', sub_strings: list[str] | None) -> list[tuple[str, str]]:
    """Return the marked letters of the best source that ends in ہ, or an empty list.

    Taqti comes first, then muarrab, then the written word. Some taqti spells a
    pronounced ہ as ہی (بعینہ is نِہی), so only the muarrab shows its vowel.
    """
    sources = [
        sub_strings[-1] if sub_strings else "",
        word.muarrab[-1] if word.muarrab else "",
        word.word or "",
    ]
    for source in sources:
        pairs = _letter_marks(source)
        if len(pairs) >= 2 and pairs[-1][0] in _HEH_LETTERS:
            return pairs
    return []


def _final_he_kind(word: 'Words', bare_word: str, sub_strings: list[str] | None) -> str | None:
    """Classify a word-final ہ as silent, pronounced, or not a final-he case.

    Silent: ہ after a consonant with zabar, or after an unmarked consonant.
    Pronounced: ہ after a consonant with zer or pesh.
    ہ after a long vowel is left to the existing word-end vowel rule.
    """
    if len(bare_word) < 2 or bare_word[-1] not in _HEH_LETTERS:
        # bare_word may already have folded forms; also accept the written word
        written = remove_araab(word.word or "")
        if len(written) < 2 or written[-1] not in _HEH_LETTERS:
            return None

    pairs = _final_he_letters(word, sub_strings)
    if not pairs:
        return None

    prev_letter, prev_marks = pairs[-2]
    # Khari zabar is a long vowel, as in اِلٰہ (ilaah).
    if _KHARI_ZABAR in prev_marks:
        return None
    # Zabar makes و and ی consonants, as in وَہ (jalwah).
    if _ZABAR in prev_marks:
        return "silent"
    if prev_letter in _LONG_ALIF:
        return None
    if _ZER in prev_marks or _PESH in prev_marks:
        return "pronounced"
    if prev_letter in _GLIDE_LETTERS:
        return None
    if not _SHORT_VOWEL_MARKS.intersection(prev_marks):
        return "silent"
    return None


def _apply_silent_he_to_code(
    word: 'Words',
    bare_word: str,
    code: str,
    sub_strings: list[str] | None,
) -> tuple[str, bool]:
    """Make a silent final ہ flexible, keeping the long reading available."""
    if not code or code[-1] not in ("=", "x"):
        return code, False
    if _final_he_kind(word, bare_word, sub_strings) != "silent":
        return code, False
    if code[-1] == "=":
        return code[:-1] + "x", True
    return code, True
