import unittest

import numpy as np

from experiments.persistence import groups, cut
from experiments.persistence_scores import ALL
from tests.findings import rows


class RepeatTests(unittest.TestCase):
    def test_adjacent_same_bin_in_same_group(self):
        x = np.zeros((16, 256))
        x[7:9, 3] = 15
        x[1, 5] = x[2, 6] = 9
        x[3:5, 13] = 8
        self.assertEqual(groups(x).argmax(axis=2)[0].tolist(), [3, 13, 13])
        self.assertFalse(groups(x)[1, 1].any())
        self.assertEqual(cut(np.array([1, 2, 2, 2, 3]), 2), 2)

    def test_match_accounting_and_control_budget(self):
        data = rows("persistence")
        self.assertEqual(len(data), 2950)
        for r in data:
            if r["case"] != "original":
                self.assertEqual(int(r["centres"])-int(r["both"]), int(r["positive_only"]))
        for name in ALL:
            blank = [r for r in data if r["method"] == name and r["case"] == "original"]
            for sample, n in (("calibration", 40), ("equal", 112)):
                self.assertEqual(sum(int(r["candidates"]) for r in blank if r["set"] == sample), n)
            self.assertEqual({r["cut"] for r in blank if r["set"] != "equal"},
                             {blank[0]["cut"]})

    def test_burst_and_persistent_triplet_reverse_ranking(self):
        d = rows("persistence")
        for case, counts in (("common", [96, 158, 1184]), ("burst", [4863, 28, 3111])):
            self.assertEqual([sum(int(r["positive_only"]) for r in d if r["set"] == "equal"
                                  and r["method"] == mode and r["case"] == case)
                              for mode in ("fixed_peak", "fixed_adjacent", "fixed_sum")], counts)
