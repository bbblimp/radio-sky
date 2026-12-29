from pathlib import Path
import unittest

import numpy as np

from experiments.track_plot import render
from experiments.track_reference import FFT, SEGMENTS, fit_offsets, keep
from tests.findings import rows


class FittedTests(unittest.TestCase):
    def test_wrapped_segment_peaks_and_incomplete_coverage(self):
        power = np.zeros((SEGMENTS, FFT))
        u = np.arange(-15, 16, 2)/16
        delta = np.rint(-3+4*u+16*u**2).astype(int)
        power[np.arange(16), (1+delta) % FFT] = 13
        used, fitted, a, b, c = fit_offsets(power, 1)
        self.assertEqual((used, fitted), (16, 1))
        np.testing.assert_allclose([a, b, c], [-3, 4, 16], atol=.5)
        power[:4] = 12
        self.assertEqual(fit_offsets(power, 1), (12, 0, 0., 0., 0.))
        power[11:] = 0
        self.assertEqual(fit_offsets(power, 1), (7, 0, 0., 0., 0.))
        bins = np.arange(-120, 120)
        np.testing.assert_array_equal(keep(bins, -.2, "fit", (0., 0., 0.)), keep(bins, -.2, "track"))

    def test_independent_peaks_and_fallback(self):
        data = rows("fit-scores")
        self.assertEqual(len(data), 2115+51)
        self.assertEqual(render(data), Path("results/crossing.svg").read_text())
        reference = rows("fit-reference")
        self.assertEqual(len(reference), 48)
        for r in reference:
            self.assertAlmostEqual(float(r["numpy"]), float(r["gpu"]), delta=.002)
            if r["stage"] == "fine":
                current = data[int(r["id"])]
                m = r["method"]
                self.assertEqual(r["bin"], current[m+"_bin"])
                self.assertEqual(int(r["tick"])*.00125, float(current[m+"_rate"]))
                self.assertEqual(r["gpu"], current[m+"_score"])
        for r in data:
            if r["fitted"] == "0":
                for k in ("bin", "rate", "score"):
                    self.assertEqual(r["fit_"+k], r["track_"+k])
            elif r["fitted"] == "1":
                self.assertGreaterEqual(int(r["used"]), 8)
        noise = [r for r in data if r["case"] == "noise"]
        self.assertEqual(len(noise), 51)
        self.assertEqual(sum(int(r["fit_reports"]) for r in noise), 53)
        self.assertFalse(any(int(r["fitted"]) for r in noise))

    def test_replay_and_fresh_trials(self):
        data = rows("fit-scores")
        for source, energy, bend, n, zero, eight, extra in (
                ("PG", 4096, 4, 64, [0, 4, 18], [0, 6, 23], [64, 0, 0]),
                ("PG", 4096, 16, 64, [0, 1, 18], [0, 2, 24], [64, 45, 0]),
                ("FG", 1024, 4, 60, [1, 9, 29], [3, 6, 24], [59, 3, 3]),
                ("FG", 1024, 16, 60, [0, 7, 24], [0, 7, 23], [60, 38, 3]),
                ("FG", 4096, 4, 60, [0, 11, 26], [0, 6, 20], [60, 2, 2]),
                ("FG", 4096, 16, 60, [0, 3, 25], [0, 2, 21], [60, 50, 2]),
                ("FG", 4096, 0, 60, [26, 9, 25], [22, 9, 22], [1, 1, 2])):
            trials = [r for r in data if r["source"].startswith(source) and int(r["energy"]) == energy
                      and abs(int(r["bend"])) == bend]
            for case, expected in (("cross0", zero), ("cross8", eight), ("bright", extra)):
                group = [r for r in trials if r["case"] == case]
                self.assertEqual(len(group), n)
                def count(m):
                    if case == "bright":
                        return sum(r[m+"_reports"] == "2" for r in group)
                    self.assertFalse(any(int(r[m+"_absent"]) for r in group))
                    return sum(int(r[m+"_positive"]) for r in group)
                self.assertEqual([count(m) for m in ("track", "wide", "fit")], expected)
