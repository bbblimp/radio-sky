import unittest
from pathlib import Path

import numpy as np

from experiments.phase_plot import render
from experiments.phase_search import (GATES, LENGTH, METHODS, PHASE_CASES, ROTATIONS, SHIFTS,
                                      STARTS, checked, local_scores, report)
from experiments.pulse_blocks import harmonic
from tests.findings import rows


class PhaseTests(unittest.TestCase):
    def test_direct_windows_including_wrapped_phase(self):
        t = np.arange(LENGTH)/LENGTH
        centre = 1432.25
        signal = np.exp(2j*np.pi*(centre+SHIFTS[3])*t)*((t*ROTATIONS+.03125) % 1 < 1/GATES)
        coarse, fine = local_scores(signal[None, :], np.array([centre]))
        phase = np.floor(t*ROTATIONS % 1 * STARTS).astype(int)
        for j in (0, 3, 9, 26):
            z = signal*np.exp(-2j*np.pi*(centre+SHIFTS[j])*t)
            values = []
            for k in range(STARTS):
                mask = (phase-k) % STARTS < STARTS//GATES
                values.append(abs(z[mask].sum())**2/mask.sum())
            self.assertAlmostEqual(coarse[0, j], max(values[::4]), places=8)
            self.assertAlmostEqual(fine[0, j], max(values), places=8)
        self.assertEqual(fine.argmax(), 3)
        self.assertGreater(fine[0, 3], coarse[0, 3])

    def test_carrier_counts_and_losses(self):
        data = checked(rows("phase-scores"))
        saved = rows("phase-summary")
        self.assertEqual([list(r.values()) for r in saved],
                         [list(map(str, r)) for r in report(data, PHASE_CASES, METHODS)])
        d = {(r["case"], r["method"]): r for r in saved if (r["pair"], r["mode"]) == ("all", "equal")}
        self.assertEqual([int(d["pulse", m]["alerts"]) for m in METHODS], [6]*4)
        self.assertEqual([int(d["delayed", m]["exact"]) for m in METHODS], [133, 148, 135, 248])
        a, b = [int(d["delayed", m]["exact_mask"], 16) for m in ("joint", "both")]
        self.assertEqual(((b & ~a).bit_count(), (a & ~b).bit_count()), (154, 39))
        self.assertEqual(d["reset_on48", "both"]["exact"], "0")

    def test_clock_offset_transitions(self):
        raw, summary = rows("phase-scores"), rows("phase-summary")
        self.assertEqual(render(raw, summary), Path("results/clock-offsets.svg").read_text())
        truth, scores, bins = checked(raw)["test", "delayed"]
        cuts = {r["method"]: float(r["cut"]) for r in summary
                if (r["pair"], r["mode"], r["case"]) == ("all", "equal", "delayed")}
        live = scores > [cuts[m] for m in METHODS]
        correct = live & (abs(bins-truth) <= .5)
        offset = live & harmonic(bins, truth)
        self.assertEqual((offset[:, 0] & correct[:, 3]).sum(), 145)
        self.assertEqual((correct[:, 0] & offset[:, 3]).sum(), 39)
