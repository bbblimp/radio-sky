from pathlib import Path
import unittest

import numpy as np

from experiments.return_plot import render
from experiments.vela_returns import match
from tests.findings import rows


class ReturnTests(unittest.TestCase):
    def test_wrap_and_shifted_control(self):
        self.assertEqual(match(np.array([-511., 256., 5., 1.]), np.array([.8, .9, .9, .79]),
                               np.array([511., 0., 0., 0.])).tolist(), [True, False, False, False])

    def test_visits_and_figure(self):
        data = rows("vela-returns")
        self.assertEqual(Path("results/vela-returns.svg").read_text(), render(data))
        self.assertEqual(len(data), 512*5)
        self.assertFalse(any(int(r["shifted"]) for r in data))
        hit = []
        for day in sorted({r["date"] for r in data}):
            channels = [r for r in data if r["date"] == day and r["reference"] == "0"]
            self.assertEqual(len(channels), 511)
            self.assertTrue(all(r["rows"] == r["available"] for r in channels))
            hit.append({r["mhz"] for r in channels if 2*int(r["matched"]) > int(r["rows"])})
        self.assertEqual(list(map(len, hit)), [498, 498, 500, 351, 486])
        self.assertEqual(len(set.union(*hit)-hit[0]), 8)
        self.assertEqual(len(set.intersection(*hit)), 345)
