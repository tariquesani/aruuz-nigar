"""Unknown words of 6+ letters keep a both-halves dictionary split."""

import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from aruuz.database import word_lookup
from aruuz.database.word_lookup import WordLookup
from aruuz.models import Words
from aruuz.scansion import Scansion
from aruuz.scansion.word_scansion_assigner import WordScansionAssigner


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

    def test_split_lookup_failure_keeps_the_heuristic_codes(self):
        lookup = _FailingSplitLookup()
        word = Words()
        word.word = "دردمند"
        word.taqti = []
        assigned = WordScansionAssigner(lookup).assign_code_to_word(word)
        self.assertFalse(assigned.db_lookup_successful)
        self.assertEqual(assigned.code[0], "===")
        self.assertIn("==-", assigned.code)
        self.assertNotIn("=-=", assigned.code)
        self.assertIsNone(assigned.compound_split_position)


class _FailingSplitLookup:
    """Succeed on the first lookup, then raise on the optional split queries."""

    def __init__(self):
        self._real = WordLookup()
        self.db_path = self._real.db_path
        self.calls = 0

    def find_word(self, word: Words) -> Words:
        self.calls += 1
        if self.calls > 1:
            raise sqlite3.OperationalError("split lookup failed")
        return self._real.find_word(word)


class TestKnownCompoundCustomDictionary(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.path = str(self.root / "dict.db")
        conn = sqlite3.connect(self.path)
        conn.execute(
            "CREATE TABLE exceptions (id INTEGER, Word TEXT, Taqti TEXT, Taqti2 TEXT, Taqti3 TEXT)"
        )
        conn.execute(
            "CREATE TABLE mastertable (ID INTEGER, Word TEXT, Muarrab TEXT, Taqti TEXT, "
            "Language TEXT, isVaried INTEGER, isPlural INTEGER)"
        )
        conn.execute("CREATE TABLE plurals (ID INTEGER, Word TEXT, Muarrab TEXT, Taqti TEXT)")
        conn.execute(
            "CREATE TABLE variations (ID INTEGER, Word TEXT, Muarrab TEXT, Taqti TEXT, Language TEXT)"
        )
        conn.executemany(
            "INSERT INTO exceptions VALUES (?, ?, ?, NULL, NULL)",
            (
                (1, "ززددد", "= ="),
                (2, "ززد", "= ="),
                (3, "ددی", "= ="),
            ),
        )
        conn.commit()
        conn.close()

    def tearDown(self):
        conns = getattr(word_lookup._CachedConnection._local, "conns", {})
        key = word_lookup._db_key(self.path)
        cached = conns.pop(key, None)
        if cached is not None:
            cached.conn.close()
        word_lookup._CachedConnection._shared_cache.pop(key, None)
        shutil.rmtree(self.root)

    def test_stem_check_uses_the_active_dictionary(self):
        word = Words()
        word.word = "ززدددی"
        word.taqti = []
        assigned = WordScansionAssigner(WordLookup(self.path)).assign_code_to_word(word)
        self.assertFalse(assigned.db_lookup_successful)
        self.assertIsNone(assigned.compound_split_position)
        self.assertNotIn("====", assigned.code)


if __name__ == "__main__":
    unittest.main()
