import unittest

import numpy as np

from experiments import burst_time
from tests.findings import rows


class TimeTests(unittest.TestCase):
    def test_no_truth_and_ties(self):
        power = np.ones(16)
        self.assertEqual(burst_time.strongest(power), (1, 2))
        power[7:11] = 12
        self.assertEqual(burst_time.strongest(power), (9, 4))
        self.assertEqual(burst_time.strongest(power, (2,)), (8, 2))
        power[12] = np.nan
        with self.assertRaises(ValueError):
            burst_time.strongest(power)

    def test_joint_requires_track_and_time(self):
        data = burst_time.study()
        self.assertEqual([list(map(str, r)) for r in burst_time.summary(data)],
                         [list(r.values()) for r in rows("burst-time")])
        def total(method, label):
            return sum(len(data["TW", arm, width, method][label]) for arm in ("gap", "steady")
                       for width in (2, 4))
        self.assertEqual([total(m, "joint") for m in burst_time.TIMES], [18, 110, 116, 116])
        self.assertEqual(total("mid", "frequency"), 84)
        self.assertFalse(data["TW", "jump", 2, "window"]["joint"])
        self.assertEqual(len(rows("switch-powers")), 2040)
