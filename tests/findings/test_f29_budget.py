import unittest

import numpy as np

from experiments.combined_budget import INDICES, four
from tests.findings import rows


class BudgetTests(unittest.TestCase):
    def test_one_record_per_distinct_bin(self):
        power = np.full((2, 9), 2.)
        bins = np.zeros((2, 9), dtype=int)
        bins[:, INDICES] = [3, 4, 3, 5]
        power[1, INDICES[0]] = 1
        self.assertEqual(four(power, bins, np.ones(4)).tolist(),
                         [[3, 4, -1, 5], [-1, 4, 3, 5]])

    def test_budget_and_generalisation(self):
        data = rows("combined-budget")
        self.assertEqual(len(data), 3*13*6)
        four_rows = {(r["set"], r["case"]): r for r in data if r["method"] == "four"}
        for r in data:
            combined = four_rows[r["set"], r["case"]]
            self.assertEqual(int(combined["positive_only"]),
                             int(r["positive_only"])+int(r["gain_to_four"])-int(r["loss_to_four"]))
        for name, expected in (("equal", [687, 335, 93, 47]), ("frozen", [649, 313, 93, 45])):
            self.assertEqual([int(four_rows[name, f"duration{d}"]["positive_only"])
                              for d in (1, 2, 4, 8)], expected)
        self.assertEqual(int(four_rows["equal", "burst"]["control_load"]), 108)
