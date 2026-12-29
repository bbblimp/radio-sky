import unittest

from experiments.burst_masks import audit
from experiments.interruption_analysis import REACH, SHAPES, analyse
from experiments.shared_slot import POLICIES, select, study, summary
from tests.findings import rows


class SharedSlotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cuts, cls.data = study()

    def test_priority_and_strict_cuts(self):
        cuts = (49, 78)
        row = {"reach8_score": 50, "reach12_score": 90}
        self.assertEqual(select(row, cuts), "reach8")
        row["reach8_score"] = 49
        self.assertEqual(select(row, cuts), "reach12")
        row["reach12_score"] = 78
        self.assertIsNone(select(row, cuts))
        self.assertIsNone(select({"reach8_score": "", "reach12_score": ""}, cuts))

    def test_split_budget_and_replay(self):
        reference = analyse(REACH)
        for (split, shape, target, policy), (counts, hits, absent, active) in self.data.items():
            n, primary, first, second = counts
            self.assertLessEqual(first + second, primary)
            if split == "PG" and policy != "shared":
                total, _, triggered, extra, points = reference["test", shape, target, "frozen", policy]
                self.assertEqual((n, primary, first + second), (total, triggered, extra))
                if target != "none":
                    self.assertEqual((hits, len(absent)), points["mid"])
                if target == "start":
                    self.assertEqual(active, points["active"][0])
        for policy, expected in zip(POLICIES, ((14, 0), (0, 14), (7, 7))):
            counts = [self.data["train", s, "none", policy][0] for s in SHAPES]
            self.assertEqual(tuple(map(sum, zip(*counts))), (280, 280, *expected))
        self.assertEqual(self.data["noise", "none", "none", "shared"][0], (51, 51, 4, 0))

    def test_new_placements_and_control_cost(self):
        saved = [list(r.values()) for r in rows("shared-slot")]
        self.assertEqual(saved, [["" if x is None else str(x) for x in r]
                                 for r in summary(self.cuts, self.data)])
        for split, n, extras, full, bursts in (
                ("FG", 40, (27, 14, 24), (99, 77, 100), (20, 30, 28)),
                ("PG", 64, (6, 21, 13), (198, 167, 198), (21, 53, 44))):
            sets = []
            for i, m in enumerate(POLICIES):
                controls = [self.data[split, s, "none", m][0] for s in SHAPES]
                self.assertEqual(sum(c[0] for c in controls), 7*n)
                self.assertEqual(sum(c[2]+c[3] for c in controls), extras[i])
                hits = {(s, k) for s in SHAPES for k in self.data[split, s, "full", m][1]}
                sets.append(hits)
                self.assertEqual(len(hits), full[i])
                self.assertEqual(len(self.data[split, "centre", "centre", m][1]), bursts[i])
            self.assertLessEqual(sets[0], sets[2])
        before, after = [self.data["FG", "centre", "centre", m][1] for m in ("reach12", "shared")]
        self.assertEqual((len(after-before), len(before-after)), (4, 6))

    def test_burst_masks_at_the_same_peak(self):
        audit_rows = list(audit())
        self.assertEqual([list(r.values()) for r in rows("burst-masks")],
                         [list(map(str, r)) for r in audit_rows])
        for split, expected in (("PG", (33, 26)), ("FG", (14, 11))):
            for gate, lost in zip(("centre", "start"), expected):
                counts = [n for s, g, result, removed, n in audit_rows
                          if (s, g, result) == (split, gate, "lost")]
                self.assertEqual((counts[0], sum(counts)), (0, lost))
