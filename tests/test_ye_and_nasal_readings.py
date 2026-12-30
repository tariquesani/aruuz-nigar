"""Final یے and a nasal after a long vowel add a second unknown-word reading."""

import os
import unittest

from aruuz.models import Lines, Words
from aruuz.scansion import Scansion
from aruuz.scansion.length_scanners import length_five_scan
from aruuz.scansion.prosodic_rules import ProsodicRules
from aruuz.scansion.syllabifier import _drop_nasal_after_long_vowel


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

    def test_marked_noon_stays_in_the_five_letter_helper(self):
        self.assertIsNone(_drop_nasal_after_long_vowel("دانِشوروں"))
        self.assertEqual(_drop_nasal_after_long_vowel("دانشوروں"), "داشوروں")

    def test_missing_dictionary_does_not_block_line_construction(self):
        previous = os.environ.get("ARUUZ_DB_PATH")
        os.environ["ARUUZ_DB_PATH"] = os.path.join(
            os.path.dirname(__file__), "missing-aruuz.db"
        )
        try:
            line = Lines("دل جھانکتے")
            self.assertEqual(
                [part.word for part in line.words_list],
                ["دل", "جھانک", "تے"],
            )
        finally:
            if previous is None:
                os.environ.pop("ARUUZ_DB_PATH", None)
            else:
                os.environ["ARUUZ_DB_PATH"] = previous


if __name__ == "__main__":
    unittest.main()
