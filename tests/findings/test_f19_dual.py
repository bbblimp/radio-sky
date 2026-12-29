from itertools import product
import unittest

import numpy as np

from experiments.dual_search import CONDITIONS, PG, POLICIES, decisions, evaluate, selection, signs
from experiments.modulation import waveform
from tests.findings import rows


class BranchTests(unittest.TestCase):
    def test_sideband_and_centre_both_survive(self):
        truth = np.array([110])
        signals = [waveform(case, truth, np.zeros((1, 4))) for case in ("tone", "fm", "common")]
        _, bins, flags = evaluate(signs(np.vstack(signals)), (10, 11, 14))
        self.assertEqual(bins[:, 1].tolist(), [110, 110, 110])
        self.assertEqual(bins[0, 0], 110)
        self.assertTrue((bins[1:, 0] != 110).all())
        self.assertEqual(selection(flags, bins, "plain").sum(axis=1).tolist(), [1, 1, 1])
        self.assertEqual(selection(flags, bins, "preserve").sum(axis=1).tolist(), [1, 2, 2])

    def test_thresholds_and_duplicate_bins(self):
        power = np.array([[10, 15], [11, 16], [11, 16], [12, 16]])
        flags = decisions(power, (10, 11, 15))
        self.assertEqual(flags.tolist(), [0, 5, 5, 7])
        bins = np.array([[3, 5], [3, 3], [3, 5], [3, 5]])
        self.assertEqual(selection(flags, bins, "preserve").astype(int).tolist(),
                         [[0, 0], [1, 0], [1, 1], [1, 1]])
        self.assertEqual(selection(flags, bins, "split").astype(int).tolist(),
                         [[0, 0], [0, 1], [0, 1], [1, 1]])

    def test_recoveries_and_background_cost(self):
        data = rows("dual-search")
        idx = {(r["source"], r["case"], r["policy"]): r for r in data}
        self.assertEqual(len(data), len(idx))
        self.assertEqual(set(idx), set(product(PG, CONDITIONS, POLICIES)))
        for (source, case, mode), r in idx.items():
            self.assertEqual(int(r["blocks"]), 4096)
            self.assertLessEqual(int(r["alarms"]), int(r["candidates"]))
            if case == "original":
                continue
            plain = int(idx[source, case, "plain"]["centres"])
            self.assertEqual(int(r["centres"]), plain + int(r["gained"]) - int(r["lost"]))
            previous = plain - int(idx[source, case, "plain"]["both"])
            self.assertEqual(int(r["centres"]) - int(r["both"]),
                             previous + int(r["positive_gain"]) - int(r["positive_loss"]))
            if mode == "preserve":
                self.assertEqual(int(r["lost"]), 0)
            self.assertLessEqual(int(r["both"]), min(int(r["absent"]), int(r["centres"])))

        def sums(case, key):
            return [sum(int(idx[k, case, p][key]) for k in PG) for p in POLICIES]

        self.assertEqual(sums("original", "candidates"), [167, 191, 172])
        self.assertEqual(sums("original", "alarms"), [167, 188, 170])
        self.assertEqual(sums("tone", "lost"), [0, 0, 152])
        self.assertEqual(sums("tone", "positive_gain"), [0, 1, 1])
        self.assertEqual(sums("tone", "positive_loss"), [0, 1, 153])
        for case, expected in zip(CONDITIONS[1:], [[8697, 8698, 8546], [3, 1480, 1480],
                                  [497, 1408, 1391], [3, 473, 473], [1, 49, 49], [4, 6, 6]]):
            self.assertEqual(sums(case, "centres"), expected)
