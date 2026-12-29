import unittest
from experiments.retention import diverse
from tests.findings import rows


class Crowding(unittest.TestCase):
    def test_close_pair_same_input_different_grouping(self):
        # First 30 reports at one frequency. Report 31 is the target.
        hz = [1012]*30 + [1052]
        self.assertNotIn(31, diverse(hz, width=100, base=0))
        self.assertIn(31, diverse(hz, width=10, base=0))

    def test_initial_injections(self):
        for name, n in (("retention", 5), ("reference-signs", 3), ("nearby", 3)):
            sample = rows(name)
            for case, found in [("target-30", n), ("both-30", 0), ("both-300000", n)]:
                trials = [r for r in sample if r["case"] == case]
                self.assertEqual(len(trials), n)
                self.assertEqual(sum(int(r["matches"]) > 0 for r in trials), found)

    def test_fresh_offsets(self):
        cases = [r for r in rows("offsets") if r["case"] == "both"]
        self.assertEqual([sum(int(r[k]) > 0 for r in cases)
                          for k in ("first30", "diverse100", "diverse10")], [0, 11, 16])
