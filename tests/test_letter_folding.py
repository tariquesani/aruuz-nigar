"""Letter forms outside the dictionary's spelling must not miss the lookup."""

import unittest

from aruuz.models import Lines, Words
from aruuz.scansion import Scansion
from aruuz.utils.text import clean_word


def _assigned(text: str) -> Words:
    return Scansion().assign_scansion_to_word(Lines(text).words_list[0])


class TestLetterFolding(unittest.TestCase):
    def test_folded_forms(self):
        for typed, usual in (
            ("برا\u06D3", "برا\u0626\u06D2"),
            ("\u0643تاب", "\u06A9تاب"),
            ("زندگ\u064A", "زندگ\u06CC"),
            ("را\u0647", "را\u06C1"),
            ("قطر\u06C0", "قطر\u06C1\u0654"),
        ):
            with self.subTest(typed=typed):
                self.assertEqual(clean_word(typed), usual)
                found, expected = _assigned(typed), _assigned(usual)
                self.assertTrue(found.db_lookup_successful)
                self.assertTrue(expected.db_lookup_successful)
                self.assertEqual(found.code, expected.code)

    def test_exception_stored_with_the_old_letter_is_still_found(self):
        # The dictionary has only ابتداۓ; before folding it gave exactly this.
        for spelling in ("ابتدا\u06D3", "ابتدا\u0626\u06D2"):
            with self.subTest(spelling=spelling):
                word = _assigned(spelling)
                self.assertTrue(word.db_lookup_successful)
                self.assertEqual(word.code, ["=-=x"])

    def test_other_letters_are_untouched(self):
        for word in ("دوچشمی", "ھم", "آئے", "ئے", "جاؤ", "مرحلہ"):
            self.assertEqual(clean_word(word), word)


if __name__ == "__main__":
    unittest.main()
