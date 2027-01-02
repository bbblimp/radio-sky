import unittest
from pathlib import Path

import numpy as np

from experiments.gap import comparisons, study, summary
from experiments.gap_inputs import ARMS, envelopes
from experiments.gap_plot import render
from tests.findings import rows


class GapTransferTests(unittest.TestCase):
    def test_burst_location_and_normalisation(self):
        for name in ARMS:
            bright, burst = envelopes(name, np.arange(16))
            self.assertAlmostEqual((bright**2).mean(), 1)
            self.assertAlmostEqual((burst**2).mean(), 1)
            self.assertEqual(list(np.flatnonzero(burst)), [3, 4] if name == "early" else [7, 8])
            self.assertEqual(bool(np.any(bright*burst)), name == "steady")

    def test_tw_transfer_and_unique_controls(self):
        data = study()
        self.assertEqual([list(map(str, r)) for r in summary(data)], [list(r.values()) for r in rows("gap-summary")])
        gaps = data["both_gaps", "all", "mid", "all", "all"]
        self.assertEqual(gaps.counts()[:4], (864, 288, 0, 0))
        self.assertEqual(gaps.counts()[-4:], (0, 452, 452, 0))
        for name, n in (("central", 238), ("early", 214), ("steady", 189)):
            trial = data[name, "all", "mid", "all", "all"]
            self.assertEqual(trial.counts()[:4], (432, 144, 0, 0))
            self.assertEqual(trial.counts()[-3:], (n, n-130 if name == "steady" else n, 0))
        _, n, a, b = next(r for r in comparisons(data) if r[0] == "early all anchor midpoint vs active centre")
        self.assertEqual((n, len(b-a), len(a-b)), (432, 164, 0))
        self.assertEqual(len(rows("gap-reference")), 36)
        self.assertEqual(len(rows("anchor-gap-reference")), 36)

    def test_chart_and_denominators(self):
        a, b, counts = rows("spacing-scores"), rows("anchor-spacing-scores"), rows("gap-summary")
        self.assertEqual(render(a, b, counts), Path("results/gap-bursts.svg").read_text())
        next(r for r in counts if r["ratio"] == r["slice"] == "all" and r["arm"] == "steady")["controls"] = "432"
        with self.assertRaises(ValueError):
            render(a, b, counts)
