from collections import Counter
import unittest

from experiments.refinement_scores import alarm_table, limits
from tests.findings import rows


class ThresholdTests(unittest.TestCase):
    def test_frozen_thresholds_and_transfer(self):
        data = rows("drift-noise")
        self.assertEqual(len(data), 8192)
        self.assertEqual(len({(r["sample"], r["id"]) for r in data}), len(data))
        alarms = list(alarm_table(data))
        self.assertEqual([r[5] for r in alarms], [41, 146, 41, 40, 130, 51])
        self.assertEqual([list(map(str, r)) for r in alarms], [list(r.values()) for r in rows("drift-cuts")])
        for r in alarms[3:]:
            self.assertLess(r[7], r[6])
            self.assertGreater(r[8], r[6])

    def test_paired_workunits(self):
        cut = limits([r for r in rows("drift-noise") if r["sample"] == "train"])
        data = rows("drift-fg")
        self.assertEqual(len(data), 510)
        for r in data:
            for m in ("coarse", "fine"):
                self.assertEqual(int(r[m+"_alert"]), float(r[m+"_score"]) > cut[m])
        for case, expected in (("64", (12, 20, 8, 0)), ("128", (35, 62, 28, 1)),
                               ("512", (67, 115, 50, 2)), ("crowded", (0, 0, 0, 0))):
            pairs = Counter((int(r["coarse_positive"]), int(r["fine_positive"]))
                            for r in data if r["case"] == case)
            self.assertEqual(sum(pairs.values()), 120)
            self.assertEqual((pairs[1,1]+pairs[1,0], pairs[1,1]+pairs[0,1], pairs[0,1], pairs[1,0]),
                             expected)
