"""Unknown words of six letters or more are scanned across the whole word."""

import unittest

from aruuz.models import Words
from aruuz.scansion import Scansion
from aruuz.scansion.syllabifier import syllabify_readings, _drop_nasal_after_long_vowel
from aruuz.utils.araab import remove_araab


def _assigned(text: str) -> Words:
    word = Words()
    word.word = text
    word.taqti = []
    return Scansion().assign_scansion_to_word(word)


def _stripped_len(text: str) -> int:
    return len(remove_araab(text.replace("\u06BE", "").replace("\u06BA", "")))


class TestLongWordSyllabifier(unittest.TestCase):
    def test_six_letter_unknowns_read_the_whole_word(self):
        expected = {
            "رسوائی": "==x",
            "بیتابی": "==x",
            "میخانے": "==x",
            "پریشانی": "-==x",
            "خرابات": "-==-",
            "بیقراری": "=-=x",
        }
        for word, code in expected.items():
            self.assertGreaterEqual(_stripped_len(word), 6, word)
            self.assertEqual(syllabify_readings(word)[0], code, word)
            assigned = _assigned(word)
            self.assertFalse(assigned.db_lookup_successful, word)
            self.assertEqual(assigned.code[0], code, word)
            self.assertEqual(assigned.heuristic_scanner_used, "syllabifier", word)

    def test_old_five_letter_code_stays_available(self):
        word = _assigned("رسوائی")
        self.assertIn("==-", word.code)

    def test_five_letter_unknown_stays_on_the_five_letter_scanner(self):
        word = _assigned("پریوش")
        self.assertEqual(_stripped_len("پریوش"), 5)
        self.assertEqual(word.code, ["-=="])
        self.assertEqual(word.heuristic_scanner_used, "length_five_scan")

    def test_consonant_skeleton_offers_both_cuts(self):
        readings = syllabify_readings("دردمند")
        self.assertEqual(readings[0], "===")
        self.assertIn("=-=-", readings)

    def test_dictionary_word_is_unchanged(self):
        word = _assigned("خوبصورت")
        self.assertTrue(word.db_lookup_successful)
        self.assertEqual(word.code, ["=-=x"])

    def test_marked_dictionary_taqti_keeps_short_syllables(self):
        for text in ("فلکیات", "نمکیات", "عملیات", "متبنیت"):
            with self.subTest(text=text):
                word = _assigned(text)
                self.assertTrue(word.db_lookup_successful, text)
                self.assertEqual(word.code, ["--=-"], text)
                self.assertEqual(word.heuristic_scanner_used, "length_five_scan", text)

    def test_marked_noon_is_not_dropped_as_a_nasal(self):
        self.assertIsNone(_drop_nasal_after_long_vowel("دانِشوروں"))
        self.assertEqual(syllabify_readings("دانِشوروں")[0], "=-=x")
        assigned = _assigned("دانِشوروں")
        self.assertFalse(assigned.db_lookup_successful)
        self.assertEqual(assigned.code[0], "=-=x")
        self.assertNotEqual(assigned.code[0], "==x")


if __name__ == "__main__":
    unittest.main()
