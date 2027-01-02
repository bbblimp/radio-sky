import unittest

import numpy as np

from experiments import switch
from experiments.switch_inputs import cycles, envelope
from tests.findings import rows


class SwitchTests(unittest.TestCase):
    def test_frequency_paths_and_normalisation(self):
        t = np.arange(-3, 4)
        for name, slopes in (("jump", [0, 1, 1, 1, 1, 0]),
                             ("hops", [0, 1, 1, -1, -1, 0]),
                             ("slope", [0, .25, .75, .75, .25, 0])):
            np.testing.assert_equal(np.diff(cycles(t, name)), slopes)
        for width in (1, 2, 3, 4):
            self.assertAlmostEqual((envelope(np.arange(-8, 8), width)**2).mean(), 1.)

    def test_gap_gain_and_jump_loss(self):
        table = switch.study()
        self.assertEqual([list(map(str, r)) for r in switch.summary(table)],
                         [list(r.values()) for r in rows("switch-summary")])
        jump, associated = table["TW", "jump", 2, "active"]
        self.assertEqual(jump.counts()[-4:], (28, 0, 0, 28))
        self.assertEqual(associated, [0, 48])
        gap, _ = table["TW", "gap", 2, "active"]
        self.assertEqual(gap.counts()[-4:], (0, 24, 24, 0))
        for name in ("switch-reference", "anchor-switch-reference"):
            checks = rows(name)
            self.assertEqual(len(checks), 42)
            self.assertTrue(all(abs(float(r["numpy"])-float(r["gpu"])) <= .002 for r in checks))
