import unittest
from types import SimpleNamespace

from experiments.overlap_scores import score
from tests.findings import rows


class OverlapTests(unittest.TestCase):
    def test_ambiguous_bins_excluded(self):
        source = SimpleNamespace(base=0, jd=0, rate=10000)
        def hit(fft):
            events = [(b"spike", {b"fft_len": fft, b"time": 0, b"detection_freq": 1008})]
            return score(source, events, 1000, 8, 1)[0]
        self.assertEqual(hit(2048), 0)
        self.assertEqual(hit(4096), 1)

    def test_cost_of_alternating(self):
        data = rows("overlap-scores")
        self.assertEqual(len(data), 15*4*2*4)
        self.assertFalse(any(int(r["absent"]) or int(r["absent_before"]) for r in data))
        for case, origin, expected in (("close", "0", [6, 14, 15]),
                                       ("close", "8.5", [0, 14, 15]),
                                       ("present", "0", [12, 12, 5]),
                                       ("present", "8.5", [13, 9, 6])):
            hits = []
            for method in ("spread", "overlap", "detail"):
                trial = [r for r in data if (r["case"], r["origin"], r["method"])
                         == (case, origin, method)]
                self.assertEqual(len({r["source"] for r in trial}), 15)
                hits.append({r["source"] for r in trial if int(r["positive_only"])})
            self.assertEqual(list(map(len, hits)), expected)
            if (case, origin) == ("present", "0"):
                self.assertEqual(len(hits[0] - hits[1]), 1)
