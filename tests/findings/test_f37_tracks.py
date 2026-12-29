import unittest

import numpy as np

from experiments.track_inputs import Trial
from experiments.track_reference import keep
from experiments.track_scores import METHODS, classify
from tests.findings import rows


class TrackTests(unittest.TestCase):
    def test_crossing_at_segment_boundary(self):
        bins = np.array([0, 3, 4, 80, 160, 161])
        self.assertEqual(keep(bins, .2, "fixed").sum(axis=0).tolist(), [0, 0, 0, 0, 0, 16])
        self.assertEqual(keep(bins, .2, "narrow").sum(axis=0).tolist(), [0, 0, 16, 16, 16, 16])
        self.assertEqual(keep(bins, .2, "sweep").sum(axis=0).tolist(), [0, 0, 0, 16, 16, 16])
        mask = keep(bins, .2, "track")
        self.assertEqual(np.flatnonzero(~mask[:, 0]).tolist(), [7, 8])
        np.testing.assert_array_equal(mask[::-1], keep(bins, -.2, "track"))
        np.testing.assert_array_equal(keep(bins, 0, "track"), keep(bins, 0, "narrow"))

    def test_shared_bin_requires_different_rates_and_no_control_match(self):
        t = Trial("test", 0, 256, "cross0", 35.1, .1, 35.1, -.1)
        bright, weak = (.1, 35, 80), (-.1, 35, 70)
        self.assertEqual(classify(t, [bright], []), (0, 0, 0))
        self.assertEqual(classify(t, [weak], []), (0, 1, 0))
        self.assertEqual(classify(t, [weak, bright], []), (0, 1, 1))
        self.assertEqual(classify(t, [bright, weak], [weak]), (1, 0, 0))

    def test_saved_checks(self):
        data = rows("track-scores")
        self.assertEqual(len(data), 2295+51)
        cut = float(rows("drift-cuts")[2]["cut"])
        for r in data:
            triggered = float(r["primary_score"]) > cut
            for m in METHODS[1:]:
                self.assertEqual(triggered, bool(r[m+"_score"]))
                self.assertEqual(int(r[m+"_reports"]), triggered + (float(r[m+"_score"] or 0) > cut))
        checks = [r for r in data if r["case"] == "noise"]
        self.assertEqual({r["placement"] for r in checks},
                         {r["id"] for r in rows("drift-noise")
                          if r["sample"] == "check" and float(r["fine"]) > cut})
        for m in METHODS[1:]:
            self.assertEqual(sum(int(r[m+"_reports"]) for r in checks), 53)
        reference = rows("track-reference")
        self.assertEqual(len(reference), 60)
        for r in reference:
            self.assertAlmostEqual(float(r["numpy"]), float(r["gpu"]), delta=.002)
            if r["stage"] == "fine":
                current = data[int(r["id"])]
                m = r["method"]
                self.assertEqual(r["bin"], current[m+"_bin"])
                self.assertEqual(int(r["tick"])*.00125, float(current[m+"_rate"]))
                self.assertEqual(r["gpu"], current[m+"_score"])

    def test_weak_and_joint_recovery(self):
        data = rows("track-scores")
        for case, n, weak, both in (
                ("replay-80", 60, [10, 10, 36, 33, 36], 35),
                ("replay-160", 60, [12, 12, 32, 32, 32], 31),
                ("replay-800", 60, [10, 32, 31, 32, 32], 30),
                ("cross0", 120, [21, 21, 21, 21, 52], 49),
                ("cross8", 120, [22, 22, 73, 22, 61], 58),
                ("cross32", 120, [24, 24, 72, 24, 59], 55),
                ("gap80", 120, [23, 23, 66, 52, 68], 64),
                ("parallel8", 120, [1, 1, 62, 56, 58], 55)):
            trial = [r for r in data if r["case"] == case and r["energy"] == "256"]
            self.assertEqual(len(trial), n)
            self.assertEqual([sum(int(r[m+"_positive"]) for r in trial) for m in METHODS], weak)
            self.assertEqual(sum(int(r["track_both"]) for r in trial), both)
            if case.startswith("cross"):
                self.assertTrue(all(r["crossing"] == "1" for r in trial))
            if case == "cross0":
                self.assertFalse(any(int(r[m+"_both"]) for m in METHODS[:-1] for r in trial))
