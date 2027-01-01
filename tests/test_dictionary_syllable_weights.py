"""Two-letter taqti segments: a closed syllable is long, a flexible one stays flexible."""

import unittest

from aruuz.models import Words
from aruuz.scansion import Scansion


def _code(text: str) -> str:
    word = Words()
    word.word = text
    return Scansion().assign_scansion_to_word(word).code[0]


class TestDictionarySyllableWeights(unittest.TestCase):
    def _check(self, expected: dict) -> None:
        for word, code in expected.items():
            with self.subTest(word=word):
                self.assertEqual(_code(word), code)

    def test_closed_and_long_vowel_syllables_are_long(self):
        self._check({"غالب": "==", "چشمہ": "=x", "وحشی": "==", "خوبصورت": "=-=="})

    def test_glide_that_opens_a_syllable_is_a_consonant(self):
        self._check({"جلوہ": "=x", "سایہ": "=x"})

    def test_nasal_is_a_full_consonant_in_a_persian_word(self):
        self._check({"زندگی": "=-x"})

    def test_each_entry_uses_its_own_language(self):
        word = Words()
        word.word = "گندا"
        word = Scansion().assign_scansion_to_word(word)
        self.assertEqual(word.language, ["فارسی", "مقامی", "فارسی"])
        self.assertEqual(word.code, ["==", "x=", "=="])

    def test_syllables_verse_also_uses_open_stay_flexible(self):
        self._check({"انہوں": "xx", "سنور": "x="})


if __name__ == "__main__":
    unittest.main()
