from itertools import groupby
import unittest

import numpy as np

from experiments.drift_search import reference, summarize, time_axis
from tests.findings import rows


class DriftTests(unittest.TestCase):
    def test_midpoint_and_negative_drift(self):
        t = time_axis(1024, 128)
        phase = 2*np.pi*7*t - np.pi*2*t*t
        x = np.column_stack((np.sign(np.cos(phase)), np.sign(np.sin(phase))))
        coeff = np.exp(-1j*np.pi*np.array([-2, 0, 2])[:, None]*t**2)
        peaks = list(reference(x, coeff, 128))
        self.assertEqual(max(peaks, key=lambda v: v[1]), peaks[0])
        self.assertEqual(peaks[0][0], 7)

    def test_cpu_gpu_peak_agreement(self):
        data = rows("drift-search")
        self.assertEqual(len(data), 420)
        for r in data:
            for method in ("cpu", "gpu"):
                self.assertEqual(r[method+"_bin"], r["ref_bin"])
                self.assertAlmostEqual(float(r[method+"_score"]), float(r["ref_score"]), delta=.0002)
                self.assertGreater(float(r[method+"_ms"]), 0)
        for (_, case), items in groupby(data, lambda r: (r["source"], r["case"])):
            batch = list(items)
            self.assertEqual(len(batch), 21)
            winners = list(summarize(batch))
            self.assertEqual(len(set(winners)), 1)
            self.assertEqual(winners[0][2], None if case == "original" else int(case != "offgrid"))
