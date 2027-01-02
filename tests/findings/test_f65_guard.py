import unittest

import numpy as np

from experiments.visit_guard import METHODS, choose, results, summary
from tests.findings import rows


class GuardTests(unittest.TestCase):
    def test_power_alone_can_move_a_pair_with_little_improvement(self):
        base = np.array([[40, 9, 10, 10.5, 11.]]).T
        new = np.array([[52, 8, 10, 11, 13.]]).T
        np.testing.assert_equal(choose("power", base, new, 12, 1), new)
        np.testing.assert_equal(choose("improvement", base, new, 12, 1), base)
        np.testing.assert_equal(choose("improvement", base, new, 12, .5), new)

    def test_keep_the_same_alerts_and_count_both_directions(self):
        data = results()
        self.assertEqual([list(map(str, r)) for r in summary(data)], [list(r.values()) for r in rows("guard-summary")])
        for (case, m), (_, metrics) in data.items():
            np.testing.assert_equal(metrics["alerts"], data[case, "pair"][1]["alerts"])
        for case, n in (("moving", 160), ("reverse", 105), ("missing", 128), ("independent", 122)):
            self.assertEqual(data[case, "improvement"][1]["pair"].sum(), n)
        self.assertEqual([data["moving", m][1]["loss"].sum() for m in METHODS], [0, 27, 27, 6])
        self.assertEqual(data["missing", "improvement"][1]["false_support_good_pair"].sum(), 5)
