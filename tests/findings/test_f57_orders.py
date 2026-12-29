import unittest

import numpy as np

from experiments.uncertain_scores import results
from experiments.uncertain_search import FINE, LENGTH, ORDERS, ROTATIONS, refined, soft


class DenseGateTests(unittest.TestCase):
    def test_every_phase_against_direct_transforms(self):
        rng = np.random.default_rng(57)
        x = np.exp(2j*np.pi*rng.random((1, LENGTH)))
        t = np.arange(LENGTH)/LENGTH
        p = refined(x, np.array([15.25]), 0, 128)
        for i, j in ((0,0), (1,1), (2,2), (7,1)):
            f = 15.25+ORDERS[i]*ROTATIONS+FINE[j]
            z = x[0]*np.exp(-2j*np.pi*f*t)
            expected = []
            for k in range(128):
                use = (t*ROTATIONS-k/128) % 1 < .125
                expected.append(abs(z[use].sum())**2/use.sum())
            np.testing.assert_allclose(p[0, i, j], expected, atol=1e-10)
            self.assertAlmostEqual(soft(p)[0, i, j], np.log(np.exp(expected).mean()))

    def test_stability_and_margin_failures(self):
        self.assertEqual(soft(np.array([[1000.,1000.]]))[0], 1000.)
        data = results()
        hits = [data["frozen","clock0",m,"joint"][2] for m in ("tied","dense","soft")]
        self.assertEqual([r["positive"].sum() for r in hits], [249,280,283])
        self.assertEqual([hits[-1][k].sum() for k in ("offset","minus1","plus1","high_alerts","high_positive")],
                         [97,53,41,19,15])
