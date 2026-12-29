import unittest

import numpy as np

from experiments.pulse_blocks import gated
from experiments.visit_scores import parse, report
from experiments.visit_search import LENGTH, ROTATIONS, peak, spectra
from tests.findings import rows


class RepeatClockTests(unittest.TestCase):
    def test_agreement_with_single_visit(self):
        rng = np.random.default_rng(51)
        x = rng.normal(size=(2, LENGTH))+1j*rng.normal(size=(2, LENGTH))
        old = gated(x, ROTATIONS, 4)
        score, index = peak(spectra(x, ROTATIONS)[0])
        np.testing.assert_equal(index, old.index)
        np.testing.assert_allclose(score, old.score, rtol=1e-12)

    def test_matched_blocks_and_disappearance(self):
        raw = rows("visit-scores")
        saved = rows("visit-summary")
        self.assertEqual([list(r.values()) for r in saved],
                         [list(map(str, r)) for r in report(parse(raw))])
        raw[0]["truth"] = "0"
        with self.assertRaises(ValueError):
            parse(raw)
        d = {(r["case"], r["method"]): r for r in saved if r["mode"] == "frozen" and r["pair"] == "all"}
        for case, expected in (("delayed", [80, 127, 158, 0]), ("once", [80, 79, 73, 0])):
            self.assertEqual([int(d[case, m]["exact"]) for m in ("first","louder","joint","wrong")],
                             expected)
        self.assertEqual(d["delayed", "joint"]["harmonic"], "207")
        self.assertEqual(d["continuous", "whole"]["exact"], "384")
