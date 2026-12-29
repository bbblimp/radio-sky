import unittest
from experiments.field_scores import group_priority
from experiments.offsets import count_filter
from tests.findings import rows


class Selection(unittest.TestCase):
    def test_eighth_spike(self):
        hz = list(range(0, 90, 10)) + [333]
        kinds = [b"spike"]*len(hz)
        first = list(range(1, len(hz)+1))
        self.assertNotIn(10, count_filter(first, kinds))
        self.assertIn(10, count_filter(group_priority(first, hz, 0), kinds))

    def test_peak_limit_and_filter(self):
        for file, before, after in [("priority", 4, 3), ("priority8", 6, 4)]:
            group = [r for r in rows(file) if r["case"] == "target"]
            self.assertEqual([sum(int(r[k]) > 0 for r in group)
                              for k in ("first30", "matches", "filtered_grouped")], [0, before, after])
