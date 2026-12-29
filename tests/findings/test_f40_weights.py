import unittest

import numpy as np

from experiments.parkes_headers import weights
from tests.findings import rows


class WeightTests(unittest.TestCase):
    def test_mask_in_one_subband_and_short_row(self):
        x = np.ones(2, dtype=[("TSUBINT", float), ("DAT_WTS", float, (3328,))])
        x["TSUBINT"] = [10., 9.]
        x["DAT_WTS"][1] = 0
        x["DAT_WTS"][0, :128] = 2
        self.assertEqual(weights(x), (26, 0, 1, 2, 0))
        x["DAT_WTS"][0, 127] = 0
        self.assertEqual(weights(x), (26, 1, 0, 2, 2))

    def test_header_sensitivity_and_weights(self):
        stats = rows("parkes-weights")
        self.assertEqual(len(stats), 11)
        self.assertEqual(sum(int(r["groups"]) for r in stats if r["alternate"] == "0"), 1014)
        for r in stats:
            self.assertEqual((r["cal_mthd"], r["rfi_mthd"]), ("NONE", "NONE"))
            self.assertEqual(int(r["nonuniform"]), 0)
            self.assertGreater(float(r["minimum"]), 0)
        dm = rows("parkes-dm")
        self.assertEqual(len(dm), 11*26)
        self.assertEqual(sum(int(r["n"]) for r in dm if r["alternate"] == "0"), 5460)
        self.assertTrue(all(r["gained"] == r["lost"] == r["shifted"] == "0"
                            and r["original"] == r["header"] for r in dm))
