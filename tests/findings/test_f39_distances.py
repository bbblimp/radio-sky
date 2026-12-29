import unittest

from experiments.edge_distance import METHODS, pair
from tests.findings import rows


class DistanceTests(unittest.TestCase):
    def test_reference_geometry_and_prior_results(self):
        data = rows("edge-distance")
        self.assertEqual(len(data), 11*21*2*17)
        old = {(str(i), r["date"], r["band"], r["edge"], r["steps_in"]): r
               for i, file in enumerate(("parkes-check", "parkes-alternate")) for r in rows(file)}
        for r in data:
            d = int(r["steps_in"])
            ref, outer, inner = pair(r["side"], d)
            self.assertEqual(ref-outer, inner-ref)
            self.assertEqual(inner-outer, float(r["interior_mhz"])-float(r["edge_mhz"]))
            self.assertEqual(ref-outer, float(r["ref_mhz"])-float(r["edge_mhz"]))
            for m in METHODS:
                self.assertEqual(r[m+"_shifted"], "0")
                self.assertEqual(int(r[m+"_detected"]), 2*int(r[m+"_matched"]) > int(r["rows"]))
            if d in (0, 1, 8):
                key = r["alternate"], r["date"], r["band"], r["side"], str(d)
                self.assertEqual(r["central_detected"], old.pop(key)["detected"])
        self.assertFalse(old)

    def test_every_visit_and_a_counterexample_further_in(self):
        data = [r for r in rows("edge-distance") if r["alternate"] == "0"]
        for source, side, expected in (("J0835-4510", "low", [18, 56]),
                                       ("J0835-4510", "high", [7, 58]),
                                       ("J1644-4559", "low", [0, 50]),
                                       ("J1644-4559", "high", [1, 55])):
            items = [r for r in data if r["source"] == source and r["side"] == side]
            def count(z):
                return [sum(int(r[m+"_detected"]) for r in z) for m in ("edge", "interior")]
            self.assertEqual(count([r for r in items if r["steps_in"] == "0"]), expected)
            for d in range(4):
                for date in {r["date"] for r in items}:
                    trial = [r for r in items if r["steps_in"] == str(d) and r["date"] == date]
                    self.assertEqual(len(trial), 21)
                    a, b = count(trial)
                    self.assertLess(a, b)
        self.assertEqual(count([r for r in data if r["source"] == "J0835-4510"
                                and r["side"] == "high" and r["steps_in"] == "4"]), [57, 57])
