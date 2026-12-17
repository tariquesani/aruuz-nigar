"""Bahr atlas (circles, zihaf derivations, graph) and the JSON endpoints behind the studio UI."""
import logging
import unittest

from aruuz import prosody_atlas as A
from aruuz.meter_families import bahr_family, sibling_names, taskeen_forms


class MeterFamilies(unittest.TestCase):
    def test_taskeen_forms(self):
        self.assertIn("==", taskeen_forms("--="))          # فَعِلن -> فعْلن
        self.assertIn("-===", taskeen_forms("-=--="))      # مفاعلَتن -> مفاعیلن (عصب)
        self.assertNotIn("=", taskeen_forms("-="))

    def test_known_siblings(self):
        self.assertIn("خفیف مسدس مخبون محذوف مقطوع", sibling_names("خفیف مسدس مخبون محذوف"))
        self.assertIn("مجتث مثمن مخبون محذوف مسکن", sibling_names("مجتث مثمن مخبون محذوف"))

    def test_bahr_family(self):
        self.assertEqual(bahr_family("رمل مثمن سالم مخبون محذوف"), ("رمل", "مثمن"))
        self.assertEqual(bahr_family("بحرِ ہندی/ متقارب مثمن مضاعف")[0], "ہندی")


class Circles(unittest.TestCase):
    def test_classical_rotations(self):
        found = {(c["name"], r["bahr"]) for c in A.circles() for r in c["rotations"] if r["bahr"]}
        for pair in [("مجتلبہ", "ہزج"), ("مجتلبہ", "رجز"), ("مجتلبہ", "رمل"),
                     ("متفقہ", "متقارب"), ("متفقہ", "متدارک"),
                     ("مؤتلفہ", "وافر"), ("مؤتلفہ", "کامل"),
                     ("مختلفہ", "طویل"), ("مختلفہ", "مدید"), ("مختلفہ", "بسیط"),
                     ("مشتبہ", "سریع"), ("مشتبہ", "منسرح"), ("مشتبہ", "خفیف"),
                     ("مشتبہ", "مضارع"), ("مشتبہ", "مقتضب"), ("مشتبہ", "مجتث")]:
            self.assertIn(pair, found)

    def test_rotation_feet(self):
        ring = next(c for c in A.circles() if c["name"] == "مجتلبہ")
        feet = {r["bahr"]: r["feet"][0]["code"] for r in ring["rotations"]}
        self.assertEqual(feet, {"ہزج": "-===", "رجز": "==-=", "رمل": "=-=="})


class FootUnits(unittest.TestCase):
    def test_classical_splits(self):
        cases = {
            "=-==": ["=", "-=", "="],        # فاعلاتن: فا + علا + تن
            "=-=": ["=", "-="],              # فاعلن
            "==-=": ["=", "=", "-="],        # مستفعلن
            "-===": ["-=", "=", "="],        # مفاعیلن
            "--=-=": ["--", "=", "-="],      # متفاعلن: مُتَ + فا + علن
            "-=--=": ["-=", "--", "="],      # مفاعلَتن: مفا + عَلَ + تن
            "--=": ["-", "-="],              # فَعِلن: فَ + عِلن
            "--==": ["-", "-=", "="],        # فَعِلاتن
            "=--=": ["=", "-", "-="],        # مفتعلن
            "===-": ["=", "=", "=-"],        # مفعولاتُ ends in a split peg
        }
        for code, want in cases.items():
            self.assertEqual([u["code"] for u in A.foot_units(code)], want, code)

    def test_mudari_middle_foot_is_split_peg(self):
        ring = next(c for c in A.circles() if c["name"] == "مشتبہ")
        mudari = next(r for r in ring["rotations"] if r["bahr"] == "مضارع")
        self.assertIn("فاع لاتن", [f["name"] for f in mudari["feet"]])


class Catalog(unittest.TestCase):
    def test_every_regular_foot_has_a_derivation(self):
        missing = [(m["name"], d["foot"]) for m in A.atlas()["meters"]
                   for d in m["derivation"] if d["zihaf"] is None]
        self.assertEqual(missing, [])

    def test_no_duplicate_meter_rows(self):
        regular = [(m["pattern"], m["name"]) for m in A.catalog() if m["kind"] == "regular"]
        self.assertEqual(len(regular), len(set(regular)))

    def test_each_ghalib_ghazal_counted_once(self):
        # several patterns share a name; a ghazal must still land on one entry
        from aruuz import ghalib
        numbers = [n for m in A.catalog() for n in m["ghalib"]]
        self.assertEqual(len(numbers), len(set(numbers)))
        self.assertEqual(len(numbers), len(ghalib.index()["ghazals"]))
        self.assertEqual(sum(f["ghalib_ghazals"] for f in A.families()), len(numbers))

    def test_ramal_rename(self):
        names = {m["pattern"]: [] for m in A.catalog()}
        for m in A.catalog():
            names[m["pattern"]].append(m["name"])
        self.assertIn("رمل مربع محذوف", names["=-==/=-="])
        self.assertNotIn("ہزج مربع محذوف", names["=-==/=-="])

    def test_zihaf_edges_are_inside_a_bahr(self):
        # تسکین edges may cross bahrs (وافر -> ہزج by عصب); zihaf edges may not
        g = A.graph()
        by_id = {n["id"]: n for n in g["nodes"]}
        for e in g["edges"]:
            if e["kind"] == "zihaf":
                self.assertEqual(by_id[e["source"]]["bahr"], by_id[e["target"]]["bahr"])


class Endpoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logging.disable(logging.CRITICAL)
        from app import app
        cls.client = app.test_client()

    @classmethod
    def tearDownClass(cls):
        logging.disable(logging.NOTSET)

    def test_atlas(self):
        r = self.client.get("/api/atlas")
        self.assertEqual(r.status_code, 200)
        self.assertGreater(len(r.get_json()["meters"]), 140)

    def test_ghalib_index(self):
        j = self.client.get("/api/ghalib/index").get_json()
        self.assertGreaterEqual(j["totals"]["ghazals"], 270)

    def test_ghalib_ghazal(self):
        self.assertEqual(self.client.get("/api/ghalib/ghazal?n=193").status_code, 200)
        self.assertEqual(self.client.get("/api/ghalib/ghazal?n=103").status_code, 404)
        self.assertEqual(self.client.get("/api/ghalib/ghazal?n=x").status_code, 400)

    def test_taqti_refuses_overlong_line(self):
        line = "ہزاروں خواہشیں ایسی کہ ہر خواہش پہ دم نکلے"
        r = self.client.post("/api/taqti", json={"text": " ".join([line] * 6)})
        self.assertEqual(r.status_code, 400)

    def test_taqti_blame(self):
        text = "ہزاروں خواہشیں ایسی کہ ہر خواہش پہ دم نکلے\nہزاروں خواہشیں ایسی کہ ہر آسمان پہ دم نکلے"
        j = self.client.post("/api/taqti", json={"text": text}).get_json()
        self.assertEqual(j["lines"][0]["fit"], "exact")
        blame = j["lines"][1].get("blame")
        self.assertIsNotNone(blame)
        self.assertEqual([s["word"] for s in blame["suspects"]], ["آسمان"])


if __name__ == "__main__":
    unittest.main()
