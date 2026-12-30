"""Dominant-bahr selection counts misras and groups accepted variants."""

import unittest

from aruuz.models import LineScansionResult, Lines
from aruuz.scansion import Scansion
from aruuz.meters import METER_NAMES
from aruuz.scansion.scoring import METER_PREFERENCE, MeterResolver, bahr_group_key


def _match(meter_name: str, line_index: int, feet: str = "") -> LineScansionResult:
    result = LineScansionResult()
    result.meter_name = meter_name
    result.line_index = line_index
    result.original_line = f"line {line_index}"
    result.feet = feet
    return result


class TestDominantBahrSelection(unittest.TestCase):
    def test_counts_distinct_misras_rather_than_scan_paths(self):
        results = [
            _match("بحرِ ہندی/ متقارب مسدس محذوف", 0),
            _match("بحرِ ہندی/ متقارب مسدس محذوف", 0),
            _match("بحرِ ہندی/ متقارب مسدس محذوف", 0),
            _match("بحرِ ہندی/ متقارب مسدس محذوف", 1),
            _match("رمل مثمن مخبون محذوف مقطوع", 0),
            _match("رمل مثمن مخبون محذوف مقطوع", 1),
            _match("رمل مثمن مخبون محذوف مقطوع", 2),
        ]
        chosen = MeterResolver.resolve_dominant_meter(results)
        names = {item.meter_name for item in chosen}
        self.assertIn("رمل مثمن مخبون محذوف مقطوع", names)
        self.assertNotIn("بحرِ ہندی/ متقارب مسدس محذوف", names)

    def test_groups_g5_failun_and_falun_endings(self):
        results = [
            _match("رمل مثمن مخبون محذوف مقطوع", 0),
            _match("رمل مثمن سالم مخبون محذوف", 1),
            _match("رمل مثمن سالم مخبون محذوف", 2),
            _match("بحرِ ہندی/ متقارب مسدس مضاعف", 0),
            _match("بحرِ ہندی/ متقارب مسدس مضاعف", 1),
        ]
        chosen = MeterResolver.resolve_dominant_meter(results)
        names = {item.meter_name for item in chosen}
        self.assertEqual(
            names,
            {
                "رمل مثمن مخبون محذوف مقطوع",
                "رمل مثمن سالم مخبون محذوف",
            },
        )

    def test_tie_between_regular_and_special_goes_to_regular(self):
        results = [
            _match("ہزج مثمن اخرب مکفوف محذوف", 0),
            _match("ہزج مثمن اخرب مکفوف محذوف", 1),
            _match("بحرِ ہندی/ متقارب مسدس مضاعف", 0),
            _match("بحرِ ہندی/ متقارب مسدس مضاعف", 1),
        ]
        chosen = MeterResolver.resolve_dominant_meter(results)
        names = {item.meter_name for item in chosen}
        self.assertEqual(names, {"ہزج مثمن اخرب مکفوف محذوف"})

    def test_special_wins_only_when_it_fits_strictly_more_misras(self):
        results = [
            _match("بحرِ ہندی/ متقارب مثمن مضاعف", 0),
            _match("بحرِ ہندی/ متقارب مثمن مضاعف", 1),
            _match("بحرِ ہندی/ متقارب مثمن مضاعف", 2),
            _match("رمل مثمن محذوف", 0),
            _match("رمل مثمن محذوف", 1),
        ]
        chosen = MeterResolver.resolve_dominant_meter(results)
        names = {item.meter_name for item in chosen}
        self.assertEqual(names, {"بحرِ ہندی/ متقارب مثمن مضاعف"})

    def test_regular_bahr_holds_a_poem_it_mostly_fits(self):
        hazaj = "ہزج مثمن اخرب سالم"
        zamzama = "بحرِ زمزمہ/ متدارک مسدس مضاعف"
        results = [_match(zamzama, line) for line in range(4)]
        results += [_match(hazaj, line) for line in range(3)]
        chosen = MeterResolver.resolve_dominant_meter(results)
        self.assertEqual({item.meter_name for item in chosen}, {hazaj})

    def test_special_meter_wins_when_regular_bahr_fits_too_few_misras(self):
        hazaj = "ہزج مثمن اخرب سالم"
        zamzama = "بحرِ زمزمہ/ متدارک مسدس مضاعف"
        results = [_match(zamzama, line) for line in range(4)]
        results += [_match(hazaj, line) for line in range(2)]
        chosen = MeterResolver.resolve_dominant_meter(results)
        self.assertEqual({item.meter_name for item in chosen}, {zamzama})

    def test_unmatched_misra_is_left_out_of_the_regular_share(self):
        hazaj = "ہزج مثمن اخرب سالم"
        zamzama = "بحرِ زمزمہ/ متدارک مسدس مضاعف"
        # Three of four scanned lines fit the regular bahr. A fifth line with
        # no match must stay out of the share, or 3/5 would fall below 75%.
        results = [_match(zamzama, line) for line in range(4)]
        results += [_match(hazaj, line) for line in range(3)]
        results.append(_match("", 4))
        chosen = MeterResolver.resolve_dominant_meter(results)
        self.assertEqual({item.meter_name for item in chosen}, {hazaj})

    def test_betaabi_line_does_not_overturn_the_poem_bahr(self):
        hazaj = "ہزج مثمن اخرب سالم"
        scanner = Scansion()
        for line in (
            "میں اس کی جدائی میں تصدیع بہت پائی",
            "درویشی و کم پائی بے صبری و تنہائی",
            "اس رفتہ کی جاں بخشی ٹک آتے ہوئی اس کے",
            "رکھتے ہی قدم مجھ میں پھر جان گئی آئی",
            "تھا صبر و سکوں جب تک رہتا تھا مجھے غش سا",
            "بیتابی دل سر پر ایک اور بلا لائی",
            "اس میری جراحت پر کل داور محشر بھی",
            "ڈرتا ہوں کہے ریجھا کیا تیغ ستم کھائی",
            "اے میرؔ کسے دیں ہیں جب تک نہ نصیبہ ہو",
            "کر شکر ملی ہے جو اس در کی جبیں سائی",
        ):
            scanner.add_line(Lines(line))
        result = scanner.get_scansion()
        self.assertEqual(result["poem_dominant_bahrs"], [hazaj])

    def test_genuine_hindi_and_zamzama_still_win(self):
        hindi = [
            _match("بحرِ ہندی/ متقارب مثمن مضاعف", 0),
            _match("بحرِ ہندی/ متقارب مثمن مضاعف", 1),
        ]
        zamzama = [
            _match("بحرِ زمزمہ/ متدارک مثمن مضاعف", 0),
            _match("بحرِ زمزمہ/ متدارک مثمن مضاعف", 1),
        ]
        self.assertEqual(
            {item.meter_name for item in MeterResolver.resolve_dominant_meter(hindi)},
            {"بحرِ ہندی/ متقارب مثمن مضاعف"},
        )
        self.assertEqual(
            {item.meter_name for item in MeterResolver.resolve_dominant_meter(zamzama)},
            {"بحرِ زمزمہ/ متدارک مثمن مضاعف"},
        )

    def test_g8_family_ties_zamzama_on_a_two_line_sher(self):
        results = [
            _match("خفیف مسدس مخبون محذوف", 0),
            _match("خفیف مسدس مخبون محذوف", 0),
            _match("خفیف مسدس مخبون محذوف مقطوع", 1),
            _match("بحرِ زمزمہ/ متدارک مربع مضاعف", 0),
            _match("بحرِ زمزمہ/ متدارک مربع مضاعف", 1),
        ]
        chosen = MeterResolver.resolve_dominant_meter(results)
        names = {item.meter_name for item in chosen}
        self.assertEqual(
            names,
            {
                "خفیف مسدس مخبون محذوف",
                "خفیف مسدس مخبون محذوف مقطوع",
            },
        )

    def test_path_counts_when_caller_supplies_no_line_identity(self):
        results = []
        for _ in range(3):
            item = LineScansionResult()
            item.meter_name = "ہزج مثمن سالم"
            item.feet = "مفاعیلن مفاعیلن مفاعیلن مفاعیلن"
            results.append(item)
        other = LineScansionResult()
        other.meter_name = "رمل مثمن محذوف"
        other.feet = "فاعلاتن فاعلاتن فاعلاتن فاعلن"
        results.append(other)
        chosen = MeterResolver.resolve_dominant_meter(results)
        self.assertEqual({item.meter_name for item in chosen}, {"ہزج مثمن سالم"})

    def test_line_default_follows_sibling_in_winning_family(self):
        scanner = Scansion()
        scanner.add_line(Lines("درد مِنّت کشِ دوا نہ ہوا"))
        scanner.add_line(Lines("میں نہ اچھا ہوا، برا نہ ہوا"))
        scanner.add_line(Lines("جمع کرتے ہو کیوں رقیبوں کو"))
        result = scanner.get_scansion()
        self.assertEqual(result["poem_dominant_bahrs"], ["خفیف مسدس مخبون محذوف"])

        last_line = result["line_results"][2]["results"]
        sibling = "خفیف مسدس مخبون محذوف مقطوع"
        # The sibling must come after an unrelated meter for this to be a real check.
        self.assertNotEqual(last_line[0]["meter_name"], sibling)
        defaults = [item["meter_name"] for item in last_line if item["is_default"]]
        self.assertEqual(defaults, [sibling])

    def test_regular_tie_keeps_the_first_seen_bahr(self):
        first_bahr = "ہزج مثمن محذوف"
        second_bahr = "رمل مثمن سالم"
        for first, second in ((first_bahr, second_bahr), (second_bahr, first_bahr)):
            results = [
                _match(first, 0), _match(second, 0),
                _match(first, 1), _match(second, 1),
            ]
            chosen = MeterResolver.resolve_dominant_meter(results)
            self.assertEqual({item.meter_name for item in chosen}, {first})

    def test_regular_tie_prefers_the_usual_bahr(self):
        usual = "مضارع مثمن اخرب"
        other = "رمل مثمن مشکول مسکّن"
        for first, second in ((usual, other), (other, usual)):
            results = [
                _match(first, 0), _match(second, 0),
                _match(first, 1), _match(second, 1),
            ]
            chosen = MeterResolver.resolve_dominant_meter(results)
            self.assertEqual({item.meter_name for item in chosen}, {usual})

    def test_regular_tie_uses_meter_preference(self):
        results = [
            _match("ہزج مثمن سالم", 0), _match("رمل مثمن محذوف", 0),
            _match("ہزج مثمن سالم", 1), _match("رمل مثمن محذوف", 1),
        ]
        chosen = MeterResolver.resolve_dominant_meter(results)
        self.assertEqual({item.meter_name for item in chosen}, {"رمل مثمن محذوف"})

    def test_representative_variant_comes_first_and_follows_misras(self):
        many_paths = "رمل مثمن سالم مخبون محذوف"
        many_misras = "رمل مثمن مخبون محذوف مقطوع"
        results = [_match(many_paths, 0) for _ in range(5)]
        results += [_match(many_misras, 1), _match(many_misras, 2)]
        chosen = MeterResolver.resolve_dominant_meter(results)
        self.assertEqual(chosen[0].meter_name, many_misras)
        self.assertEqual(len(chosen), len(results))

    def test_original_line_identifies_misras_without_line_index(self):
        many_paths = "ہزج مثمن سالم"
        many_misras = "رمل مثمن محذوف"
        results = [_match(many_paths, 0) for _ in range(5)]
        results += [_match(many_misras, 1), _match(many_misras, 2)]
        for item in results:
            item.line_index = -1
        chosen = MeterResolver.resolve_dominant_meter(results)
        self.assertEqual({item.meter_name for item in chosen}, {many_misras})

    def test_preference_keys_are_full_meter_names(self):
        known = set(METER_NAMES)
        for name in METER_PREFERENCE:
            with self.subTest(name=name):
                self.assertIn(name, known)

    def test_single_line_prefers_a_usual_bahr_over_a_rarer_one(self):
        usual = "خفیف مسدس مخبون محذوف مقطوع"
        rare = "رمل مسدس مخبون محذوف مسکن"
        rare_feet = "فاعلاتن فَعِلاتن فِعْلن"
        usual_feet = "فاعلاتن مفاعلن فعلن"
        # The rare bahr must score higher, or the old foot-match fallback
        # would already choose the usual bahr and this test would not
        # exercise the usual-bahr filter.
        self.assertGreater(
            MeterResolver.calculate_score(rare, rare_feet),
            MeterResolver.calculate_score(usual, usual_feet),
        )
        results = [
            _match(rare, 0, feet=rare_feet),
            _match(usual, 0, feet=usual_feet),
        ]
        chosen = MeterResolver.resolve_dominant_meter(results)
        self.assertEqual(chosen[0].meter_name, usual)

    def test_single_line_prefers_a_regular_bahr_over_hindi(self):
        results = [
            _match("بحرِ ہندی/ متقارب مثمن مضاعف", 0),
            _match("ہزج مثمن محذوف", 0),
        ]
        chosen = MeterResolver.resolve_dominant_meter(results)
        self.assertEqual({item.meter_name for item in chosen}, {"ہزج مثمن محذوف"})

    def test_single_line_fallback_leads_with_best_scoring_variant(self):
        sibling = "خفیف مسدس مخبون محذوف"
        scored = "خفیف مسدس مخبون محذوف مقطوع"
        results = [
            _match("بحرِ ہندی/ متقارب مثمن مضاعف", 0),
            _match(sibling, 0),
            _match(scored, 0, feet="فاعلاتن مفاعلن فِعْلن"),
        ]
        chosen = MeterResolver.resolve_dominant_meter(results)
        self.assertEqual([item.meter_name for item in chosen], [scored, sibling])

    def test_tie_between_special_meters_goes_to_hindi(self):
        hindi = "بحرِ ہندی/ متقارب مثمن مضاعف"
        zamzama = "بحرِ زمزمہ/ متدارک مثمن مضاعف"
        for first, second in ((hindi, zamzama), (zamzama, hindi)):
            results = [
                _match(first, 0), _match(second, 0),
                _match(first, 1), _match(second, 1),
            ]
            chosen = MeterResolver.resolve_dominant_meter(results)
            self.assertEqual({item.meter_name for item in chosen}, {hindi})

    def test_family_keys_cover_the_accepted_regular_pairs(self):
        pairs = [
            ("رمل مثمن مخبون محذوف مقطوع", "رمل مثمن سالم مخبون محذوف"),
            ("خفیف مسدس مخبون محذوف مقطوع", "خفیف مسدس مخبون محذوف"),
            ("مجتث مثمن مخبون محذوف مسکن", "مجتث مثمن مخبون محذوف"),
            ("رمل مسدس مخبون محذوف مسکن", "رمل مسدس مخبون محذوف"),
            ("ہزج مسدس اخرب مقبوض محذوف", "ہزج مسدس اخرم اشتر محذوف"),
            ("بحرِ ہندی/ متقارب مسدس مضاعف", "بحرِ ہندی/ متقارب مثمن مضاعف"),
            ("بحرِ زمزمہ/ متدارک مسدس مضاعف", "بحرِ زمزمہ/ متدارک مثمن مضاعف"),
        ]
        for first, second in pairs:
            with self.subTest(first=first, second=second):
                self.assertEqual(bahr_group_key(first), bahr_group_key(second))
        self.assertEqual(len({bahr_group_key(first) for first, _ in pairs}), len(pairs))


if __name__ == "__main__":
    unittest.main()
