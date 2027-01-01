"""Dictionary lookups, their cache, and unusual database paths."""

import os
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from aruuz.database import config, word_lookup
from aruuz.database.config import get_db_path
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
        # These tests change a dictionary and look again at once.
        recheck = mock.patch.object(word_lookup, "_RECHECK_SECONDS", 0)
        recheck.start()
        self.addCleanup(recheck.stop)
        self.root = Path(tempfile.mkdtemp())
        self.opened = []

    def tearDown(self):
        conns = getattr(word_lookup._CachedConnection._local, "conns", {})
        for path in self.opened:
            key = word_lookup._db_key(path)
            conn = conns.pop(key, None)
            if conn is not None:
                conn.conn.close()
            word_lookup._CachedConnection._shared_cache.pop(key, None)
        shutil.rmtree(self.root)

    def _make_db(self, folder: str, text: str, code: str = "= =") -> str:
        directory = self.root / folder
        directory.mkdir()
        path = str(directory / "dict.db")
        conn = sqlite3.connect(path)
        conn.execute("CREATE TABLE exceptions (id INTEGER, Word TEXT, Taqti TEXT, Taqti2 TEXT, Taqti3 TEXT)")
        conn.execute("CREATE TABLE mastertable (ID INTEGER, Word TEXT, Muarrab TEXT, Taqti TEXT, "
                     "Language TEXT, isVaried INTEGER, isPlural INTEGER)")
        conn.execute("CREATE TABLE plurals (ID INTEGER, Word TEXT, Muarrab TEXT, Taqti TEXT)")
        conn.execute("CREATE TABLE variations (ID INTEGER, Word TEXT, Muarrab TEXT, Taqti TEXT, Language TEXT)")
        conn.execute("INSERT INTO exceptions VALUES (1, ?, ?, NULL, NULL)", (text, code))
        conn.commit()
        conn.close()
        self.opened.append(path)
        return path

    def _insert(self, path: str, sql: str, params: tuple) -> None:
        conn = sqlite3.connect(path)
        conn.execute(sql, params)
        conn.commit()
        conn.close()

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

    def test_missing_database_is_not_created(self):
        path = str(self.root / "missing.db")
        with self.assertRaises(sqlite3.OperationalError):
            is_known_word("دل", path)
        with self.assertRaises(sqlite3.OperationalError):
            _find(WordLookup(path), "دل")
        self.assertFalse(os.path.exists(path))

    def test_relative_paths_follow_the_working_directory(self):
        first = self._make_db("first", "زززز", "= =")
        second = self._make_db("second", "زززز", "- =")
        cwd = os.getcwd()
        try:
            os.chdir(os.path.dirname(first))
            self.assertEqual(_find(WordLookup("dict.db"), "زززز").code, ["=="])
            os.chdir(os.path.dirname(second))
            self.assertEqual(_find(WordLookup("dict.db"), "زززز").code, ["-="])
        finally:
            os.chdir(cwd)

    def test_modified_dictionary_is_read_again(self):
        path = self._make_db("edited", "زززز", "= =")
        lookup = WordLookup(path)
        self.assertEqual(_find(lookup, "زززز").code, ["=="])
        before = os.stat(path)
        self._insert(path, "UPDATE exceptions SET Taqti = ?", ("- =",))
        os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns + 2_000_000_000))
        self.assertEqual(_find(lookup, "زززز").code, ["-="])

    def test_file_is_checked_once_per_interval(self):
        path = self._make_db("interval", "زززز", "= =")
        lookup = WordLookup(path)
        with mock.patch.object(word_lookup, "_RECHECK_SECONDS", 1.0), \
                mock.patch.object(word_lookup.time, "monotonic") as clock, \
                mock.patch.object(word_lookup, "_file_version", wraps=word_lookup._file_version) as check:
            clock.return_value = 100.0
            self.assertEqual(_find(lookup, "زززز").code, ["=="])
            before = os.stat(path)
            self._insert(path, "UPDATE exceptions SET Taqti = ?", ("- =",))
            os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns + 2_000_000_000))
            clock.return_value = 100.9
            self.assertEqual(_find(lookup, "زززز").code, ["=="])
            self.assertEqual(check.call_count, 1)
            clock.return_value = 101.0
            self.assertEqual(_find(lookup, "زززز").code, ["-="])
            self.assertEqual(check.call_count, 2)

    def test_deleted_default_dictionary_is_reported(self):
        path = self._make_db("package", "زززز")
        self.addCleanup(config._default_db_path.cache_clear)
        config._default_db_path.cache_clear()
        with mock.patch.dict(os.environ), \
                mock.patch.object(config, "__file__", str(Path(path).parent / "config.py")), \
                mock.patch.object(config, "DB_FILENAME", "dict.db"):
            os.environ.pop("ARUUZ_DB_PATH", None)
            self.assertTrue(os.path.samefile(get_db_path(), path))
            os.remove(path)
            with self.assertRaises(FileNotFoundError):
                get_db_path()

    def test_environment_path_is_followed_after_the_default_was_used(self):
        default = get_db_path()
        path = self._make_db("env", "زززز")
        with mock.patch.dict(os.environ, {"ARUUZ_DB_PATH": path}):
            self.assertEqual(get_db_path(), os.path.abspath(path))
            self.assertTrue(is_known_word("زززز"))
        self.assertEqual(get_db_path(), default)

    @unittest.skipIf(os.name == "nt", "Windows cannot replace an open database file")
    def test_replaced_dictionary_is_read_again(self):
        path = self._make_db("live", "زززز", "= =")
        replacement = self._make_db("next", "زززز", "- =")
        lookup = WordLookup(path)
        self.assertEqual(_find(lookup, "زززز").code, ["=="])
        os.replace(replacement, path)
        self.assertEqual(_find(lookup, "زززز").code, ["-="])

    def test_wal_mode_update_is_read_again(self):
        path = self._make_db("wal", "زززز", "= =")
        writer = sqlite3.connect(path)
        try:
            writer.execute("PRAGMA journal_mode=WAL")
            writer.execute("PRAGMA wal_autocheckpoint=0")
            writer.execute("UPDATE exceptions SET Taqti = '= -'")
            writer.commit()
            lookup = WordLookup(path)
            self.assertEqual(_find(lookup, "زززز").code, ["=-"])
            before = os.stat(path)
            writer.execute("UPDATE exceptions SET Taqti = '- ='")
            writer.commit()
            after = os.stat(path)
            self.assertEqual((before.st_size, before.st_mtime_ns), (after.st_size, after.st_mtime_ns))
            self.assertEqual(_find(lookup, "زززز").code, ["-="])
        finally:
            writer.close()

    @unittest.skipIf(os.name == "nt", "Windows collapses '..' before following links")
    def test_parent_segment_after_symlink(self):
        self._make_db("a", "زززز", "= =")
        target = self._make_db("b", "زززز", "- =")
        (self.root / "b" / "child").mkdir()
        os.symlink(self.root / "b" / "child", self.root / "a" / "link")
        path = os.path.join(str(self.root), "a", "link", "..", "dict.db")
        self.opened.append(path)
        self.assertEqual(word_lookup._db_key(path), os.path.realpath(target))
        self.assertEqual(_find(WordLookup(path), "زززز").code, ["-="])

    def test_ascii_words_match_case_insensitively(self):
        path = self._make_db("ascii", "Alpha")
        self._insert(path, "INSERT INTO mastertable VALUES (2, ?, '', 'دل', '', 0, 0)", ("Beta 1",))
        self._insert(path, "INSERT INTO plurals VALUES (3, ?, '', 'دل')", ("Gamma",))
        self._insert(path, "INSERT INTO variations VALUES (4, ?, '', 'دل', '')", ("Delta",))
        lookup = WordLookup(path)
        for text, expected in (("ALPHA", -1), ("beta", 2), ("gAMMA", 3), ("DELTA", 4)):
            with self.subTest(text=text):
                self.assertEqual(_find(lookup, text).id, [expected])
        self.assertTrue(is_known_word("delta", path))
        self.assertFalse(_find(lookup, "Al%").db_lookup_successful)
