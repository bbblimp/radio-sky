import unittest

import numpy as np

from experiments.change_penalty import decide, METHODS
from tests.findings import rows


class StepTests(unittest.TestCase):
    def test_cost_of_a_change(self):
        x = np.zeros((2, 8, 16))
        x[0, :4, 7] = x[1, :3, 7] = 8.
        x[0, 4:, 8] = .5
        x[1, 3:, 8] = 8.
        estimates = decide(x)
        self.assertEqual(estimates[0, :, 3].tolist(), [0, 4, 0, 0])
        self.assertEqual(estimates[1, -1, 1:].tolist(), [7, 8, 3])

    def test_steady_and_moving_targets(self):
        data = rows("change-penalty")
        self.assertEqual(len(data), 580)
        for case, key, expected in (("original", "alerts", [112]*4),
                                    ("steady", "steps", [0, 1303, 733, 779]),
                                    ("variable", "positive_only", [0, 210, 159, 178]),
                                    ("variable", "timed", [0, 68, 51, 90])):
            self.assertEqual([sum(int(r[key]) for r in data if r["sample"] == "equal"
                                  and r["case"] == case and r["method"] == method)
                              for method in METHODS], expected)
