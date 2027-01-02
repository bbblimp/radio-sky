import unittest

import numpy as np

from experiments import displaced
from tests.findings import rows


class DisplacedTests(unittest.TestCase):
    def test_displaced_sum_and_boundary(self):
        power = np.zeros((16, 65536))
        power[:12, 0] = 40
        power[12:, -11:-8] = [2, 16, 2]
        n, d, peak, five = displaced.ratios(power, 0)
        self.assertEqual((n, d, peak, five), (12, 4, 1.6, 2.))
        metric = dict(aligned=n, peak=peak, five=five)
        self.assertEqual(displaced.choose(metric, "peak"), "anchor")
        self.assertEqual(displaced.choose(metric, "five"), "original")
        self.assertEqual(displaced.choose(dict(aligned=9), "five"), "original")

    def test_change_of_mask_and_residual_cost(self):
        data = displaced.study()
        self.assertEqual([list(map(str, r)) for r in displaced.summary(data)],
                         [list(r.values()) for r in rows("displaced-summary")])
        jump = data["TW", "jump", 2, "active", "anchor", "five"].counts()
        self.assertEqual((jump[2:4], jump[-4:]), ((48, 0), (0, 28, 28, 0)))
        slope = data["TW", "slope", 4, "active", "original", "five"].counts()
        self.assertEqual((slope[2:4], slope[-4:]), ((0, 7), (15, 14, 0, 1)))
