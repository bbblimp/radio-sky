import unittest

from experiments.drift_filter import flagged
from tests.findings import rows


class FilterTests(unittest.TestCase):
    def test_boundaries_and_types(self):
        for drift in (-.085, .085, 0):
            r = {b"fft_len": 65536, b"chirp_rate": drift}
            self.assertTrue(flagged(b"spike", r))
            self.assertTrue(flagged(b"gaussian", r))
            self.assertFalse(flagged(b"pulse", r))
        self.assertFalse(flagged(b"spike", {b"fft_len": 32768, b"chirp_rate": 0}))
        for rate in (-.086, .086, .087):
            self.assertFalse(flagged(b"spike", {b"fft_len": 65536, b"chirp_rate": rate}))

    def test_removed_reports_and_surviving_targets(self):
        data = rows("drift-filter")
        self.assertEqual(len(data), 108)
        full = [r for r in data if r["method"] == "full"]
        self.assertEqual(sum(int(r["matches"]) for r in full), 28547)
        self.assertEqual(sum(int(r["remaining"]) for r in full), 15857)
        self.assertEqual(sum(int(r["after_positive"]) for r in full), 27)
        for r in data:
            self.assertEqual(r["before_positive"], r["after_positive"])
            self.assertEqual(int(r["absent"]), 0)
            if r["method"] != "full":
                self.assertEqual(r["matches"], r["remaining"])
