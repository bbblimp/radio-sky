import unittest

from tests.findings import rows


class EdgeTests(unittest.TestCase):
    def test_disjoint_bands_and_paired_outcomes(self):
        data = rows("subband-edges")
        self.assertEqual(len(data), 21*5*6)
        groups = {}
        for r in data:
            band = int(r["band"])
            self.assertNotIn(band, range(3, 8))
            self.assertEqual(r["rows"], r["available"])
            self.assertEqual(r["shifted"], "0")
            step = int(r["steps_in"])
            offset = step if r["edge"] == "low" else 127-step
            self.assertEqual(float(r["mhz"]), 704.5+128*band+offset)
            self.assertEqual(2*int(r["matched"]) > int(r["rows"]), int(r["detected"]))
            groups.setdefault((r["edge"], step), set())
            if int(r["detected"]):
                groups[r["edge"], step].add((band, r["date"]))
        self.assertEqual([len(groups["low", d]) for d in (0, 1, 8)], [19, 26, 47])
        self.assertEqual([len(groups["high", d]) for d in (0, 1, 8)], [5, 21, 42])
        self.assertEqual(groups["high", 0] - groups["high", 1], set())
        self.assertEqual(len(groups["low", 0] - groups["low", 1]), 2)
