import unittest

from experiments.interruption_analysis import HALF, WIDTH, analyse, matches


class BurstGapTests(unittest.TestCase):
    def test_reference_time_and_rate_both_matter(self):
        target = {"centre": 1000.44, "rate": 0.}
        peak = {"m_score": 60, "m_bin": 1001, "m_rate": .002}
        self.assertFalse(matches(peak, target, "m", 50, 0))
        self.assertTrue(matches(peak, target, "m", 50, -.75*HALF))
        bad = dict(peak, m_bin=1004, m_rate=3.56*WIDTH/(.75*HALF))
        self.assertFalse(matches(bad, target, "m", 50, -.75*HALF))

    def test_timed_bursts(self):
        data = analyse()
        def get(gap, burst, point="mid"):
            return data["test",gap,burst,"original","local5"][4][point][0]
        before, after = get("start", "centre"), get("centre", "centre")
        self.assertEqual((len(before), len(after), len(after-before), len(before-after)), (16,77,63,2))
        self.assertEqual(len(get("start", "start")), 53)
        self.assertEqual(len(get("start", "start", "active")), 78)
        self.assertEqual(len(get("centre", "start", "active")), 77)
