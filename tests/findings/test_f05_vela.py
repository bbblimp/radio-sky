import unittest
import numpy as np
from experiments.dispersion import fit
from tests.findings import baseline, rows


class Vela(unittest.TestCase):
    def test_quarter_rotation(self):
        a, b = np.array(list(baseline("lags").values()))
        self.assertAlmostEqual(float(np.sqrt(np.mean((a-b)**2))), 0.148, places=3)
        for lag in (a, b):
            self.assertAlmostEqual(lag[0]/1024, 0.253, places=3)
            self.assertTrue(67 < fit(lag, np.arange(1348,1461,16), 0.089328/1024)[0] < 67.1)

    def test_axes_on_five_dates(self):
        table = rows("vela-axes")
        self.assertEqual(len(table), 5)
        for r in table:
            error = lambda k: abs(float(r[k])-float(r["native_dm"]))
            self.assertLess(error("candidate_dm"), error("chart_dm"))

    def test_mask_sensitivity(self):
        sample = rows("map-excess")
        self.assertEqual([r["archive"] for r in sample if r["best_edge_mhz"] != "1344"], ["78414"])
        self.assertTrue(all(r["best_edge_mhz"] == "1344" for r in sample if r["mask_bins"] == "256"))
