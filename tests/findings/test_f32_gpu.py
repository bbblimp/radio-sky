from itertools import product
import unittest

from experiments.refinement_scores import check
from tests.findings import rows


class RefinedTests(unittest.TestCase):
    def test_reject_invalid_local_search(self):
        example = dict(coarse_score=37, fine_score=38, coarse_tick=0, fine_tick=16,
                       coarse_bin=1200, fine_bin=1201)
        check(example)
        for change in (dict(fine_tick=17), dict(coarse_tick=2), dict(fine_score=36),
                       dict(fine_score=float("nan")), dict(fine_bin=-1)):
            with self.assertRaises(ValueError):
                check(dict(example, **change))

    def test_both_stages_match_reference(self):
        reference = {(r["source"], r["case"]): r for r in rows("refine-drift")}
        data = rows("refinement-parity")
        self.assertEqual(len(data), 104)
        self.assertEqual({((r["source"], r["case"]), r["method"]) for r in data},
                         set(product(reference, ("cpu", "gpu"))))
        for r in data:
            old = reference[r["source"], r["case"]]
            self.assertGreater(float(r["ms"]), 0)
            for stage in ("coarse_", "fine_"):
                for metric in ("rate", "hit", "bin"):
                    self.assertEqual(old[stage+metric], r[stage+metric])
                    self.assertEqual(r[stage+metric+"_change"], "0")
                self.assertAlmostEqual(float(r[stage+"score"]), float(old[stage+"score"]), delta=.0002)
