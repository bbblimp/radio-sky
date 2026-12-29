import unittest

from experiments.refine_drift import hit
from tests.findings import rows


class RefineTests(unittest.TestCase):
    def test_identical_tolerances(self):
        self.assertTrue(hit(.07, 100.5, (.06, 100, 40)))
        self.assertFalse(hit(.07, 100.501, (.06, 100, 80)))
        self.assertFalse(hit(.07, 100, (.059, 100, 80)))

    def test_new_placements_and_higher_controls(self):
        data = rows("refine-drift")
        self.assertEqual(len(data), 52)
        new = [r for r in data if r["case"].startswith("new")]
        self.assertEqual(len(new), 32)
        for field, n in (("coarse_hit", 17), ("fine_hit", 31)):
            self.assertEqual(sum(int(r[field]) for r in new), n)
        for r in data:
            self.assertGreaterEqual(float(r["fine_score"]), float(r["coarse_score"]))
            if r["case"] == "original":
                self.assertNotEqual(r["coarse_bin"], r["fine_bin"])
                continue
            self.assertEqual((r["coarse_absent"], r["fine_absent"]), ("0", "0"))
            for key in ("coarse", "fine"):
                peak = float(r[key+"_rate"]), int(r[key+"_bin"]), float(r[key+"_score"])
                self.assertEqual(hit(float(r["truth_rate"]), float(r["truth_bin"]), peak),
                                 int(r[key+"_hit"]))
            self.assertLessEqual(int(r["coarse_hit"]), int(r["fine_hit"]))
            if r["case"] == "offgrid":
                self.assertEqual((r["coarse_hit"], r["fine_hit"]), ("0", "1"))
