"""Unknown words of 6+ letters keep a both-halves dictionary split."""

import unittest

from aruuz.models import Words
from aruuz.scansion import Scansion


def _assigned(text: str) -> Words:
    word = Words()
    word.word = text
    word.taqti = []
    return Scansion().assign_scansion_to_word(word)


class TestKnownCompoundSplit(unittest.TestCase):
    def test_dardmand_keeps_heuristic_and_adds_split(self):
        word = _assigned("دردمند")
        self.assertFalse(word.db_lookup_successful)
        self.assertEqual(word.code[0], "===")
        self.assertIn("==-", word.code)
        self.assertIn("=-=", word.code)
        self.assertEqual(word.compound_split_position, 3)

    def test_na_aashna_keeps_heuristic_and_adds_split(self):
        word = _assigned("ناآشنا")
        self.assertFalse(word.db_lookup_successful)
        self.assertEqual(word.code[0], "==-x")
        self.assertIn("==-", word.code)
        self.assertIn("x=-=", word.code)
        self.assertEqual(word.compound_split_position, 2)

    def test_maykhaane_spelling_splits_on_known_halves(self):
        word = _assigned("مےخانے")
        self.assertFalse(word.db_lookup_successful)
        self.assertEqual(word.code[0], "==x")
        self.assertIn("==-", word.code)
        self.assertIn("xxx", word.code)
        self.assertEqual(word.compound_split_position, 2)

    def test_betaabi_spelling_splits_on_known_halves(self):
        word = _assigned("بےتابی")
        self.assertFalse(word.db_lookup_successful)
        self.assertEqual(word.code[0], "==x")
        self.assertIn("==-", word.code)
        self.assertIn("=x=", word.code)
        self.assertEqual(word.compound_split_position, 2)

    def test_five_letter_unknown_does_not_take_known_split(self):
        word = _assigned("دلربا")
        # دلربا is in the dictionary; use a five-letter unknown instead.
        word = _assigned("پریوش")
        self.assertFalse(word.db_lookup_successful)
        self.assertEqual(word.code, ["-=="])
        self.assertIsNone(word.compound_split_position)

    def test_dictionary_word_is_unchanged(self):
        word = _assigned("خوبصورت")
        self.assertTrue(word.db_lookup_successful)
        self.assertEqual(word.assignment_method, "database")
        self.assertEqual(word.code, ["=-=x"])

    def test_unknown_without_known_halves_stays_heuristic(self):
        word = _assigned("رسوائی")
        self.assertFalse(word.db_lookup_successful)
        self.assertEqual(word.code[0], "==x")
        self.assertIn("==-", word.code)
        self.assertIsNone(word.compound_split_position)

    def test_derived_yi_form_does_not_take_a_false_split(self):
        word = _assigned("بیتابی")
        self.assertFalse(word.db_lookup_successful)
        self.assertEqual(word.code[0], "==x")
        self.assertIn("==-", word.code)
        self.assertIsNone(word.compound_split_position)

    def test_plural_aat_is_not_split_as_a_compound(self):
        word = _assigned("خرابات")
        self.assertFalse(word.db_lookup_successful)
        self.assertEqual(word.code[0], "-==-")
        self.assertIn("-==", word.code)
        self.assertNotIn("-=-=", word.code)
        self.assertIsNone(word.compound_split_position)


if __name__ == "__main__":
    unittest.main()
