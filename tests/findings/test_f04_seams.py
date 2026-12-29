import unittest
from experiments.time_overlap import coverage
from tests.findings import rows


class Seams(unittest.TestCase):
    def test_coverage(self):
        self.assertEqual(coverage(13).full, 1)
        self.assertAlmostEqual(coverage(60).worst_best, 2/3)

    def test_equal_split_at_calibrated_thresholds(self):
        for name, key in (("seams", "recovery"), ("search-windows", "frequency")):
            r, = [r for r in rows(name) if r["duration_s"] == "60" and r["start_before_end_s"] == "40"]
            prefix = "single" if name == "seams" else "separate"
            self.assertGreater(float(r["joined_"+key])-float(r[prefix+"_"+key]), 0.20)
            self.assertLess(abs(float(r["joined_false"])-float(r[prefix+"_false"])), 0.001)
