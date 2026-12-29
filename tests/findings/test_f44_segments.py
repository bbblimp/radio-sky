import unittest

import numpy as np

from experiments.interruption_analysis import MASKS, SHAPES, analyse, limit
from experiments.track_reference import keep, segment_offsets
from tests.findings import rows


class SegmentTests(unittest.TestCase):
    def test_segment_threshold_wrap_and_fallback(self):
        x = np.zeros((16, 65536))
        x[:4, -2] = 13
        x[4, 1] = 12
        offsets = segment_offsets(x, 1)
        np.testing.assert_equal(offsets[:4], -3)
        self.assertTrue(np.isnan(offsets[4:]).all())
        bins = np.array([-8, -3, 0, 5])
        mask = keep(bins, 0, "local5", local=offsets)
        np.testing.assert_equal(mask[0], [False, False, False, True])
        self.assertTrue(mask[4:].all())
        offsets[0] = np.nan
        np.testing.assert_equal(keep(bins, 0, "local5", local=offsets), keep(bins, 0, "track"))

    def test_noise_and_review_budgets(self):
        data = analyse()
        for m, count in zip(MASKS, (40, 43, 23, 23)):
            def extras(split, mode):
                return [data[split,s,"none",mode,m][3] for s in SHAPES]
            self.assertEqual(sum(extras("train", "frozen")), 14)
            self.assertEqual(sum(extras("test", "frozen")), count)
            self.assertEqual(sum(extras("test", "pooled")), 28)
            self.assertEqual(extras("test", "within"), [4]*7)
            for mode in ("frozen", "pooled"):
                self.assertFalse(any(data["test",s,"full",mode,m][4]["mid"][0] for s in SHAPES))
        self.assertEqual(limit([{"x_score": v} for v in (1,2,2,3)], "x", 2), 2)
        with self.assertRaises(ValueError):
            limit([{"x_score": ""}], "x", 0)

    def test_gpu_reference(self):
        reference = rows("interruption-reference")
        data = rows("interruption-scores")
        self.assertEqual(len(reference), 70)
        for r in reference:
            self.assertAlmostEqual(float(r["numpy"]), float(r["gpu"]), delta=.002)
            if r["stage"] == "fine":
                record = data[int(r["id"])]
                self.assertEqual(record[r["method"]+"_bin"], r["bin"])
                self.assertEqual(record[r["method"]+"_score"], r["gpu"])
