import unittest

import numpy as np

from experiments import phase_search
from experiments.uncertain_inputs import offsets
from experiments.uncertain_scores import parse, results, summary
from experiments.uncertain_search import LENGTH, search
from tests.findings import rows


class UncertainClockTests(unittest.TestCase):
    def test_nominal_reproduces_f53(self):
        rng = np.random.default_rng(550)
        x, y = np.exp(2j*np.pi*rng.random((2, 3, LENGTH)))
        original = phase_search.search(x, y)
        new = search(x, y)
        np.testing.assert_allclose(new["tied"][:, :2], original[:, -2:], rtol=1e-10)
        np.testing.assert_equal(new["tied"][:, 1], new["tied"][:, 2])
        self.assertTrue((new["bank"][:, 0] >= new["tied"][:, 0]).all())

    def test_paired_clock_signs_and_validation(self):
        cycles, change = offsets("combined")
        self.assertEqual(set(zip(cycles, change)), {(-3,-17),(-3,17),(3,-17),(3,17)})
        raw = rows("uncertain-scores")
        raw[1]["cycles32"] = "1"
        with self.assertRaises(ValueError):
            parse(raw)

    def test_transfer_and_clock_recovery(self):
        data = results()
        self.assertEqual([list(r.values()) for r in rows("uncertain-summary")],
                         [list(map(str, r)) for r in summary(data)])
        a, b = [data["frozen", "clock4", m, "joint"][2] for m in ("tied", "bank")]
        self.assertEqual((a["positive"].sum(), b["positive"].sum(), b["clock_near"].sum()), (138,259,240))
        self.assertEqual((a["positive"] & ~b["positive"]).sum(), 43)
        self.assertEqual(data["frozen", "clock8", "bank", "joint"][2]["clock_near"].sum(), 0)
        for key, (_, live, _) in data.items():
            if key[0] == "equal" and key[1].startswith("pulse"):
                self.assertEqual(live.sum(), 6)
