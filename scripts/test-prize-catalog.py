import json
import unittest
from collections import Counter
from pathlib import Path


class PrizeCatalogueTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = json.loads(Path("assets/prize-catalog.json").read_text(encoding="utf-8"))
        cls.records = data["records"]
        cls.by_number = {row[0]: dict(row[1:]) for row in cls.records}

    def test_complete_ordered_components(self):
        self.assertEqual(len(self.records), 14007)
        self.assertEqual(list(self.by_number), sorted(self.by_number))
        counts = Counter(kind for row in self.records for kind, _ in row[1:])
        self.assertEqual(counts, {"p": 1794, "t": 2997, "c": 495, "a": 6,
                                  "g": 1, "s": 1, "ter": 1, "cu": 2, "q": 8, "r": 9999})
        self.assertEqual(sum(amount for row in self.records for _, amount in row[1:]), 1400000)

    def test_accumulations_and_major_exception(self):
        self.assertEqual(self.by_number[76], {"p": 100, "t": 100, "r": 20})
        for number, total in [(11075, 2100), (41077, 1350), (65538, 1060)]:
            self.assertEqual(sum(self.by_number[number].values()), total)
        self.assertEqual(self.by_number[11076], {"g": 400000})
        self.assertEqual(self.by_number[41078]["s"], 125000)
        self.assertEqual(self.by_number[65539]["ter"], 50000)

    def test_refund_rule_and_boundaries(self):
        for number in range(100000):
            self.assertEqual("r" in self.by_number.get(number, {}), number % 10 == 6 and number != 11076)
        self.assertNotIn(0, self.by_number)
        self.assertNotIn(99999, self.by_number)


if __name__ == "__main__":
    unittest.main()
