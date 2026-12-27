"""Dictionary lookups, their cache, and unusual database paths."""

import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from aruuz.database import word_lookup
from aruuz.database.word_lookup import WordLookup, is_known_word
from aruuz.models import Words


def _find(lookup: WordLookup, text: str) -> Words:
    word = Words()
    word.word = text
    return lookup.find_word(word)


class TestWordLookup(unittest.TestCase):
    def setUp(self):
        self.lookup = WordLookup()

    def test_each_table_is_searched(self):
        cases = (
            (" جاؤں", "EXCEPTIONS_TABLE"),
            ("دل", "MASTERTABLE"),
            ("آئرستانیوں", "plurals table"),
            ("آئڈیالوجی", "VARIATIONS_TABLE"),
        )
        for text, table in cases:
            with self.subTest(text=text):
                result = _find(self.lookup, text)
                self.assertTrue(result.db_lookup_successful)
                self.assertIn(table, result.scansion_generation_steps[0])
                self.assertTrue(result.code)

    def test_numbered_variants_are_returned_in_order(self):
        result = _find(self.lookup, "آ")
        self.assertEqual(result.id[:3], [1, 2, 3])

    def test_unknown_word_and_wildcards_are_not_found(self):
        for text in ("زززززز", "%", "_"):
            with self.subTest(text=text):
                self.assertFalse(_find(self.lookup, text).db_lookup_successful)

    def test_repeated_lookup_is_served_from_cache(self):
        first = _find(self.lookup, "دل")
        conn = word_lookup._CachedConnection.for_thread(self.lookup.db_path)
        queries = []
        conn.conn.set_trace_callback(queries.append)
        try:
            second = _find(self.lookup, "دل")
        finally:
            conn.conn.set_trace_callback(None)
        self.assertEqual(queries, [])
        self.assertEqual((first.id, first.code), (second.id, second.code))

    def test_is_known_word(self):
        self.assertTrue(is_known_word("دل"))
        self.assertTrue(is_known_word("دِل"))
        self.assertFalse(is_known_word("زززززز"))
        self.assertFalse(is_known_word(""))


class TestDatabasePaths(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.opened = []

    def tearDown(self):
        conns = getattr(word_lookup._CachedConnection._local, "conns", {})
        for path in self.opened:
            conn = conns.pop(path, None)
            if conn is not None:
                conn.conn.close()
            word_lookup._CachedConnection._shared_cache.pop(path, None)
        shutil.rmtree(self.root)

    def _make_db(self, folder: str, text: str) -> str:
        directory = self.root / folder
        directory.mkdir()
        path = str(directory / "dict.db")
        conn = sqlite3.connect(path)
        conn.execute("CREATE TABLE exceptions (id INTEGER, Word TEXT, Taqti TEXT, Taqti2 TEXT, Taqti3 TEXT)")
        conn.execute("INSERT INTO exceptions VALUES (1, ?, '= =', NULL, NULL)", (text,))
        conn.commit()
        conn.close()
        self.opened.append(path)
        return path

    def test_special_characters_in_path(self):
        for folder in ("hash#1", "pct%20x", "with space", "عروض"):
            with self.subTest(folder=folder):
                path = self._make_db(folder, "زززز")
                self.assertEqual(_find(WordLookup(path), "زززز").code, ["=="])
                conn = word_lookup._CachedConnection.for_thread(path)
                with self.assertRaises(sqlite3.OperationalError):
                    conn.conn.execute("CREATE TABLE should_not_exist (a)")
        self.assertEqual([p for p in self.root.iterdir() if p.is_file()], [])

    def test_percent_sequence_opens_the_named_folder(self):
        self._make_db("a b", "دوسرا")
        path = self._make_db("a%20b", "زززز")
        self.assertTrue(_find(WordLookup(path), "زززز").db_lookup_successful)

    def test_is_known_word_with_custom_database(self):
        path = self._make_db("custom", "زززز")
        self.assertTrue(is_known_word("زززز", path))
        self.assertFalse(is_known_word("زززز"))
