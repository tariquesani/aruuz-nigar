"""Letter forms outside the dictionary's spelling must not miss the lookup."""

import unittest

from aruuz.models import Lines
from aruuz.scansion import Scansion
from aruuz.utils.text import clean_word


def _codes(text: str) -> list:
    word = Lines(text).words_list[0]
    return Scansion().assign_scansion_to_word(word).code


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
                self.assertEqual(_codes(typed), _codes(usual))

    def test_other_letters_are_untouched(self):
        for word in ("دوچشمی", "ھم", "آئے", "ئے", "جاؤ", "مرحلہ"):
            self.assertEqual(clean_word(word), word)


if __name__ == "__main__":
    unittest.main()
