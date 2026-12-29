import unittest

from experiments.neighbour_scores import separation
from tests.findings import rows


class NeighbourTests(unittest.TestCase):
    def test_secondary_separation_and_load(self):
        self.assertEqual(separation(65534, 2), 4)
        data = rows("neighbour-scores")
        self.assertEqual(len(data), 801)
        cut = float(rows("drift-cuts")[2]["cut"])
        for r in data:
            triggered = float(r["first_score"]) > cut
            self.assertEqual(triggered, bool(r["second_score"]))
            if triggered:
                self.assertGreater(separation(int(r["first_bin"]), int(r["second_bin"])), 160)
            self.assertEqual(int(r["reports"]), int(triggered) + int(float(r["second_score"] or 0) > cut))
        noise = {r["placement"]: r for r in data if r["case"] == "noise"}
        self.assertEqual(set(noise), {r["id"] for r in rows("drift-noise")
                                     if r["sample"] == "check" and float(r["fine"]) > cut})
        self.assertEqual(sum(int(r["reports"]) for r in noise.values()), 53)

    def test_gains_depend_on_distance(self):
        d = rows("neighbour-scores")
        for sample, case, n, before, after in (("f33", "crowded", 120, 0, 62),
                                               ("new", "80", 60, 10, 10),
                                               ("new", "160", 60, 12, 12),
                                               ("new", "800", 60, 10, 32)):
            trial = [r for r in d if r["sample"] == sample and r["case"] == case]
            self.assertEqual(len(trial), n)
            self.assertEqual(sum(int(r["primary_positive"]) for r in trial), before)
            self.assertEqual(sum(int(r["both_positive"]) for r in trial), after)
            self.assertFalse(any(int(r["both_absent"]) for r in trial))
