import unittest

import numpy as np

from experiments.interruption_analysis import analyse, index, table
from experiments.interruption_inputs import HALF, SHAPES, WIDTH, modulation
from tests.findings import rows


class InterruptionTests(unittest.TestCase):
    def test_equal_energy_and_frequency_laws(self):
        u = np.arange(-8192, 8192)/8192
        for shape in SHAPES:
            x = modulation(u, shape)
            self.assertAlmostEqual(np.mean(abs(x)**2), 1.)
            self.assertEqual(np.count_nonzero(x == 0), 4096 if shape in ("start", "centre") else 0)
            m = (u[1:]+u[:-1])/2
            law = {"ripple": 8*np.sin(2*np.pi*m), "corner": 20*abs(m),
                   "straight": np.zeros_like(m)}.get(shape, 12*m*m)
            z = x[1:]*x[:-1].conj()
            estimate = np.angle(z)/(2*np.pi*WIDTH*HALF*np.diff(u))
            np.testing.assert_allclose(estimate[z != 0], law[z != 0], atol=1.e-6)

    def test_matched_controls_and_fallback(self):
        raw = rows("interruption-scores")
        self.assertEqual(len(raw), 2535+51)
        with self.assertRaises(ValueError):
            index(raw[1:])
        with self.assertRaises(ValueError):
            index(raw+[raw[0]])
        data = analyse()
        self.assertEqual([list(r.values()) for r in rows("interruption-summary")],
                         [list(map(str, r)) for r in table(data)])
        for shape, n, extra in zip(SHAPES, (25, 26, 28, 0, 27, 23, 0), (3, 1, 3, 80, 2, 31, 80)):
            self.assertEqual(len(data["test",shape,"full","original","fit"][4]["mid"][0]), n)
            self.assertEqual(data["test",shape,"none","original","fit"][3], extra)
        start = [r for r in raw if r["neighbour"] == "start" and r["split"] == "test"
                 and r["target"] == "none"]
        self.assertEqual(len(start), 80)
        self.assertTrue(all(r["fitted"] == "0" for r in start))
