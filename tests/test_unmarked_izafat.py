"""Izafats the text leaves out are supplied only on request, and reported."""

import os
import shutil
import sqlite3
import tempfile
import unittest

from aruuz.database import word_lookup
from aruuz.database.word_lookup import WordLookup
from aruuz.models import Lines
from aruuz.scansion import Scansion
from aruuz.scansion.unmarked_izafat import MAX_IZAFAT, _candidates

GHAZAL = (
    "دل ناداں تجھے ہوا کیا ہے",
    "آخر اس درد کی دوا کیا ہے",
    "ہم ہیں مشتاق اور وہ بیزار",
    "یا الٰہی یہ ماجرا کیا ہے",
)


def _scan(lines, supply: bool, lookup=None) -> dict:
    scanner = Scansion(lookup)
    scanner.supply_izafat = supply
    for line in lines:
        scanner.add_line(Lines(line))
    return scanner.get_scansion()


def _default(line_result: dict) -> dict:
    return next(r for r in line_result["results"] if r["is_default"])


class TestUnmarkedIzafat(unittest.TestCase):
    def test_off_by_default(self):
        self.assertFalse(Scansion().supply_izafat)
        self.assertTrue(all("supplied_izafat" not in r for r in _scan(GHAZAL, False)["line_results"]))

    def test_supplied_and_reported(self):
        result = _scan(GHAZAL, True)
        first = result["line_results"][0]
        self.assertEqual(first["supplied_izafat"], [0])  # دلِ ناداں
        self.assertIn("خفیف", _default(first)["meter_name"])
        self.assertEqual(first["original_line"], GHAZAL[0])
        self.assertNotIn("supplied_izafat", result["line_results"][1])

    def test_poem_bahr_does_not_change(self):
        self.assertEqual(
            _scan(GHAZAL, True)["poem_dominant_bahrs"], _scan(GHAZAL, False)["poem_dominant_bahrs"]
        )

    def test_not_after_an_urdu_word(self):
        # the izafat is dropped from the line only where both words are borrowed
        lines = GHAZAL[1:] + ("گھر ناداں تجھے ہوا کیا ہے",)
        self.assertNotIn("supplied_izafat", _scan(lines, True)["line_results"][-1])

    def test_a_single_line_settles_no_bahr(self):
        self.assertNotIn("supplied_izafat", _scan(GHAZAL[:1], True)["line_results"][0])

    def test_limit(self):
        steps = [[("=", False), ("-", True)]] * (MAX_IZAFAT + 1)
        self.assertEqual(_candidates(steps, "-" * (MAX_IZAFAT + 1)), set())
        self.assertEqual(_candidates(steps, "-" * MAX_IZAFAT + "="), {tuple(range(MAX_IZAFAT))})


class TestFreshScan(unittest.TestCase):
    """With a dictionary of fixed codes, so that its weights do not matter here."""

    CODES = {"دل": "=", "سخن": "-=", "درد": "=-", "الفت": "xx", "صحبت": "xx", "فراق": "-=-"}

    def setUp(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        path = os.path.join(folder, "dict.db")
        conn = sqlite3.connect(path)
        conn.execute("CREATE TABLE exceptions (id INTEGER, Word TEXT, Taqti TEXT, Taqti2 TEXT, Taqti3 TEXT)")
        for table in ("mastertable", "plurals", "variations"):
            conn.execute(f"CREATE TABLE {table} (ID INTEGER, Word TEXT, Muarrab TEXT, Taqti TEXT, "
                         "Language TEXT, isVaried INTEGER, isPlural INTEGER)")
        conn.executemany("INSERT INTO exceptions VALUES (1, ?, ?, NULL, NULL)", self.CODES.items())
        conn.commit()
        conn.close()
        self.lookup = WordLookup(path)
        self.addCleanup(self._close, path)

    @staticmethod
    def _close(path):
        key = word_lookup._db_key(path)
        conn = word_lookup._CachedConnection._local.conns.pop(key, None)
        if conn is not None:
            conn.conn.close()
        word_lookup._CachedConnection._shared_cache.pop(key, None)

    def _last(self, lines, supply: bool) -> dict:
        return _scan(lines, supply, self.lookup)["line_results"][-1]

    def test_reading_the_matcher_rejects_does_not_hide_a_valid_one(self):
        # Without an izafat the syllables fill a form of the meter, but the
        # matcher does not let it end in xx.
        settled = ("دل سخن دل دل سخن",) * 2
        line = self._last(settled + ("درد الفت درد صحبت",), True)
        self.assertEqual(line["supplied_izafat"], [2])
        self.assertEqual(_default(line)["meter_name"], "مدید مربع سالم")

    def test_codes_are_those_of_a_fresh_scan(self):
        settled = ("دل سخن دل دل سخن",) * 2
        supplied = self._last(settled + ("درد الفت درد صحبت",), True)
        written = self._last(settled + ("درد الفت دردِ صحبت",), False)
        codes = [[w["code"] for w in _default(r)["word_codes"]] for r in (supplied, written)]
        self.assertEqual(codes, [["=", "xx", "=x", "xx"]] * 2)

        # The line fits only with codes الفت does not have here, or with an
        # izafat on دلَ, whose written zabar rules one out.
        settled = ("دل سخن فراق دل",) * 2
        line = self._last(settled + ("دلَ الفت فراق",), True)
        self.assertNotIn("supplied_izafat", line)


if __name__ == "__main__":
    unittest.main()
