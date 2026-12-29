import unittest

import numpy as np

from experiments.track_inputs import HALF, WIDTH, curvature
from tests.findings import rows


class CurvatureTests(unittest.TestCase):
    def test_integrated_phase(self):
        t = np.array([-HALF, -HALF/2, 0, HALF/2, HALF])
        for bend in (0, -4, 16):
            left = curvature(t-.0001, bend)
            right = curvature(t+.0001, bend)
            hz = np.angle(right/left)/(.0004*np.pi)
            np.testing.assert_allclose(hz, bend*WIDTH*(t/HALF)**2, atol=1e-8)

    def test_linear_failure_when_the_neighbour_bends(self):
        data = rows("curve-scores")
        self.assertEqual(len(data), 900)
        for d, extra, zero, eight in ((0, 0, 20, 23), (1, 0, 17, 16), (4, 64, 0, 0), (16, 64, 0, 0)):
            trial = [r for r in data if abs(int(r["bend"])) == d and r["energy"] == "4096"]
            self.assertEqual(len(trial), 192)
            self.assertEqual(sum(r["track_reports"] == "2" for r in trial if r["case"] == "bright"), extra)
            for case, expected in (("cross0", zero), ("cross8", eight)):
                group = [r for r in trial if r["case"] == case]
                self.assertEqual(sum(int(r["track_positive"]) for r in group), expected)
                self.assertFalse(any(int(r["track_absent"]) for r in group))
                self.assertFalse(any(int(r["fixed_positive"]) for r in group))
