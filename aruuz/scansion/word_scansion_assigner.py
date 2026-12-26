"""
Word Scansion Assigner Service

Service class for assigning scansion codes to words.
Handles database lookup, heuristics fallback, and compound word splitting.
"""

from typing import List, Optional

from aruuz.database.word_lookup import WordLookup
from aruuz.utils.araab import remove_araab
from aruuz.models import Words
from .code_assignment import compute_scansion
from .length_scanners import length_two_scan
from .explain_logging import get_explain_logger


class WordScansionAssigner:
    """
    Service class for word code assignment.
    
    Handles:
    - Database lookup (Strategy 1)
    - Heuristics fallback (Strategy 2)
    - Compound word splitting (Strategy 3)
    """
    
    def __init__(self, word_lookup: Optional[WordLookup] = None):
        """
        Initialize WordScansionAssigner.
        
        Args:
            word_lookup: Optional WordLookup instance for database access
        """
        self.word_lookup = word_lookup
    
    def assign_code_to_word(self, word: Words) -> Words:
        """
        Assign scansion code to a word in-place using database lookup (if available) or heuristics.
        
        This method:
        1. Tries database lookup first (if available)
        2. Falls back to heuristics using the compute_scansion function
        3. If heuristics fail (empty code) and word length > 4, tries compound word splitting
        
        Args:
            word: Words object to assign code to
            
        Returns:
            Words object with code assigned
        """
        # If word already has codes, return as is
        if len(word.code) > 0:
            word.assignment_method = "already_assigned"
            return word
        
        # Initialize tracking properties
        word.db_lookup_successful = False
        word.fallback_used = False
        
        # Strategy 1: Try database lookup first (if available)
        if self.word_lookup is not None:
            try:
                word = self.word_lookup.find_word(word)
                
                # If database lookup found results
                if len(word.id) > 0:
                    word.db_lookup_successful = True
                    # Apply special 3-character word handling
                    word = self._apply_db_variations(word)
                    # سمجھیے (sa-ma-jhi-ye), رکھیو (rakh-yo / ra-khi-yo)
                    for alt in self._verb_codes(word)[1]:
                        if alt not in word.code:
                            word.code.append(alt)
                            word.scansion_generation_steps.append(f"VERB_STEM_READING:code={alt}")
                    self._add_rule_readings(word)
                    # Log successful code assignment from database
                    if len(word.code) > 0:
                        word.assignment_method = "database"
                        # Append assignment summary step
                        word.scansion_generation_steps.append(f"ASSIGNED_CODE_CANDIDATES_DATABASE:count={len(word.code)}")
                        explain_logger = get_explain_logger()
                        codes_str = ', '.join(word.code)
                        explain_logger.info(f"RULE | Word ('{word.word}') | Assigned code '{codes_str}' | Source: database")
                    return word
            except Exception:
                # On any DB error, fall back to heuristics
                word.fallback_used = True
                pass
        
        # Strategy 2: Fallback to heuristics
        if not word.db_lookup_successful:
            word.fallback_used = True
        code = compute_scansion(word)

        # Strategy 2b: derive from a dictionary form (امتحاں from امتحان,
        # بیتابی from بیتاب). Added in front of the heuristic code, which is
        # kept as an alternative so no previous match is lost.
        # Heuristic dual readings (length_five_scan's, e.g. روکیے) stay as
        # alternatives after the derived codes.
        derived = self._derived_codes(word) if self.word_lookup is not None else []
        if derived and word.scan_alternate_codes:
            # keep the heuristic pair first; add a derived reading only when
            # neither covers it (کھینچا: کھینچ + ا gives =x, two syllables)
            word.code = []
            for c in ([code] if code else []) + list(word.scan_alternate_codes):
                if c and c not in word.code:
                    word.code.append(c)
            extra = [d for d in derived if not any(self._covers(c, d) for c in word.code)]
            word.code.extend(extra)
            if extra:
                word.assignment_method = "derived_from_dictionary"
                word.scansion_generation_steps.append(f"DERIVED_FROM_DICTIONARY_FORM:codes={','.join(extra)}")
            return word
        if derived:
            word.code = []
            for c in derived + ([code] if code else []):
                if c and c not in word.code:
                    word.code.append(c)
            for alt in word.scan_alternate_codes:
                if alt and alt not in word.code:
                    word.code.append(alt)
            word.assignment_method = "derived_from_dictionary"
            word.scansion_generation_steps.append(f"DERIVED_FROM_DICTIONARY_FORM:codes={','.join(derived)}")
            return word
        
        # Verb stems (سمجھ، ٹپک، نکل، رکھ): the stem keeps its own weight
        # before a consonant ending, sa-majh-te (-==), never sam-jha-te.
        verb_first, verb_alts = self._verb_codes(word)
        if verb_first:
            word.scansion_generation_steps.append(f"VERB_STEM_READING:codes={','.join(verb_first)}")
            code = verb_first[0]
            word.scan_alternate_codes = list(verb_first[1:]) + [c for c in word.scan_alternate_codes if c not in verb_first]
        # A partly vowelled word (کُھلتا، اُگتی، گِھستا) can be misread from
        # its marks; the bare spelling's reading is offered beside it.
        bare_alt = self._bare_spelling_code(word) if code and not verb_first else None
        if bare_alt and bare_alt != code and bare_alt not in word.scan_alternate_codes:
            word.scan_alternate_codes = [bare_alt] + list(word.scan_alternate_codes)
            word.scansion_generation_steps.append(f"BARE_SPELLING_READING:code={bare_alt}")

        # Strategy 3: Try compound word splitting if heuristics failed
        # C#: if (stripped.Length > 4 && code.Equals(""))
        stripped = remove_araab(word.word)
        if len(stripped) > 4 and code == "":
            # Try compound word splitting
            word_result = self._split_compound_word(word)
            # If compound_word found a valid split (has codes), use it
            if len(word_result.code) > 0:
                word_result.assignment_method = "compound_split"
                word_result.fallback_used = True  # Compound splitting is a fallback
                # Append assignment summary step
                word_result.scansion_generation_steps.append(f"ASSIGNED_CODE_CANDIDATES_COMPOUND_SPLIT:count={len(word_result.code)}")
                # Log successful code assignment from compound word splitting
                explain_logger = get_explain_logger()
                codes_str = ', '.join(word_result.code)
                explain_logger.info(f"RULE | Word ('{word_result.word}') | Assigned code '{codes_str}' | Source: compound word splitting")
                return word_result
            # Otherwise, continue with empty code (will be stored below)
        
        # Store code in word. Alternate readings stay beside the primary so
        # a line that already matches through the older code still matches.
        word.code = [code]
        for alt in word.scan_alternate_codes:
            if alt and alt not in word.code:
                word.code.append(alt)
        # Noon ghunna: a ن between a long vowel and a consonant is usually
        # nasal and weighs nothing (کھینچا = khee(n)-chaa, پانچ, باندھ).
        # Offered as another reading; the meter picks.
        if code:
            for alt in self._ghunna_codes(word):
                if alt not in word.code:
                    word.code.append(alt)
                    word.scansion_generation_steps.append(f"NOON_GHUNNA_READING:code={alt}")
            for alt in verb_alts:
                if alt not in word.code:
                    word.code.append(alt)
                    word.scansion_generation_steps.append(f"VERB_STEM_READING:code={alt}")
            self._add_rule_readings(word)
            # Compound of two dictionary words (دردمند = درد + مند = =-=):
            # each part keeps its own weight, so the cluster at the join is
            # read as in درد. Offered beside the heuristic reading.
            for alt, first, second in self._compound_alternatives(word):
                if alt not in word.code and not any(self._allows(c, alt) for c in word.code):
                    word.code.append(alt)
                    word.scansion_generation_steps.append(
                        f"COMPOUND_READING:first_part={first},second_part={second},code={alt}")
        
        # Set assignment method for heuristic path
        if word.assignment_method is None:
            word.assignment_method = "heuristic"
        
        # Log successful code assignment from heuristics (only if code is non-empty)
        if code:
            # Append assignment summary step
            word.scansion_generation_steps.append(f"ASSIGNED_SCANSION_CODE_HEURISTIC:code={code}")
            explain_logger = get_explain_logger()
            codes_str = ', '.join(word.code)
            explain_logger.info(f"RULE | Word ('{word.word}') | Assigned code '{codes_str}' | Source: heuristic")
        
        return word
    
    # Vowel-initial suffixes: (suffix, weight after a consonant-final base,
    # weight after a vowel-final base). Word-final vowels are flexible (x).
    _VOWEL_SUFFIXES = (
        ("ئیے", "-x", "-x"),
        ("یئے", "-x", "-x"),
        ("یے", "-x", "-x"),
        ("ئے", None, "x"),
        ("ئی", None, "x"),
        ("ی", "x", None),
        ("ے", "x", None),
        ("ا", "x", None),
    )
    _VOWEL_LETTERS = "اآوےیۓئ"

    def _lookup_codes(self, bare: str) -> List[str]:
        from aruuz.database.word_lookup import is_known_word
        if len(bare) < 2 or not is_known_word(bare):
            return []
        probe = Words()
        probe.word = bare
        try:
            found = self.word_lookup.find_word(probe)
        except Exception:
            return []
        if not found.id:
            return []
        codes = [c for c in found.code if c]
        if not codes and found.taqti:
            c = compute_scansion(found)
            codes = [c] if c else []
        return codes

    @staticmethod
    def _covers(have: str, new: str) -> bool:
        """True if reading `have` already allows everything `new` does."""
        return len(have) == len(new) and all(h == n or h == "x" or n == "x" for h, n in zip(have, new))

    @staticmethod
    def _allows(have: str, new: str) -> bool:
        """True if reading `have` allows every weight `new` does (stricter than _covers)."""
        return len(have) == len(new) and all(h == n or h == "x" for h, n in zip(have, new))

    _GHUNNA_RE = None

    def _ghunna_codes(self, word: Words) -> List[str]:
        """Readings of an unknown word with an inner ن taken as noon ghunna."""
        import re
        if WordScansionAssigner._GHUNNA_RE is None:
            # a long vowel letter (ا و ی ے), then ن with no vowel mark, then a
            # consonant it nasalises before (چ ج گ ک د ڈ ٹ ت س پ). Not before
            # ب or ش, where ن is usually a real consonant (جانب، دانش).
            WordScansionAssigner._GHUNNA_RE = re.compile(
                "(?<=[\u0627\u0648\u06cc\u06d2])\u0646(?![\u064b-\u065f\u0670])"
                "(?=[\u0686\u062c\u06af\u06a9\u062f\u0688\u0679\u062a\u0633\u067e])"
            )
        text = word.word or ""
        out: List[str] = []
        for m in WordScansionAssigner._GHUNNA_RE.finditer(text):
            if m.start() < 2:  # ان، ین at the start are not ghunna carriers
                continue
            probe = Words()
            probe.word = text[: m.start()] + text[m.end():]
            try:
                c = compute_scansion(probe)
            except Exception:
                c = ""
            if c and c not in out:
                out.append(c)
        return out

    def _derived_codes(self, word: Words) -> List[str]:
        """
        Codes for a word missing from the dictionary, derived from a form
        that is there. Returns [] if no rule applies.

        - final ں: امتحاں -> امتحان (x-=-), dropping the final consonant: x-=
        - vowel suffix on a known base: بیتاب (==-) + ی -> ===;
          بیخود (==) + ی -> =-x (the closing consonant opens the suffix);
          آرزو (=-=) + ئے -> =-=x
        """
        bare = remove_araab(word.word or "")
        out: List[str] = []
        # spelling variants of the polite verb ending: کیجیئے / کیجئے -> کیجیے
        for variant_end in ("یئے", "ئیے", "ئے"):
            if bare.endswith(variant_end) and len(bare) > 4 and not bare.endswith("ائے"):
                alt = bare[: -len(variant_end)] + "یے"
                if alt != bare:
                    out = self._lookup_codes(alt)
                    if out:
                        return out
        # izafat written on a hamza after a consonant: تریاکئِ = تریاکی + اضافت
        # (tir-yaa-ki-ye). Codes of the ی-form; the izafat rule then turns its
        # long final ی into a short one and adds the izafat syllable.
        if len(bare) >= 4 and bare.endswith("ئ") and bare[-2] not in self._VOWEL_LETTERS:
            base = bare[:-1] + "ی"
            out = self._lookup_codes(base)
            if not out:
                # the ی-form may itself be derived (پریشانی = پریشان + ی)
                probe = Words()
                probe.word = base
                # or only guessable by spelling rules, which read the plain
                # ی-form better than the hamza spelling (جانکاہی، دلفریبی)
                probe = self.assign_code_to_word(probe)
                out = [c for c in probe.code if c]
            if out:
                word.scansion_generation_steps.append("IZAFAT_HAMZA_AFTER_CONSONANT:base=" + bare[:-1] + "ی")
                return out
        if len(bare) >= 3 and bare.endswith("ں"):
            for c in self._lookup_codes(bare[:-1] + "ن"):
                out.append(c[:-1] if c.endswith("-") and len(c) > 1 else c)
            if out:
                return out
        for suffix, after_consonant, after_vowel in self._VOWEL_SUFFIXES:
            if not bare.endswith(suffix) or len(bare) - len(suffix) < 2:
                continue
            base = bare[: -len(suffix)]
            vowel_final = base[-1] in self._VOWEL_LETTERS
            weight = after_vowel if vowel_final else after_consonant
            if weight is None:
                continue
            for c in self._lookup_codes(base):
                if vowel_final:
                    out.append(c + weight)
                elif c.endswith("-"):
                    out.append(c[:-1] + weight[-1] if len(weight) == 1 else c[:-1] + weight)
                else:
                    out.append(c[:-1] + "-" + weight[-1] if len(weight) == 1 else c[:-1] + "-" + weight)
            if out:
                return list(dict.fromkeys(out))
        return []

    def _apply_db_variations(self, word: Words) -> Words:
        """
        Apply special 3-character word handling for DB results.
        
        Mirrors C# logic (lines 1846-1869) for post-processing database results.
        
        For 3-character words ending in 'ا' (alif):
        - If word starts with 'آ': add alternative code "==" or "=x" if not already present
        - If word doesn't start with 'آ': add alternative code "-=" or "-x" if not already present
        
        Args:
            word: Words object from database lookup
            
        Returns:
            Words object with additional code variations if applicable
        """
        # Remove araab and special characters (ھ \u06BE and ں \u06BA) for scansion purposes
        # C#: string subString = Araab.removeAraab(wrd.word.Replace("\u06BE", "").Replace("\u06BA", ""));
        sub_string = word.word.replace("\u06BE", "").replace("\u06BA", "")
        sub_string = remove_araab(sub_string)
        
        # C#: if (subString.Length == 3)
        if len(sub_string) == 3:
            # C#: if(subString[2] == 'ا')
            if sub_string[2] == 'ا':  # Third character is alif
                # C#: if (subString[0] == 'آ')
                if sub_string[0] == 'آ':  # First character is alif madd
                    # C#: if (!wrd.code[0].Equals("==") && !wrd.code[0].Equals("=x"))
                    if len(word.code) > 0 and word.code[0] != "==" and word.code[0] != "=x":
                        # C#: wrd.id.Add(-1);
                        # C#: wrd.code.Add("==");
                        word.id.append(-1)
                        word.code.append("==")
                        # Append step for 3-letter variation rule
                        word.scansion_generation_steps.append("APPLIED_3_LETTER_DB_VARIATION_RULE_EQ_EQ")
                else:  # First character is not alif madd
                    # C#: if (!wrd.code[0].Equals("-=") && !wrd.code[0].Equals("-x"))
                    if len(word.code) > 0 and word.code[0] != "-=" and word.code[0] != "-x":
                        # C#: wrd.id.Add(-1);
                        # C#: wrd.code.Add("-=");
                        word.id.append(-1)
                        word.code.append("-=")
                        # Append step for 3-letter variation rule
                        word.scansion_generation_steps.append("APPLIED_3_LETTER_DB_VARIATION_RULE_MINUS_EQ")
        
        return word
    
    def _plural_form(self, substr: str, len_param: int) -> Words:
        """
        Handle plural forms by removing suffix and trying base form.
        
        Removes araab, strips "ال" prefix if present, removes last `len_param`
        characters, then tries base form and base + "نا".
        
        Args:
            substr: Word substring to process
            len_param: Number of characters to remove from end
            
        Returns:
            Words object with populated id list if found in database
        """
        if self.word_lookup is None:
            # If word_lookup is unavailable, return empty Words
            wrd = Words()
            wrd.word = substr
            return wrd
        
        wrd = Words()
        wrd.word = substr
        substr = remove_araab(substr)
        
        # Strip "ال" prefix if present (matching C#: substr[0] == 'ا' && substr[1] == 'ل')
        if len(substr) >= 2 and substr[0] == 'ا' and substr[1] == 'ل':
            substr = substr[2:]
        
        # Remove last len_param characters to get base form
        # C#: substr.Remove(substr.Length - len, len) → Python: substr[:-len_param]
        form1 = substr[:-len_param] if len(substr) > len_param else substr
        form2 = form1 + "نا"
        
        # Try form1 first
        wrd.word = form1
        wrd = self.word_lookup.find_word(wrd)
        
        # If not found, try form2
        if len(wrd.id) == 0:
            wrd.word = form2
            wrd = self.word_lookup.find_word(wrd)
        
        return wrd
    
    def _plural_form_noon_ghunna(self, substr: str) -> Words:
        """
        Handle plural forms with noon ghunna.
        
        Removes araab, strips "ال" prefix if present, then searches for word as-is.
        
        Args:
            substr: Word substring to process
            
        Returns:
            Words object with populated id list if found in database
        """
        if self.word_lookup is None:
            # If word_lookup is unavailable, return empty Words
            wrd = Words()
            wrd.word = substr
            return wrd
        
        wrd = Words()
        wrd.word = substr
        substr = remove_araab(substr)
        
        # Strip "ال" prefix if present
        if len(substr) >= 2 and substr[0] == 'ا' and substr[1] == 'ل':
            substr = substr[2:]
        
        # Search for word as-is
        wrd.word = substr
        wrd = self.word_lookup.find_word(wrd)
        
        return wrd
    
    def _plural_form_aat(self, substr: str) -> Words:
        """
        Handle plurals ending in -ات (aat).
        
        Tries multiple forms:
        1. Base form (remove last 2 chars)
        2. Base + "ہ"
        3. Remove last 2 chars but keep 2nd-to-last char
        4. If ends in "یات", remove last 3 chars but keep 3rd-to-last char
        5. form5 (never initialized in C#, so this won't match)
        
        Args:
            substr: Word substring to process (should end in -ات)
            
        Returns:
            Words object with populated id list if found in database
        """
        if self.word_lookup is None:
            # If word_lookup is unavailable, return empty Words
            wrd = Words()
            wrd.word = substr
            return wrd
        
        wrd = Words()
        wrd.word = substr
        substr = remove_araab(substr)
        
        # Strip "ال" prefix if present
        if len(substr) >= 2 and substr[0] == 'ا' and substr[1] == 'ل':
            substr = substr[2:]
        
        length = len(substr)
        
        # form1: Remove last 2 characters (تصورات)
        # C#: substr.Remove(substr.Length - 2, 2) → Python: substr[:-2]
        form1 = substr[:-2] if length >= 2 else substr
        # form2: form1 + "ہ" (نظریہ،کلیہ)
        form2 = form1 + "ہ"
        # form3: Remove last 2 chars, but only 1 char (keep 2nd-to-last)
        # C#: substr.Remove(substr.Length - 2, 1) → Python: substr[:length-2] + substr[length-1:]
        form3 = substr[:length-2] + substr[length-1:] if length >= 2 else substr
        # form4: Remove last 3 chars, but only 1 char (keep 3rd-to-last)
        # C#: substr.Remove(substr.Length - 3, 1) → Python: substr[:length-3] + substr[length-2:]
        form4 = substr[:length-3] + substr[length-2:] if length >= 3 else substr
        # form5: Never initialized in C# code, but declared as empty string
        form5 = ""
        
        # Try form1 first
        wrd.word = form1
        wrd = self.word_lookup.find_word(wrd)
        
        if len(wrd.id) == 0:
            # Try form2
            wrd.word = form2
            wrd = self.word_lookup.find_word(wrd)
            if len(wrd.id) == 0:
                # Try form3
                wrd.word = form3
                wrd = self.word_lookup.find_word(wrd)
                if len(wrd.id) == 0:
                    # Check if ends in "یات" before trying form4
                    # C#: substr[length - 1] == 'ت' && substr[length - 2] == 'ا' && substr[length - 3] == 'ی'
                    if length >= 3 and substr[length - 1] == 'ت' and substr[length - 2] == 'ا' and substr[length - 3] == 'ی':
                        wrd.word = form4
                        wrd = self.word_lookup.find_word(wrd)
                        if len(wrd.id) == 0:
                            # Try form5 (though it's empty, matching C# behavior)
                            wrd.word = form5
                            wrd = self.word_lookup.find_word(wrd)
        
        return wrd
    
    def _plural_form_aan(self, substr: str) -> Words:
        """
        Handle plurals ending in -ان (aan).
        
        Tries multiple forms:
        1. Base form (remove last 2 chars)
        2. Base + "ہ"
        3. Base + "ا"
        4. Base + "نا"
        
        Args:
            substr: Word substring to process (should end in -ان)
            
        Returns:
            Words object with populated id list if found in database
        """
        if self.word_lookup is None:
            # If word_lookup is unavailable, return empty Words
            wrd = Words()
            wrd.word = substr
            return wrd
        
        wrd = Words()
        wrd.word = substr
        substr = remove_araab(substr)
        
        # Strip "ال" prefix if present
        if len(substr) >= 2 and substr[0] == 'ا' and substr[1] == 'ل':
            substr = substr[2:]
        
        length = len(substr)
        
        # form1: Remove last 2 characters (لڑکیاں)
        form1 = substr[:-2] if length >= 2 else substr
        # form2: form1 + "ہ" (رستوں)
        form2 = form1 + "ہ"
        # form3: form1 + "ا" (سودوں)
        form3 = form1 + "ا"
        # form4: form1 + "نا" (دکھاوں)
        form4 = form1 + "نا"
        
        # Try form1 first
        wrd.word = form1
        wrd = self.word_lookup.find_word(wrd)
        
        if len(wrd.id) == 0:
            # Try form2
            wrd.word = form2
            wrd = self.word_lookup.find_word(wrd)
            if len(wrd.id) == 0:
                # Try form3
                wrd.word = form3
                wrd = self.word_lookup.find_word(wrd)
                if len(wrd.id) == 0:
                    # Try form4
                    wrd.word = form4
                    wrd = self.word_lookup.find_word(wrd)
        
        return wrd
    
    def _plural_form_ye(self, substr: str) -> Words:
        """
        Handle plurals ending in -ی (ye).
        
        Tries multiple forms:
        1. Base + "نا" (where base = remove last 2 chars)
        2. Base (remove last 2 chars)
        
        Args:
            substr: Word substring to process (should end in -ی)
            
        Returns:
            Words object with populated id list if found in database
        """
        if self.word_lookup is None:
            # If word_lookup is unavailable, return empty Words
            wrd = Words()
            wrd.word = substr
            return wrd
        
        wrd = Words()
        wrd.word = substr
        substr = remove_araab(substr)
        
        # Strip "ال" prefix if present
        if len(substr) >= 2 and substr[0] == 'ا' and substr[1] == 'ل':
            substr = substr[2:]
        
        length = len(substr)
        
        # form1: Remove last 2 chars, then add "نا" (ستائے)
        # C#: substr.Remove(substr.Length - 2, 2) + "نا"
        form1 = (substr[:-2] if length >= 2 else substr) + "نا"
        # form2: Remove last 2 chars (استغنائے)
        form2 = substr[:-2] if length >= 2 else substr
        
        # Try form1 first
        wrd.word = form1
        wrd = self.word_lookup.find_word(wrd)
        
        # If not found, try form2
        if len(wrd.id) == 0:
            wrd.word = form2
            wrd = self.word_lookup.find_word(wrd)
        
        return wrd
    
    def _plural_form_postfix_aan(self, substr: str) -> Words:
        """
        Handle plurals with -ان postfix.
        
        Removes last 2 characters (the -ان suffix) and searches for base form.
        
        Args:
            substr: Word substring to process (should end in -ان)
            
        Returns:
            Words object with populated id list if found in database
        """
        if self.word_lookup is None:
            # If word_lookup is unavailable, return empty Words
            wrd = Words()
            wrd.word = substr
            return wrd
        
        wrd = Words()
        wrd.word = substr
        substr = remove_araab(substr)
        
        # Strip "ال" prefix if present
        if len(substr) >= 2 and substr[0] == 'ا' and substr[1] == 'ل':
            substr = substr[2:]
        
        length = len(substr)
        
        # form1: Remove last 2 characters
        form1 = substr[:-2] if length >= 2 else substr
        
        # Search for base form
        wrd.word = form1
        wrd = self.word_lookup.find_word(wrd)
        
        return wrd
    
    # Endings that start with a consonant (تا تی تے نا نی نے, with ں)
    _VERB_CONS_SUFFIXES = ("تیں", "نیں", "تا", "تی", "تے", "نا", "نی", "نے")
    _NOT_STEM = set("اآویےیۓئہءع")

    def _verb_stem_code(self, stem: str) -> str:
        """'-=' for a samajh-type stem, '=' for a rakh-type stem, else ''."""
        codes = self._lookup_codes(stem)
        if codes:
            for c in codes:
                if c in ("-=", "="):
                    return c
            return ""
        letters = stem.replace("\u06BE", "")
        if len(letters) == 3 and not (set(letters) & self._NOT_STEM):
            return "-="
        return ""

    def _verb_codes(self, word: Words):
        """
        Readings of a verb built on a known stem. Returns (replace, extra):
        `replace` overrides the heuristic code, `extra` is offered beside it.

        - stem + تا/تی/تے/نا/نی/نے: the stem keeps its weight; سمجھتے is
          sa-majh-te (-=x), ٹپکتی ṭa-pak-tī.
        - samajh-type stem + یے: سمجھیے is sa-ma-jhi-ye (---x).
        - rakh-type stem + یو: رکھیو is rakh-yo (=x) or ra-khi-yo (--x).
        """
        if self.word_lookup is None:
            return [], []
        bare = remove_araab(word.word)
        if len(bare) < 4:
            return [], []
        for suf in self._VERB_CONS_SUFFIXES:
            if bare.endswith(suf) and len(bare) > len(suf) + 1:
                stem = bare[: -len(suf)]
                sc = self._verb_stem_code(stem)
                if sc == "-=":
                    return [sc + "x"], []
                break
        if bare.endswith("یے") and len(bare) > 4:
            if self._verb_stem_code(bare[:-2]) == "-=":
                return [], ["---x"]
        if bare.endswith("یو") and len(bare) > 3:
            if self._verb_stem_code(bare[:-2]) == "=":
                return [], ["=x", "--x"]
        return [], []

    def _bare_spelling_code(self, word: Words) -> str:
        """Heuristic code of the word without its vowel marks, if it has any."""
        bare = remove_araab(word.word)
        if bare == word.word or len(bare) < 3:
            return ""
        probe = Words()
        probe.word = bare
        try:
            c = compute_scansion(probe)
        except Exception:
            return ""
        return c or ""

    # ---- readings from rules given by the project's prosodist -------------
    _VOWEL_LETTERS = set("اآویےۓئہءع")

    def _stem_codes(self, stem: str) -> List[str]:
        """Dictionary codes of a stem, else its heuristic code."""
        codes = list(dict.fromkeys(self._lookup_codes(stem)))
        if codes:
            return codes
        if len(stem) < 2:
            return []
        probe = Words()
        probe.word = stem
        try:
            c = compute_scansion(probe)
        except Exception:
            return []
        return [c] if c else []

    def _rule_readings(self, word: Words) -> List[tuple]:
        """
        (code, rule) readings from these rules:

        - X + ور (نامور naam-war, جانور): X keeps its weight, ور is long.
        - X و Y, waw of joining (سروپا sa-ro-paa, حشرونشر hash-ro-nashr): X's
          last consonant takes the و as a short syllable.
        - plural ان with izafat (شہیدانِ sha-hee-daa-ne, ساکنانِ saa-ki-naa-ne):
          the stem's last consonant opens a long syllable with ا; ن is left as
          a lone consonant (-), which the line's izafat rule turns into the zer
          syllable.
        - ائیاں (آرائیاں aa-raa-i-yaan): ئی short, یاں long.
        - ائیے (ہوجائیے ho-jaa-i-ye, فرمائیے): ئی short, یے long.
        - word in ہ + گی (برہنگی ba-rah-na-gī): the short a before گی stays.
        - consonant + یہ after a long vowel (ناصیہ naa-si-yah, غالیہ): both
          last syllables may be short or long.
        """
        bare = remove_araab(word.word).replace("\u06BE", "")
        out: List[tuple] = []

        def add(code, rule):
            if code and (code, rule) not in out:
                out.append((code, rule))

        def long_last(c):
            return c[:-1] + "=" if c and c[-1] in "x-" else c

        # X + ور
        if len(bare) >= 4 and bare.endswith("ور"):
            for c in self._lookup_codes(bare[:-2]):
                add(c + "=", "SUFFIX_WAR")
        # waw of joining
        for i in range(2, len(bare) - 1):
            if bare[i] != "و":
                continue
            x, y = bare[:i], bare[i + 1:]
            if len(y) < 2 or x[-1] in self._VOWEL_LETTERS:
                continue
            cx, cy = self._lookup_codes(x), self._lookup_codes(y)
            for a in dict.fromkeys(cx):
                a2 = a[:-1] + "--" if a.endswith(("=", "x")) else a
                for b in dict.fromkeys(cy):
                    add(a2 + b, "WAW_OF_JOINING")
        # plural ان + izafat
        if word.word.endswith("\u0650") and len(bare) >= 4 and bare.endswith("ان"):
            for c in self._stem_codes(bare[:-2]):
                if c.endswith("-"):
                    add(c[:-1] + "=" + "-", "PLURAL_AAN_IZAFAT")
                elif c.endswith(("=", "x")):
                    add(c[:-1] + "-=" + "-", "PLURAL_AAN_IZAFAT")
        # ائیاں
        if len(bare) >= 5 and bare.endswith("ائیاں"):
            for c in self._stem_codes(bare[:-4]):
                add(long_last(c) + "-=", "AAIYAAN")
        # ائیے
        if len(bare) >= 4 and bare.endswith("ائیے"):
            stem = bare[:-3]
            codes = self._lookup_codes(stem)
            if not codes and stem.endswith("جا") and len(stem) > 2:
                codes = [long_last(c) + "=" for c in self._stem_codes(stem[:-2])]
            for c in dict.fromkeys(codes or self._stem_codes(stem)):
                add(long_last(c) + "-=", "AAIYE")
        # word in ہ + گی (برہنہ → برہنگی ba-rah-na-gī, تشنہ → تشنگی): the ہ's
        # short a stays before گی
        if len(bare) >= 4 and bare.endswith("گی"):
            for c in dict.fromkeys(self._lookup_codes(bare[:-2] + "ہ")):
                if len(c) >= 2:
                    add(c[:-1] + "-" + "x", "HAH_PLUS_GI")
        # consonant + یہ
        if len(bare) >= 4 and bare.endswith("یہ") and bare[-3] not in self._VOWEL_LETTERS:
            for c in self._stem_codes(bare[:-2]):
                if c.endswith("-") and len(c) >= 2:
                    add(c[:-1] + "xx", "FINAL_YAH")
        return out

    def _add_rule_readings(self, word: Words) -> None:
        for code, rule in self._rule_readings(word):
            if not any(self._allows(c, code) for c in word.code):
                word.code.append(code)
                word.scansion_generation_steps.append(f"RULE_READING:{rule}:code={code}")

    def _compound_alternatives(self, word: Words, limit: int = 3):
        """
        Readings of a non-dictionary word as two dictionary words joined.

        Only splits where both parts are dictionary words: the first at least
        2 letters, the second at least 3 (دل+فریب, درد+مند, جان+کاہ). Returns
        (code, first, second) tuples, at most `limit`.
        """
        if self.word_lookup is None:
            return []
        stripped = remove_araab(word.word)
        if len(stripped) < 5:
            return []
        out = []
        for i in range(2, len(stripped) - 2):
            a, b = stripped[:i], stripped[i:]
            ca = self._lookup_codes(a)
            if not ca:
                continue
            cb = self._lookup_codes(b)
            if not cb:
                continue
            for x in ca:
                for y in cb:
                    c = x + y
                    if c and c not in [o[0] for o in out]:
                        out.append((c, a, b))
            if len(out) >= limit:
                break
        return out[:limit]

    def _split_compound_word(self, wrd: Words) -> Words:
        """
        Attempt to split a word into compound parts and combine their codes.
        
        This method tries to split a word at various positions and:
        1. Uses find_word() on the first part (database lookup)
        2. Uses assign_code_to_word() on the second part (heuristics)
        3. If both parts are valid, combines codes and muarrab via cartesian product
        
        Args:
            wrd: Words object containing the word to process
            
        Returns:
            Words object with combined codes and muarrab, with modified=True if successful
        """
        if self.word_lookup is None:
            # If word_lookup is unavailable, return original word with modified flag
            wd = Words()
            wd.word = wrd.word
            wd.modified = True
            return wd
        
        wd = Words()
        wd.word = wrd.word
        stripped = remove_araab(wrd.word)
        
        # Iterate through possible split points (1 to length-2)
        # C#: for (int i = 1; i < stripped.Length - 1; i++)
        # This means i goes from 1 to stripped.Length - 2 (inclusive)
        for i in range(1, len(stripped) - 1):
            flag = False
            first = Words()
            # First part: from start to i
            # C#: first.word = stripped.Substring(0, i)
            first.word = stripped[:i]
            # Use find_word() on first part (database lookup)
            first = self.word_lookup.find_word(first)
            
            second = Words()
            # Second part: from i to end
            # C#: second.word = stripped.Substring(i, stripped.Length - i)
            second.word = stripped[i:]
            # Use assign_code_to_word() on second part (heuristics)
            second = self.assign_code_to_word(second)
            
            # Check validity (matching C# logic)
            # C#: if (first.id.Count > 0)
            if len(first.id) > 0:
                # C#: if (second.id.Count == 0)
                if len(second.id) == 0:
                    # C#: if (second.word.Length <= 2)
                    if len(second.word) <= 2:
                        # Use length_two_scan() on second part
                        # C#: second.code.Add(lengthTwoScan(second.word))
                        second.code.append(length_two_scan(second.word))
                        # C#: second.id.Add(-1)
                        second.id.append(-1)
                        flag = True
                else:  # Perfect match - both parts found
                    flag = True
            else:
                # C#: if (second.id.Count > 0)
                if len(second.id) > 0:
                    # C#: if (first.word.Length <= 2)
                    if len(first.word) <= 2:
                        # Use length_two_scan() on first part
                        # C#: first.code.Add(lengthTwoScan(first.word))
                        first.code.append(length_two_scan(first.word))
                        # C#: first.id.Add(-1)
                        first.id.append(-1)
                        flag = True
            
            # If flag is True, combine codes and muarrab via cartesian product
            # C#: if (flag)
            if flag:
                # Combine words (matching C#: first.word += "" + second.word)
                first.word = first.word + second.word
                
                # Cartesian product of codes
                # C#: for (int k = 0; k < first.code.Count; k++)
                #      for (int j = 0; j < second.code.Count; j++)
                #          codes.Add(first.code[k] + second.code[j])
                codes = []
                for k in range(len(first.code)):
                    for j in range(len(second.code)):
                        codes.append(first.code[k] + second.code[j])
                first.code = codes
                
                # Cartesian product of muarrab
                # C#: for (int k = 0; k < first.muarrab.Count; k++)
                #      for (int j = 0; j < second.muarrab.Count; j++)
                #          muarrab.Add(first.muarrab[k] + second.muarrab[j])
                muarrab = []
                for k in range(len(first.muarrab)):
                    for j in range(len(second.muarrab)):
                        muarrab.append(first.muarrab[k] + second.muarrab[j])
                first.muarrab = muarrab
                # Set compound split position
                first.compound_split_position = i
                
                # Append compound split steps (using original word parts before combination)
                first_part = stripped[:i]
                second_part = stripped[i:]
                first.scansion_generation_steps.append(f"COMPOUND_SPLIT_SUCCEEDED:first_part={first_part},second_part={second_part},i={i}")
                first.scansion_generation_steps.append(f"COMBINED_CODES_FROM_SPLIT_PARTS:count={len(codes)}")
                
                # Add trace message for compound word split
                # Each part has its own trace from assign_code_to_word, parent records split decision
                first.scan_trace_steps.append(f"COMPOUND_WORD_SPLIT: split_pos={i}")
                first.scan_trace_steps.append(f"COMPOUND_WORD_PARTS: first={first_part},second={second_part}")
                
                wd = first
                break
        
        # Set modified flag (matching C#: wd.modified = true)
        wd.modified = True
        return wd
