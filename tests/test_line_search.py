"""line_search.find_meters() must return exactly what CodeTree.find_meter() returns."""

import itertools
import unittest

from aruuz.models import Lines
from aruuz.scansion import Scansion
from aruuz.tree import line_search
from aruuz.tree.code_tree import CodeTree

LINES = (
    "نقش فریادی ہے کس کی شوخیِ تحریر کا",
    "دلِ ناداں تجھے ہوا کیا ہے",
    "ہزاروں خواہشیں ایسی کہ ہر خواہش پہ دم نکلے",
    "پتا پتا بوٹا بوٹا حال ہمارا جانے ہے",
    "پات ہرے ہیں پھول کھلے ہیں کم کم باد و باراں ہے",  # Hindi, with a joined و
    "حلقۂ صوفی میں ذکر، بے نم و بے سوز و ساز",
    "بازیچۂ اطفال ہے دنیا مرے آگے",
    "ستاروں سے آگے جہاں اور بھی ہیں",
    "کسی شے کو نہیں ہے جہاں میں بقا وہ زیادہ ملول و حزیں نہ رہے",  # Zamzama
    "یہ مصرع کسی بحر میں ہرگز نہیں آتا جناب من",
    "دل",
    "دل دل دل دل دل",
    "دل دل دل دل دل و",  # the line ends in a joined و, whose code is empty
)


def _signature(paths) -> list:
    return [
        (tuple(p.meters), tuple((c.word, c.word_ref, c.code_ref, c.code, c.fuzzy) for c in p.location))
        for p in paths
    ]


class TestLineSearch(unittest.TestCase):
    def test_same_paths_in_the_same_order(self):
        scanner = Scansion()
        for text in LINES:
            with self.subTest(line=text):
                line = Lines(text)
                scanner.match_line_to_meters(line, 0)
                self.assertEqual(
                    _signature(line_search.find_meters(line)),
                    _signature(CodeTree.build_from_line(line, error_param=8).find_meter()),
                )

    def test_every_short_code_at_every_kind_of_position(self):
        root = line_search._ROOT
        codes = ["".join(c) for n in (1, 2, 3) for c in itertools.product("-=x", repeat=n)]
        for position in (0, 3, 7, 8, 14):
            for code in codes:
                want = sum(
                    1 << k
                    for k, meter in enumerate(line_search._ALL_METERS)
                    if root._is_match(line_search._pattern(meter), "-" * position, code)
                )
                self.assertEqual(line_search._accepting(position, code), want, (position, code))


if __name__ == "__main__":
    unittest.main()
