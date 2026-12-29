import unittest
from pathlib import Path

import numpy as np

from experiments.order_scores import parse, results, summary
from experiments.orders import ORDERS, ROTATIONS, separate, winner
from experiments.uncertain_plot import render
from tests.findings import rows


class IndependentOrderTests(unittest.TestCase):
    def test_equal_workload_chart(self):
        clocks, shifts = rows("uncertain-summary"), rows("order-summary")
        self.assertEqual(render(clocks, shifts), Path("results/clock-motion.svg").read_text())
        next(r for r in shifts if (r["case"], r["mode"], r["pair"], r["method"]) ==
             ("pulse", "equal", "all", "average"))["alerts"] = "7"
        with self.assertRaises(ValueError):
            render(clocks, shifts)

    def test_one_visit_one_clock_away(self):
        left, right = np.zeros((2, 1, len(ORDERS), 3))
        left[0, 0, 0] = right[0, 2, 0] = 10
        centre = np.array([2000.])
        step = np.array([-3.])
        common = winner(left, right, centre, step, 0, True, 8)
        independent = separate(left, right, centre, step)
        self.assertEqual(common[0, 0], 10)
        np.testing.assert_allclose(independent, [[20, 2000, 1997+ROTATIONS, 1]])
        # The same two orders would exceed the bound if the initial displacement were positive.
        self.assertEqual(separate(left, right, centre, -step)[0, 0], 10)

    def test_matched_report_budget_and_motion(self):
        data = results()
        self.assertEqual([list(r.values()) for r in rows("order-summary")],
                         [list(map(str, r)) for r in summary(data)])
        for case, counts in (("small",[246,148,168,199]), ("large",[0,121,163,197]),
                             ("uniform",[121,142,171,203]), ("outside",[0]*4)):
            for m, n in zip(("four","eight","separate","average"),counts):
                self.assertEqual(data["equal","pulse",m][1].sum(), 6)
                self.assertEqual(data["equal",case,m][2]["joint"].sum(), n)
        self.assertEqual(data["frozen","outside","average"][2]["one_offset"].sum(), 340)
        raw = rows("order-scores")
        raw[2]["change"] = "1"
        with self.assertRaises(ValueError):
            parse(raw)
