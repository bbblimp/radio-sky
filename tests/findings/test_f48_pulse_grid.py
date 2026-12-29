import unittest
from pathlib import Path

import numpy as np

from experiments.pulse_blocks import best
from experiments.pulse_plot import render
from tests.findings import rows


class PulseGridTests(unittest.TestCase):
    def test_fractional_frequency_in_original_bin_units(self):
        x = np.exp(2j*np.pi*13.25*np.arange(128)/128)[None, :]
        coarse = best(x, 128)
        fine = best(x, 128, 4)
        self.assertEqual(coarse.index[0], 13)
        self.assertEqual(fine.index[0], 13.25)
        self.assertAlmostEqual(fine.score[0], 128)
        self.assertGreater(fine.score[0], coarse.score[0])

    def test_harmonic_ambiguity_remains(self):
        self.assertEqual(render(rows("pulse-grid")), Path("results/pulse-clock-grid.svg").read_text())
        data = [r for r in rows("pulse-grid") if r["split"] == "test" and r["mode"] == "equal"]
        def count(case, method, metric):
            group = [r for r in data if r["case"] == case and r["method"] == method]
            self.assertEqual(sum(int(r["n"]) for r in group), 1280)
            return sum(int(r[metric]) for r in group)
        for m in ("clock", "clock4"):
            self.assertEqual(count("pulse", m, "alerts"), 20)
        self.assertEqual(count("opposite", "clock", "positive"), 211)
        self.assertEqual([count("opposite", "clock4", k) for k in
                          ("positive", "harmonic", "alerts", "gain_clock", "loss_clock")],
                         [283, 484, 786, 190, 118])
        self.assertEqual(count("continuous", "whole4", "positive"), 1264)
