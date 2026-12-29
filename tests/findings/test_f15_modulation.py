import unittest

import numpy as np

from experiments.modulation import CASES, ENERGY, N, search, waveform
from tests.findings import rows


class Modulation(unittest.TestCase):
    def test_equal_energy(self):
        rng = np.random.default_rng(94)
        centres = np.array([90, 123, 147])
        phases = rng.uniform(0, 2*np.pi, (3, 4))
        for case in CASES:
            x = waveform(case, centres, phases)
            np.testing.assert_allclose(np.sum(abs(x)**2, axis=1), ENERGY, rtol=1e-13)

    def test_demodulation_restores_centre(self):
        x = waveform("fm", np.array([117]), np.zeros((1, 4)))
        scores, found = search(x)
        self.assertEqual(x.shape, (1, N))
        self.assertEqual(abs(found[0, 0]-117), 3)
        self.assertEqual(found[0, 1], 117)
        self.assertAlmostEqual(scores[0, 1], ENERGY)

    def test_simulation_tradeoff(self):
        r = {(x["case"], x["method"]): x for x in rows("modulation")}
        for case in CASES:
            a, b = r[case, "fft"], r[case, "expanded"]
            self.assertEqual(int(b["centres"])-int(a["centres"]),
                             int(b["gained_centres"])-int(b["lost_centres"]))
        self.assertEqual(int(r["common", "expanded"]["alarms"]), 6942)
        self.assertLess(int(r["tone", "expanded"]["centres"]), int(r["tone", "fft"]["centres"]))
