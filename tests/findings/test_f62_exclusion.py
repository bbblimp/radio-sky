import unittest

from experiments.nearby import Comparison, PEAKS, Rule, study, summary
from tests.findings import rows


class PeakExclusionTests(unittest.TestCase):
    def test_exclusion_is_local_and_does_not_promote_the_backup(self):
        f, drift = PEAKS["FG03853"]
        r = dict(source="FG03853", primary_score=94, primary_bin=f, primary_rate=drift,
                 reach8_score=98, reach8_bin=f+100, reach8_rate=drift)
        rule = Rule(51, (55, 55), veto=True)
        self.assertEqual(rule.reports(r), ("reach8",))
        self.assertEqual(rule.reports(dict(r, primary_rate=drift+.02)), ("primary", "reach8"))
        self.assertEqual(rule.reports(dict(r, reach8_bin=f)), ())

    def test_common_exclusion_for_control_coincidence(self):
        trial = Comparison()
        trial.add("a", 0, [(True, True, True), (False, True, False)])
        trial.add("b", 0, [(True, True, False), (False, False, False)])
        self.assertEqual(trial.paired(), ({"b"}, set()))
        self.assertEqual(len(trial.controls), 1)
        with self.assertRaises(ValueError):
            trial.add("a", 1, [])

    def test_near_and_translated_on_the_same_signs(self):
        output = list(summary(study()))
        self.assertEqual([list(map(str, r)) for r in output],
                         [list(r.values()) for r in rows("nearby-summary")])
        for region, losses in (("peak", 164), ("translated", 0)):
            subset = [r for r in output if r[4:6] == (region, "all") and r[8] == "veto"]
            self.assertEqual(sum(r[9] for r in subset), 2592)
            self.assertEqual(sum(r[-1] for r in subset), losses)
            self.assertEqual(sum(r[-2] for r in subset), 0)
        self.assertEqual(len(rows("nearby-reference")), 48)
