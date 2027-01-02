"""Check the decision memo against the existing F74 cases and timers."""

import unittest

from experiments import blind, pilot_budget
from experiments.switch import rules
from tests.findings import rows


class PilotBudgetTests(unittest.TestCase):
    def test_injection_gains_are_complementary(self):
        data = blind.study()

        def all_trials(policy, slots):
            return data["all", "all", "all", policy, slots]

        base, third = all_trials("original", 2), all_trials("original", 3)
        mask, both = all_trials("five", 2), all_trials("five", 3)
        self.assertEqual(third["joint"] & mask["joint"], base["joint"])
        self.assertEqual(third["joint"] | mask["joint"], both["joint"])
        self.assertEqual(len(third["joint"]-base["joint"]), 29)
        self.assertEqual(third["secondary_ctrl"], base["secondary_ctrl"])
        self.assertEqual([len(third[k]) for k in ("third_searches", "control_searches",
                                                 "third_reports", "third_ctrl")], [91, 45, 44, 0])
        added = set()
        for arm in ("parallel", "cross"):
            added |= data["all", arm, "all", "original", 3]["joint"]-base["joint"]
        self.assertEqual(added, third["joint"]-base["joint"])

    def test_unmodified_inputs_have_no_primary_trigger(self):
        values = pilot_budget.original_scores()
        self.assertEqual(len(values), 25)
        self.assertLess(max(values.values()), rules().primary)

    def test_measured_and_estimated_costs(self):
        log = rows("pilot-timing")
        base, saved, third = pilot_budget.costs(log)
        self.assertEqual((len(log), len(saved), len(third)), (672, 625, 136))
        self.assertAlmostEqual(100*sum(third)/sum(base), 5.81, places=2)
        self.assertAlmostEqual(100*sum(third)/(sum(base)-sum(saved)), 7.92, places=2)
        log[0]["third_ms"] = "1"
        with self.assertRaises(ValueError):
            pilot_budget.costs(log)
