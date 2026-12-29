import unittest
from experiments.revisits import remove_blocker, revisit
from tests.findings import rows


class RepeatVisits(unittest.TestCase):
    def test_blocker_removed(self):
        result = remove_blocker(rows("fields"))
        self.assertEqual(sum(result.values()), 4)
        self.assertEqual({k for k, v in result.items() if not v}, {"carrier","data_channel"})

    def test_persistent_blockage(self):
        self.assertEqual(revisit(12, 0.1, 1, 1, 1), (1, 0, 0))
        self.assertEqual(revisit(0, 0, 0, 1, 1), (1, 0, 0))

    def test_independent_visits(self):
        p0, p1, p2 = revisit(4, 0.2, 0, 0.5, 0.8)
        self.assertAlmostEqual(p0, 0.68**4)
        self.assertAlmostEqual(p1, 4*0.32*0.68**3)
        self.assertAlmostEqual(p0+p1+p2, 1)
