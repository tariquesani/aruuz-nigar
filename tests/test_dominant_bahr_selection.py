"""Dominant-bahr selection counts misras and groups accepted variants."""

import unittest

from aruuz.models import LineScansionResult, Lines
from aruuz.scansion import Scansion
from aruuz.scansion.scoring import MeterResolver, bahr_group_key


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
        scanner.add_line(Lines("دم اندھیرے میں گھٹ رہا ہے خمارؔ"))
        scanner.add_line(Lines("اور چاروں طرف اجالا ہے"))
        result = scanner.get_scansion()
        poem = result["poem_dominant_bahrs"]
        self.assertEqual(len(poem), 1)
        poem_group = bahr_group_key(poem[0])
        for line in result["line_results"]:
            defaults = [item for item in line["results"] if item["is_default"]]
            self.assertEqual(len(defaults), 1)
            self.assertEqual(bahr_group_key(defaults[0]["meter_name"]), poem_group)

    def test_family_keys_cover_the_accepted_regular_pairs(self):
        self.assertEqual(
            bahr_group_key("رمل مثمن مخبون محذوف مقطوع"),
            bahr_group_key("رمل مثمن سالم مخبون محذوف"),
        )
        self.assertEqual(
            bahr_group_key("بحرِ ہندی/ متقارب مسدس مضاعف"),
            bahr_group_key("بحرِ ہندی/ متقارب مثمن مضاعف"),
        )


if __name__ == "__main__":
    unittest.main()
