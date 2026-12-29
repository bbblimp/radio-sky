from itertools import product
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from experiments.check_dual import FORMAT, compare
from experiments.dual_search import BLOCKS, CONDITIONS, PG
from tests.findings import rows


class NumericalTests(unittest.TestCase):
    def test_reject_inconsistent_flags_and_count_shifted_peaks(self):
        output = np.zeros(BLOCKS, dtype=FORMAT)
        reference = output.copy()
        cuts = (10, 11, 14)
        with TemporaryDirectory() as folder:
            path = Path(folder)/"output.gpu"
            output["centres"][0, 1] = 1
            output.tofile(path)
            self.assertEqual(compare(path, reference, cuts), (0, 1, 0))
            output["flags"][0] = 4
            output.tofile(path)
            with self.assertRaises(ValueError):
                compare(path, reference, cuts)

    def test_same_decisions_on_every_batch(self):
        data = rows("dual-timings")
        self.assertEqual(len(data), 28)
        self.assertEqual({(r["source"], r["case"]) for r in data}, set(product(PG, CONDITIONS)))
        for r in data:
            self.assertEqual(int(r["blocks"]), 4096)
            for method in ("native", "gpu"):
                self.assertEqual(int(r[method+"_bin_changes"]), 0)
                self.assertEqual(int(r[method+"_flag_changes"]), 0)
                self.assertLess(float(r[method+"_max_error"]), float(r["min_margin"]))
            for field in ("numpy_ms", "one_ms", "six_ms", "gpu_ms"):
                self.assertTrue(0 < float(r[field]) < math.inf)
