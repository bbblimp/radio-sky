import unittest

import numpy as np

from experiments.visit_scores import TOLERANCES, parse, report
from experiments.visit_search import GRID, LENGTH, ROTATIONS, gates, pulse_power
from tests.findings import rows


class RotationPowerTests(unittest.TestCase):
    def test_short_autocorrelation_equals_individual_pulse_ffts(self):
        rng = np.random.default_rng(52)
        x = rng.normal(size=(2, LENGTH))+1j*rng.normal(size=(2, LENGTH))
        windows = list(gates(LENGTH, ROTATIONS))
        self.assertEqual(sum(s.stop-s.start for group in windows for s in group), LENGTH)
        for group in windows:
            expected = sum(abs(np.fft.fft(x[:, s], n=GRID))**2 for s in group)
            actual = pulse_power(x, group, GRID)
            np.testing.assert_allclose(actual, expected, rtol=1e-12)
            z = x.copy()
            for i, s in enumerate(group):
                z[:, s] *= np.exp(.7j*i)
            np.testing.assert_allclose(pulse_power(z, group, GRID), actual, rtol=1e-12)

    def test_broad_localisation_is_separate(self):
        self.assertGreater(TOLERANCES["coarse"], 37)
        d = {m: (alerts, exact, coarse) for mode, pair, case, m, cut, n, alerts, exact, _, _, coarse, *_ in
             report(parse(rows("visit-scores"))) if (mode, pair, case) == ("frozen", "all", "reset_off48")}
        self.assertEqual(d["power"], (285, 15, 281))
        self.assertEqual(d["joint"], (87, 2, 83))
        self.assertEqual(d["mistimed"], (16, 0, 4))
