import unittest

import numpy as np

from experiments.orders import separate
from experiments.third_scores import parse, results, summary
from experiments.third_visit import GRID, LENGTH, forecast, rank
from tests.findings import rows


class ThirdTests(unittest.TestCase):
    def test_blind_pair_and_wrap(self):
        self.assertEqual(forecast(LENGTH-2, 2), 4)
        rng = np.random.default_rng(64)
        p, q = rng.random((2, 5, 9, 3))
        a = np.arange(5.)
        d = np.array([8., 0., -6., 1., -8.])
        expected = separate(p, q, a, d)[:, :3]
        actual = rank(p, q, a, d, np.zeros((5, GRID)))
        for i in (0, 5, 10):
            np.testing.assert_allclose(actual[:, i:i+3], expected)

    def test_changing_only_the_third_observation(self):
        data = results()
        self.assertEqual([list(map(str, r)) for r in summary(data)], [list(r.values()) for r in rows("third-summary")])
        for case, n in (("moving", 168), ("reverse", 75), ("missing", 112)):
            self.assertEqual(data["frozen", case, "pair"][2]["pair"].sum(), 130)
            self.assertEqual(data["frozen", case, "predict"][2]["pair"].sum(), n)
        missing = data["frozen", "missing", "predict"][2]
        self.assertNotIn("triple_hit", missing)
        self.assertEqual(missing["false_support"].sum(), 1)
        for m in ("pair", "hold", "predict"):
            self.assertEqual(data["equal", "pulse", m][2]["alerts"].sum(), 4)

    def test_reject_an_unconstrained_prediction(self):
        data = rows("third-scores")
        data[-1]["predict_c"] = str((float(data[-1]["predict_c"])+1) % LENGTH)
        with self.assertRaises(ValueError):
            parse(data)
