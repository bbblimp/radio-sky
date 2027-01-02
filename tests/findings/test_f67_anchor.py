import unittest

import numpy as np

from experiments import anchor, anchor_trace
from experiments.track_reference import anchor_offsets
from tests.findings import rows


class AnchorTests(unittest.TestCase):
    def test_ten_strong_segments_are_required(self):
        x = np.array([0.] * 9+[1, 2, 3, -2, -3, np.nan, 16])
        support = x.copy()
        support[9] = np.nan
        np.testing.assert_equal(anchor_offsets(x, support), x)
        np.testing.assert_equal(anchor_offsets(x, x),
                                np.array([0.] * 9+[1, 2, np.nan, -2, np.nan, np.nan, np.nan]))

    def test_where_the_mask_went(self):
        observed = list(anchor_trace.summary(rows("anchor-trace")))
        self.assertEqual([list(map(str, r)) for r in observed],
                         [list(r.values()) for r in rows("anchor-trace-summary")])
        self.assertIn(("gap", "active8", 896, 896, 0, 896), observed)
        self.assertIn(("gap", "anchor8", 896, 1, 0, 1), observed)
        self.assertEqual(len(rows("anchor-reference")), 48)

    def test_changed_masks_and_fixed_cuts(self):
        result = list(anchor.summary(anchor.study()))
        self.assertEqual([list(map(str, r)) for r in result], [list(r.values()) for r in rows("anchor-summary")])
        gap = next(r for r in result if r[:7] == ("spacing", "gap", "centre", 2, "all", "all", "fixed"))
        self.assertEqual(gap[9:13], (448, 64, 0, 0))
        self.assertEqual(gap[18:22], (0, 297, 297, 0))
        original = rows("spacing-scores")[0]
        with self.assertRaises(ValueError):
            anchor.validate([original], [dict(original, primary_rate="0.0")])
