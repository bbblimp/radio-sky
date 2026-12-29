import unittest

import numpy as np

from experiments.modulation import search as original
from experiments.persistence import models, signal
from tests.findings import rows


class ModelTests(unittest.TestCase):
    def test_fixed_matches_previous_search_and_wide_includes_it(self):
        rng = np.random.default_rng(23)
        x = rng.standard_normal((16, 256))+1j*rng.standard_normal((16, 256))
        plain, fixed, wide = models(x)
        power, bins = original(x)
        for j, block in enumerate((plain, fixed)):
            np.testing.assert_allclose(block.max(axis=1), power[:, j])
            np.testing.assert_array_equal(block.argmax(axis=1), bins[:, j])
        self.assertTrue(np.all(wide >= fixed))

    def test_common_and_offgrid_energy(self):
        for case in ("random", "triangle", "tone", "fm", "burst"):
            x = signal(case, np.array([110.4]), np.zeros((1, 4)), 3.25, 15.5, np.array([3]))
            self.assertAlmostEqual(float(np.sum(abs(x)**2)), 64)
            if case == "burst":
                self.assertEqual(np.count_nonzero(x), 256)

    def test_wider_bank_can_lose_a_known_signal(self):
        data = rows("persistence")
        for sample, expected in (("equal", (14, 201, 1184, 202)), ("frozen", (13, 186, 1143, 186))):
            def total(case, method):
                trial = [r for r in data if r["case"] == case and r["set"] == sample
                         and r["method"] == method]
                self.assertEqual(len({r["source"] for r in trial}), 14)
                return sum(int(r["positive_only"]) for r in trial)
            self.assertEqual(tuple(total(c, m) for c in ("both", "common")
                                   for m in ("fixed_sum", "wide_sum")), expected)
