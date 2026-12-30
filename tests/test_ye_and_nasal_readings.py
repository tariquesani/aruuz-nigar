"""Final یے and a nasal after a long vowel add a second unknown-word reading."""

import unittest

from aruuz.models import Lines, Words
from aruuz.scansion import Scansion
from aruuz.scansion.length_scanners import length_five_scan
from aruuz.scansion.prosodic_rules import ProsodicRules


def _assigned(text: str) -> Words:
    word = Words()
    word.word = text
    word.taqti = []
    return Scansion().assign_scansion_to_word(word)


class TestYeAndNasalReadings(unittest.TestCase):
    def test_khenche_adds_uncounted_nasal_reading(self):
        alternates = []
        code = length_five_scan("کھینچے", alternates=alternates)
        self.assertEqual(code, "-==")
        self.assertIn("=-=", alternates)
        self.assertIn("=x", alternates)

        word = _assigned("کھینچے")
        self.assertEqual(word.code[0], "-==")
        self.assertIn("=x", word.code)

    def test_kyunkar_stays_whole_and_keeps_dictionary_code(self):
        self.assertEqual(
            [part.word for part in Lines("کیونکر").words_list],
            ["کیونکر"],
        )
        word = _assigned("کیونکر")
        self.assertTrue(word.db_lookup_successful)
        self.assertEqual(word.code, ["=="])

    def test_kyunke_spelling_stays_whole(self):
        self.assertEqual(
            [part.word for part in Lines("کیونکے").words_list],
            ["کیونکے"],
        )
        word = _assigned("کیونکے")
        self.assertFalse(word.db_lookup_successful)
        self.assertEqual(word.code[0], "-=x")

    def test_unknown_nasal_verb_still_splits(self):
        self.assertEqual(
            ProsodicRules.preprocess_nasal_coda(["جھانکتے"]),
            ["جھانک", "تے"],
        )


if __name__ == "__main__":
    unittest.main()
