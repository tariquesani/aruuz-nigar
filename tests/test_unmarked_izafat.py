"""Izafats the text leaves out are supplied only on request, and reported."""

import unittest

from aruuz.models import Lines
from aruuz.scansion import Scansion
from aruuz.scansion.unmarked_izafat import MAX_IZAFAT, _fewest_izafats

GHAZAL = (
    "دل ناداں تجھے ہوا کیا ہے",
    "آخر اس درد کی دوا کیا ہے",
    "ہم ہیں مشتاق اور وہ بیزار",
    "یا الٰہی یہ ماجرا کیا ہے",
)


def _scan(lines, supply: bool) -> dict:
    scanner = Scansion()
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

    def test_limit_and_economy(self):
        steps = [[("=", False), ("-", True)]] * (MAX_IZAFAT + 1)
        self.assertIsNone(_fewest_izafats(steps, "-" * (MAX_IZAFAT + 1)))
        self.assertEqual(
            _fewest_izafats([[("=", True), ("=", False)], [("x", False)]], "=="),
            [("=", False), ("x", False)],
        )


if __name__ == "__main__":
    unittest.main()
