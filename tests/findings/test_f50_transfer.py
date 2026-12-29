import unittest

import numpy as np

from experiments.inject import N, armour, unarmour
from experiments.older_inputs import canonical
from experiments.transfer import index, study, summary
from experiments.transfer_inputs import GAPS, RATIOS, SHAPES, SPANS, window
from tests.findings import rows


class TransferTests(unittest.TestCase):
    def test_declared_sample_limit_and_evaluation_manifest(self):
        raw = np.arange(N//4+7682, dtype=np.uint8)
        x = canonical(armour(raw), 7682)
        np.testing.assert_equal(unarmour(x)[:N//4], raw[:N//4])
        with self.assertRaises(ValueError):
            canonical(armour(raw), 2)
        data = rows("tw-sources")
        self.assertEqual([r["decision"] for r in data], ["use"]*6 + ["reference"])
        self.assertEqual(data[3]["unused_bytes"], "7682")
        self.assertEqual(data[-1]["symbols_sha256"],
                         "1b49c6df866da0887277edd70ff546a124cc2127f8a5b8fd0540907742ecfce8")
        combined = data + rows("fg-sources")
        self.assertEqual(len({r["symbols_sha256"] for r in combined}), len(combined))
        times = sorted(float(r["jd"]) for r in combined)
        self.assertGreater(min(np.diff(times))*86400, N/9765.625)

    def test_duration_and_energy(self):
        u = np.arange(-8, 8)/8
        for gate in GAPS:
            for n in SPANS:
                w = window(u, gate, n)
                start = 0 if gate == "start" else 8-n//2
                np.testing.assert_equal(np.flatnonzero(w), np.arange(start, start+n))
                self.assertAlmostEqual(np.mean(w**2), 1.)

    def test_frozen_transfer_and_load(self):
        data = study()
        self.assertEqual([list(r.values()) for r in rows("transfer-summary")],
                         [list(map(str, r)) for r in summary(data)])
        for ratio, n, load in zip(RATIOS, (152, 153, 143), (84, 3, 49)):
            def total(target, span, field):
                return sum(len(data[ratio, s, target, span, "mid", "shared"][field]) for s in SHAPES)
            self.assertEqual(total("full", 16, 4), n)
            self.assertEqual(total("none", 0, 2)+total("none", 0, 3), load)
        a, b = [data[16, "centre", "centre", 4, "mid", m][4] for m in ("reach8", "shared")]
        self.assertEqual((len(a), len(b), len(b-a), len(a-b)), (29, 35, 6, 0))
        self.assertEqual(len(data[16, "centre", "centre", 2, "mid", "shared"][4]), 12)
        with self.assertRaises(ValueError):
            index(rows("transfer-scores")[:-1])

    def test_gpu_offsets_and_peaks(self):
        reference = rows("transfer-reference")
        data = rows("transfer-scores")
        self.assertEqual((len(reference), len(data)), (36, 3222))
        for r in reference:
            self.assertAlmostEqual(float(r["numpy"]), float(r["gpu"]), delta=.002)
            if r["stage"] == "fine":
                saved = data[int(r["id"])]
                self.assertEqual(saved[r["method"]+"_score"], r["gpu"])
                self.assertEqual(saved[r["method"]+"_bin"], r["bin"])
                self.assertEqual(float(saved[r["method"]+"_rate"]), int(r["tick"])*.00125)
