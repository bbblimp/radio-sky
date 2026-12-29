import unittest

import numpy as np

from experiments.uncertain_inputs import BLOCKS, LENGTH, draws, injected
from experiments.uncertain_scores import locate, results
from experiments.uncertain_search import match


class MotionTests(unittest.TestCase):
    def test_match_against_exhaustive_search_including_wrap(self):
        rng = np.random.default_rng(56)
        a, b = rng.random((2, 8, 80))
        a[0, 0], b[0, -2] = 5, 5
        centre, shift = match(a, b)
        for j in range(len(a)):
            _, u, v = max((a[j,k]+b[j,(k+d) % 80], k, d)
                          for k in range(80) for d in range(-16,17,2))
            self.assertEqual((centre[j], shift[j]), (u/4, v/4))
        self.assertEqual(shift[0], -.5)

    def test_first_visit_unchanged_when_second_moves_or_disappears(self):
        x = np.zeros((BLOCKS, LENGTH), dtype=complex)
        a = injected(x, draws(3), 3, 0, "clock0")
        for case in ("move17", "move51", "once"):
            np.testing.assert_equal(injected(x, draws(3), 3, 0, case), a)
        np.testing.assert_equal(injected(x, draws(3), 3, 1, "once"),
                                injected(x, draws(3), 3, 1, "pulse0"))

    def test_pair_requires_both_frequencies(self):
        peak = np.array([[28], [20.], [24.]])
        self.assertTrue(locate(peak, 22, 20.)[0])
        self.assertFalse(locate(peak, 22, 20., 26.)[0])
        data = results()
        for name, first, joint in (("move17",253,253), ("move51",182,0), ("combined",234,234)):
            for point, n in (("first", first), ("joint", joint)):
                self.assertEqual(data["frozen",name,"both",point][2]["positive"].sum(), n)
        self.assertNotIn(("frozen", "once", "both", "joint"), data)
