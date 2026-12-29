import unittest
import numpy as np
from experiments.clock_search import BINS, CHANNELS, scores
from tests.findings import rows


class PhaseTest(unittest.TestCase):
    def test_fold_sums_only_aligned_slices(self):
        x = np.zeros((1, BINS, BINS, CHANNELS), complex)
        x[:, :, 0, 2] = 1
        power, winners = scores(x, np.ones(BINS))
        np.testing.assert_array_equal(winners, 2)
        np.testing.assert_allclose(power[0, :3], [1, BINS, 1/BINS])

    def test_fold_can_hurt_continuous_tone(self):
        bank = {(r["case"],r["method"]):int(r["accepted"]) for r in rows("combined-clock")}
        for case in ("aligned","opposite"):
            self.assertGreater(bank[case,"combined"], bank[case,"whole"])
        self.assertLess(bank["continuous","combined"], bank["continuous","whole"])
