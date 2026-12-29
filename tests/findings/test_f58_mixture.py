import unittest

from experiments.mixture import calibrate, cuts, study, summary, training
from experiments.mixture_inputs import SHAPES, TEST_RATIOS
from tests.findings import rows


class MixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controls, cls.rules, cls.data = study()

    def test_training_only_and_measurable_thresholds(self):
        self.assertEqual(len(self.controls), 840)
        wrong = dict(self.controls[0], source="TW1")
        with self.assertRaises(ValueError):
            calibrate([wrong, *self.controls[1:]])
        table = list(cuts(self.controls, self.rules))
        self.assertEqual([list(r.values()) for r in rows("mixture-cuts")], [list(map(str, r)) for r in table])
        self.assertEqual([r[-3:] for r in table[1:]], [(840,21,21)]+[(280,7,7)]*3)
        rule = self.rules["conditional"]
        self.assertEqual(rule.group({"primary_score": rule.boundaries[0]}), 1)
        for data in self.data.values():
            self.assertFalse(training() & {k[0] for k in data[0]})

    def test_workload_and_burst_loss(self):
        self.assertEqual([list(r.values()) for r in rows("mixture-summary")],
                         [list(map(str, r)) for r in summary(self.data)])
        for name, extras, positive in (("original", [114,68,35,43,63], [99,105,106,103,104]),
                                       ("pooled", [29,8,1,0,17], [62,64,60,59,62]),
                                       ("conditional", [18,23,4,31,41], [51,61,62,86,104])):
            for r, cost, n in zip(TEST_RATIOS, extras, positive):
                ctrl = [self.data[r,s,"none",0,"mid",name] for s in SHAPES]
                self.assertEqual(sum(len(z[2] | z[3]) for z in ctrl), cost)
                self.assertEqual(sum(len(self.data[r,s,"full",16,"mid",name][4]) for s in SHAPES), n)
        self.assertEqual([len(self.data[16,"centre","centre",2,"mid",m][4]) for m in self.rules], [11,0,14])

    def test_gpu_and_independent_reference(self):
        raw, reference = rows("mixture-scores"), rows("mixture-reference")
        self.assertEqual((len(raw), len(reference)), (4650, 90))
        self.assertEqual(len({r["source"] for r in reference}), 15)
        for r in reference:
            self.assertAlmostEqual(float(r["gpu"]), float(r["numpy"]), delta=.002)
            if r["stage"] == "fine":
                v = raw[int(r["id"])]
                self.assertEqual(v[r["method"]+"_score"], r["gpu"])
                self.assertEqual(v[r["method"]+"_bin"], r["bin"])
                self.assertEqual(float(v[r["method"]+"_rate"]), .00125*int(r["tick"]))
