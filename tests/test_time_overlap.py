import unittest

from experiments.time_overlap import Coverage, coverage


class TestCoverage(unittest.TestCase):
    def test_short_events(self):
        for duration in (13, 20):
            self.assertEqual(coverage(duration), Coverage(1, 1))

    def test_equal_length_exact_alignment_has_zero_probability(self):
        self.assertEqual(coverage(10, 10, 0), Coverage(0, 0.5))

    def test_long_event(self):
        self.assertEqual(coverage(40, 10, 2), Coverage(0, 0.25))

    def test_matches_direct_interval_intersections(self):
        # Independent enumeration at midpoint phases, including triple overlaps.
        window = 10
        n = 1000
        for overlap in (0, 2, 7):
            stride = window - overlap
            for duration in (1, 5, 9, 10, 11, 15, 25):
                with self.subTest(overlap=overlap, duration=duration):
                    best = []
                    for i in range(n):
                        start = (i + 0.5) * stride / n
                        end = start + duration
                        best.append(max(
                            min(end, left + window) - max(start, left)
                            for left in range(0, int(end) + 1, stride)
                        ))
                    expected = coverage(duration, window, overlap)
                    count = sum(b >= duration - 1e-10 for b in best)
                    self.assertAlmostEqual(count / n, expected.full, delta=1/n)
                    self.assertAlmostEqual(min(best) / duration, expected.worst_best,
                                           delta=stride / (n * duration))

    def test_invalid_inputs(self):
        for args in [(0,), (-1,), (1, 10, 10), (1, 10, -1), (float("nan"),),
                     (1, float("inf"), 0)]:
            with self.assertRaises(ValueError):
                coverage(*args)
