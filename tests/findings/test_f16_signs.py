import unittest

import numpy as np

from experiments.fg_modulation import quantise, score
from experiments.fg_summary import modulation_summary
from experiments.modulation import TIME
from tests.findings import rows


class SignBlocks(unittest.TestCase):
    def test_only_sign_survives(self):
        x = np.exp(2j*np.pi*3*TIME)
        np.testing.assert_array_equal(quantise(x), quantise(x * np.linspace(.02, 4, len(x))))
        np.testing.assert_allclose(abs(quantise(x)), 1.)

    def test_half_bin(self):
        x = np.exp(2j*np.pi*104.5*TIME)[None, :]
        power, frequency = score(x)
        self.assertEqual(frequency[0, 2], 104.5)
        self.assertGreater(power[0, 2], power[0, 0])

    def test_evaluation_split_and_date_check(self):
        records, sources = rows("fg-modulation"), rows("fg-sources")
        summaries = list(modulation_summary(records, sources))
        for r, expected in zip(summaries, rows("fg-modulation-summary")):
            self.assertEqual({k: str(v) for k, v in r.items()}, {k: v for k, v in expected.items() if v})
        self.assertEqual(len(summaries), 21)
        table = {(r["case"], r["method"]): r for r in summaries}
        self.assertEqual(table["fm", "expanded"]["better_streams"], 10)
        self.assertGreater(table["fm", "expanded"]["drop_date_low_pp"], 14)
        self.assertLess(table["tone", "expanded"]["drop_date_high_pp"], -21)
        self.assertEqual(table["common", "expanded"]["both"], 2)
        with self.assertRaises(ValueError):
            list(modulation_summary(records[:-1], sources))
