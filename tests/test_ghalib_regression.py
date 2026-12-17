"""
Regression set from Ghalib's divan (aruuz/data/ghalib/divan.json).

Each ghazal below has a bahr that is settled in the prosody literature. The
test checks that the whole ghazal resolves to that bahr (or a تسکینِ اوسط
variant of it, which classical prosody treats as the same bahr) and that
most of its lines fit. A drop here means an engine change made real poetry
scan worse.

Full-divan numbers are produced by scripts/precompute_ghalib.py --stats
(88.1% of 3,174 lines fit their ghazal's bahr as of this test's writing).
"""
import json
import logging
import unittest
from pathlib import Path

from aruuz.meter_families import sibling_names
from aruuz.utils.taqti_view import build_poem_view
from aruuz.utils.meter_blame import blame_line

DIVAN = Path(__file__).resolve().parent.parent / "aruuz" / "data" / "ghalib" / "divan.json"

# ghazal number -> bahr (matla for reference)
KNOWN_BAHRS = {
    1: "رمل مثمن محذوف",                     # نقش فریادی ہے کس کی شوخیِ تحریر کا
    19: "رمل مثمن مخبون محذوف مقطوع",         # بسکہ دشوار ہے ہر کام کا آساں ہونا
    22: "رمل مثمن مشکول",                      # یہ نہ تھی ہماری قسمت کہ وصالِ یار ہوتا
    34: "ہزج مثمن سالم",                       # نہ تھا کچھ تو خدا تھا
    37: "رمل مسدس مخبون محذوف مسکن",           # پھر مجھے دیدۂ تر یاد آیا
    74: "مضارع مثمن اخرب مکفوف محذوف",         # گھر جب بنا لیا ترے در پر کہے بغیر
    95: "رمل مثمن مخبون محذوف مقطوع",          # آہ کو چاہیے اک عمر اثر ہونے تک
    134: "رجز مثمن مطوی مخبون",                # دل ہی تو ہے نہ سنگ و خشت
    154: "رمل مثمن محذوف",                     # رہیے اب ایسی جگہ چل کر
    179: "رمل مسدس مخبون محذوف",               # عشق مجھ کو نہیں وحشت ہی سہی
    191: "رمل مسدس محذوف",                     # کوئی دن گر زندگانی اور ہے
    193: "خفیف مسدس مخبون محذوف مقطوع",        # دلِ ناداں تجھے ہوا کیا ہے
    210: "مجتث مثمن مخبون محذوف مسکن",         # ہر ایک بات پہ کہتے ہو تم
    239: "ہزج مثمن اخرب مکفوف محذوف",          # بازیچۂ اطفال ہے دنیا مرے آگے
    246: "خفیف مسدس مخبون محذوف مقطوع",        # ابنِ مریم ہوا کرے کوئی
    250: "ہزج مثمن سالم",                      # ہزاروں خواہشیں ایسی
    264: "مضارع مثمن اخرب مکفوف محذوف",        # مدت ہوئی ہے یار کو مہماں کیے ہوئے
}

# Share of lines (over the ghazals above) that must fit their bahr.
MIN_FIT = 0.88


class GhalibRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logging.disable(logging.CRITICAL)
        divan = json.loads(DIVAN.read_text(encoding="utf-8"))
        cls.ghazals = {g["number"]: g for g in divan["ghazals"]}
        cls.views = {}
        for number in KNOWN_BAHRS:
            g = cls.ghazals[number]
            lines = [m for sher in g["shers"] for m in sher]
            cls.views[number] = build_poem_view(lines)

    @classmethod
    def tearDownClass(cls):
        logging.disable(logging.NOTSET)

    def test_dataset_shape(self):
        self.assertGreaterEqual(len(self.ghazals), 270)
        for g in self.ghazals.values():
            for sher in g["shers"]:
                self.assertEqual(len(sher), 2)
                self.assertTrue(all(m.strip() for m in sher))

    def test_known_bahrs(self):
        for number, bahr in KNOWN_BAHRS.items():
            with self.subTest(ghazal=number):
                dom = self.views[number]["dominant"]
                self.assertIsNotNone(dom, f"ghazal {number}: no bahr")
                allowed = {bahr} | set(sibling_names(bahr))
                self.assertIn(dom["meter_name"], allowed, f"ghazal {number}")

    def test_fit_rate(self):
        fit = total = 0
        for view in self.views.values():
            for line in view["lines"]:
                total += 1
                fit += bool(line["fits_dominant"])
        self.assertGreaterEqual(fit / total, MIN_FIT, f"{fit}/{total} lines fit")

    def test_dil_e_nadan_scans(self):
        # Before the ہائے مختفی / letter-folding fixes this line had no meter.
        view = self.views[193]
        self.assertTrue(view["lines"][0]["scanned"])
        self.assertTrue(view["lines"][0]["fits_dominant"])


class MeterBlame(unittest.TestCase):
    def test_fitting_line(self):
        r = blame_line("ہزاروں خواہشیں ایسی کہ ہر خواہش پہ دم نکلے", "ہزج مثمن سالم")
        self.assertTrue(r["fits"])

    def test_points_at_the_broken_word(self):
        # آسمان (=-=-) where the meter has room for == (خواہش)
        r = blame_line("ہزاروں خواہشیں ایسی کہ ہر آسمان پہ دم نکلے", "ہزج مثمن سالم")
        self.assertFalse(r["fits"])
        self.assertEqual([s["word"] for s in r["suspects"]], ["آسمان"])
        self.assertEqual(r["suspects"][0]["needed"], "==")


if __name__ == "__main__":
    unittest.main()
