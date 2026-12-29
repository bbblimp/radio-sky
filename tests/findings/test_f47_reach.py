import unittest

import numpy as np

from experiments.interruption_analysis import REACH, SHAPES, analyse, table
from experiments.track_reference import keep, segment_offsets
from tests.findings import rows


class ReachTests(unittest.TestCase):
    def test_measured_radius_is_separate_from_mask_width(self):
        x = np.zeros((16, 65536))
        x[:, -89] = 10
        x[:, -99] = 25
        narrow = segment_offsets(x, 1)
        strict = segment_offsets(x, 1, 96, 12)
        far = segment_offsets(x, 1, 96, 8)
        self.assertTrue(np.isnan(narrow).all() and np.isnan(strict).all())
        np.testing.assert_equal(far, -90)
        used = keep(np.array([-96, -95, -90, -85, -84, 0]), 0, "reach8", local=far)
        np.testing.assert_equal(used[0], [True, False, False, False, True, True])

    def test_calibration_transfer_and_burst_loss(self):
        data = analyse(REACH)
        self.assertEqual([list(r.values()) for r in rows("reach-summary")],
                         [list(map(str, r)) for r in table(data)])
        for m, total, extra, equal, burst in (("fit", 0, 34, 0, 0), ("local5", 0, 18, 0, 0),
                                               ("reach12", 167, 21, 169, 53),
                                               ("reach8", 198, 6, 198, 21)):
            def load(split, mode):
                return sum(data[split,s,"none",mode,m][3] for s in SHAPES)
            def hits(mode):
                return sum(len(data["test",s,"full",mode,m][4]["mid"][0]) for s in SHAPES)
            self.assertEqual(load("train", "frozen"), 14)
            self.assertEqual(load("test", "frozen"), extra)
            self.assertEqual(load("test", "pooled"), 22)
            self.assertEqual(hits("frozen"), total)
            self.assertEqual(hits("pooled"), equal)
            self.assertEqual(len(data["test","centre","centre","frozen",m][4]["mid"][0]), burst)

    def test_gpu_and_numpy_peaks(self):
        reference = rows("reach-reference")
        data = rows("reach-scores")
        self.assertEqual(len(data), 2193+51)
        self.assertEqual(len(reference), 84)
        for r in reference:
            self.assertAlmostEqual(float(r["numpy"]), float(r["gpu"]), delta=.002)
            if r["stage"] == "fine":
                peak = data[int(r["id"])]
                self.assertEqual(peak[r["method"]+"_score"], r["gpu"])
                self.assertEqual(peak[r["method"]+"_bin"], r["bin"])
                self.assertEqual(float(peak[r["method"]+"_rate"]), int(r["tick"])*.00125)
