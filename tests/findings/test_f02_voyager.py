import unittest
from tests.findings import baseline


class VoyagerComparison(unittest.TestCase):
    def test_supplied_prefix(self):
        short, long = sorted(baseline("supplied").values(), key=lambda r: sum(r["counts"].values()))
        self.assertTrue(long["same_header_and_prefix"])
        self.assertEqual(sum(short["counts"].values()), short["zero"])
        self.assertEqual(sum(long["counts"].values())-long["zero"], 1058099)

    def test_client_replay(self):
        runs = baseline("replays")
        self.assertEqual(runs["standard"]["exact"], 30)
        self.assertEqual(runs["raised"]["exact"], 9977)
        self.assertEqual(runs["raised"]["changes"], {"peak_power": 15, "period": 8})
        self.assertEqual(runs["reference"]["count"], 22)
        self.assertEqual(set(runs["reference"]["changes"]), {"peak_power", "chisqr", "null_chisqr"})
