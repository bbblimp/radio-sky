import unittest
from tests.findings import rows


class ClientTest(unittest.TestCase):
    def test_lab_matches_offline(self):
        sample = [r for r in rows("client-lab") if r["mode"] == "grouped"]
        self.assertEqual(len(sample), 40)
        for r in sample:
            self.assertEqual(int(r["exact_offline"]), 1)
            self.assertEqual(int(r["kept"]), min(30, int(r["examined"])))

    def test_fresh_challenge_and_failed_case(self):
        cases = rows("new-offsets")
        self.assertEqual([sum(int(r[k]) > 0 for r in cases) for k in
                          ("full", "first30", "grouped", "before_counts", "spread", "absent_spread")],
                         [36, 0, 30, 36, 35, 0])
        miss, = [r for r in cases if int(r["spread"]) == 0]
        self.assertEqual(int(miss["first_spike_rank"]), 11)
