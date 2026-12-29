import unittest

import numpy as np

from experiments.changing_signals import pair, waveform
from tests.findings import rows


class ChangingTests(unittest.TestCase):
    def test_range_and_no_wrap(self):
        a, b = np.zeros((2, 2, 16))
        a[0, 3], b[0, 7] = 12, 11
        a[1, 0], b[1, -1] = 12, 11
        np.testing.assert_equal(pair(a, b, "bounded")[0], [23, 12])
        np.testing.assert_equal(pair(a, b, "free")[0], [23, 23])
        np.testing.assert_equal(pair(a, b, "fixed")[0], [12, 12])

    def test_energy_and_common_phase_until_change(self):
        params = np.array([104]), np.array([-1]), np.array([[.7, .4]])
        steady, _ = waveform("fm", *params)
        switch, end = waveform("both", *params)
        self.assertEqual(end[0], 100)
        np.testing.assert_array_equal(steady[:, :1025], switch[:, :1025])
        self.assertAlmostEqual((abs(switch)**2).sum(), 64)

    def test_tradeoffs(self):
        d = rows("changes")
        self.assertEqual(len(d), 1770)
        for name, expected in (("fm", [1340, 656, 193]), ("both", [0, 679, 200]),
                               ("far", [0, 0, 214])):
            self.assertEqual([sum(int(r["positive_only"]) for r in d if r["sample"] == "equal"
                                  and r["case"] == name and r["bank"] == "wide" and r["method"] == m)
                              for m in ("fixed", "bounded", "free")], expected)
