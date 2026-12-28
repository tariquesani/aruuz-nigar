"""Word-final haa-e-mukhtafi stays flexible; a pronounced final he stays long."""

import unittest

from aruuz.models import Words
from aruuz.scansion import Scansion


def _assigned(text: str) -> Words:
    word = Words()
    word.word = text
    return Scansion().assign_scansion_to_word(word)


class TestFlexibleFinalHaaMukhtafi(unittest.TestCase):
    def test_arabic_dictionary_silent_he_is_flexible(self):
        self.assertEqual(_assigned("دفینہ").code[0], "-=x")
        self.assertEqual(_assigned("کعبہ").code[0], "xx")
        self.assertEqual(_assigned("جلوہ").code[0], "xx")
        self.assertEqual(_assigned("فاطمہ").code[0], "x-x")

    def test_persian_dictionary_silent_he_stays_flexible(self):
        self.assertEqual(_assigned("نالہ").code[0], "xx")
        self.assertEqual(_assigned("پردہ").code[0], "xx")

    def test_pronounced_final_he_stays_long(self):
        self.assertEqual(_assigned("توجہ").code[0], "-==")
        self.assertEqual(_assigned("مشابہ").code[0], "-==")

    def test_unknown_silent_he_is_flexible(self):
        word = _assigned("کشودہ")
        self.assertFalse(word.db_lookup_successful)
        self.assertEqual(word.code[0], "-=x")

    def test_silent_he_keeps_the_long_reading(self):
        # x is flexible: the syllable may still scan long or short.
        self.assertTrue(_assigned("دفینہ").code[0].endswith("x"))
        self.assertTrue(_assigned("کشودہ").code[0].endswith("x"))
