import unittest

import numpy as np

from experiments.pulse_blocks import GATES, ROTATIONS, gated, harmonic, signals
from tests.findings import rows


class PulseClockTests(unittest.TestCase):
    def test_energy_is_fixed_even_with_missing_pulses(self):
        x = np.zeros((6, 8192), dtype=complex)
        bank = {name: wave for name, _, wave in signals(x, np.random.default_rng(46))}
        for case in ("continuous", "aligned", "opposite", "missing", "reset"):
            energy = np.sum(abs(bank[case]-bank["pulse"])**2, axis=1)
            np.testing.assert_allclose(energy, 48.)
        np.testing.assert_array_equal(bank["opposite"][bank["pulse"] != 0], bank["pulse"][bank["pulse"] != 0])

    def test_unknown_phase_and_harmonic_offsets(self):
        t = np.arange(8192)/8192
        active = ((t*ROTATIONS % 1)*GATES).astype(int) == 5
        p = gated((np.exp(2j*np.pi*785*t)*active)[None, :], ROTATIONS)
        self.assertEqual(p.index[0], 785)
        self.assertAlmostEqual(p.score[0], active.sum())
        offsets = ROTATIONS*np.array([-5, -1, 0, 2, 4, 5])
        np.testing.assert_array_equal(harmonic(offsets, 0), [False, True, False, True, True, False])

    def test_aligned_targets_and_wrong_clock(self):
        data = [r for r in rows("pulse-blocks") if r["split"] == "test" and r["mode"] == "equal"]
        def count(case, k):
            return [sum(int(r[k]) for r in data if r["case"] == case and r["method"] == m)
                    for m in ("whole", "clock", "wrong", "combined")]
        self.assertEqual(count("pulse", "alerts"), [20]*4)
        self.assertEqual(count("aligned", "positive"), [1, 45, 0, 39])
        self.assertEqual(count("opposite", "positive"), [8, 224, 0, 220])
        self.assertEqual(count("reset", "positive"), [0]*4)
        self.assertEqual(count("continuous", "positive"), [1091, 10, 13, 1084])
