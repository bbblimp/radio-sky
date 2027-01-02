import unittest

from experiments.nearby_inputs import PEAKS
from experiments.spacing import study, summary
from experiments.spacing_inputs import DISTANCES, KEYS, expected
from tests.findings import rows


class SpacingTests(unittest.TestCase):
    def test_backgrounds_sides_and_controls(self):
        self.assertTrue(PEAKS.keys().isdisjoint(KEYS))
        cases = expected()
        self.assertEqual(len(cases), 1920)
        controls = {(c.source, -1-c.placement, c.neighbour): c for c in cases if not c.span}
        self.assertEqual(len(controls), 128)
        for c in cases:
            if c.span:
                j, k = divmod(c.placement, len(DISTANCES))
                ref = controls[c.source, j, c.neighbour]
                self.assertEqual(c.rate, ref.bright_rate)
                self.assertAlmostEqual(c.centre-ref.centre, DISTANCES[k]*(1-2*(j % 2)))

    def test_wider_penalty_loses_resolved_targets(self):
        data = list(summary(study()))
        self.assertEqual([list(map(str, r)) for r in data], [list(r.values()) for r in rows("spacing-summary")])
        for distance, expected_hits in ((5, [0, 0, 0]), (8, [31, 0, 31]), (13, [33, 33, 33])):
            self.assertEqual([r[-3] for r in data if r[:5] == ("steady", "full", 16, distance, "all")],
                             expected_hits)
        self.assertEqual(len(rows("spacing-reference")), 48)
