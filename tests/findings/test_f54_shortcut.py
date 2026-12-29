import unittest

from experiments.shortcut import branch, times, verify
from tests.findings import rows


class ShortcutTests(unittest.TestCase):
    def test_fallback_and_threshold_order(self):
        row = dict(primary_score=90, reach8_score=49, reach12_score=49, active8=7, active12=3)
        self.assertEqual(branch(row, (49, 78), 51), "redundant")
        row["active8"] = 15
        self.assertEqual(branch(row, (49, 78), 51), "declined")
        row["reach12_score"] = 80
        self.assertEqual(branch(row, (49, 78), 51), "accepted12")
        row["reach8_score"] = 50
        self.assertEqual(branch(row, (49, 78), 51), "accepted8")
        row["reach8_score"] = 49
        with self.assertRaises(ValueError):
            branch(row, (49, 40), 51)

    def test_full_gpu_replay(self):
        records = rows("shortcut")
        verify(records)
        self.assertEqual([list(r.values()) for r in rows("shortcut-summary")],
                         [list(map(str, r)) for r in times(records)])
        self.assertEqual({r[0]: r[1] for r in times(records)},
                         dict(quiet=36, accepted8=1106, redundant=921, accepted12=238,
                              declined=921, triggered=3186, all=3222))
        records[2]["primary_bin"] = "-1"
        with self.assertRaises(ValueError):
            verify(records)
