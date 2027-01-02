import unittest

from experiments import third_slot
from experiments.nearby import Rule
from tests.findings import rows


class ThirdSlotTests(unittest.TestCase):
    def test_strict_trigger_uses_selected_report(self):
        rule = Rule(50, (70, 80))
        r = dict(primary_score=220, reach8_score=200, reach12_score=400)
        self.assertIsNone(third_slot.trigger(r, rule))
        self.assertEqual(third_slot.trigger(dict(r, reach8_score=201), rule), "reach8")
        self.assertEqual(third_slot.trigger(dict(r, reach8_score=70), rule), "reach12")
        self.assertIsNone(third_slot.trigger(dict(r, primary_score=200, reach8_score=201), rule))

    def test_more_reports_can_also_cost_review(self):
        data = third_slot.study()
        self.assertEqual([list(map(str, r)) for r in third_slot.summary(data)],
                         [list(r.values()) for r in rows("third-slot-summary")])
        trials = [data["TW", m, s, "active"][0].counts() for m in ("parallel", "cross") for s in (2, 4)]
        self.assertEqual([sum(r[i] for r in trials) for i in (-4, -3, -2, -1)], [16, 86, 70, 0])
        self.assertTrue(all(r[3] == 0 for r in trials))
        self.assertEqual(data["TW", "hops", 2, "active"][0].counts()[3], 2)
        checks = rows("third-slot-reference")
        self.assertEqual(len(checks), 20)
        self.assertEqual(len(rows("third-slot-scores")), 874)
        self.assertTrue(all(abs(float(r["numpy"])-float(r["gpu"])) <= .002 for r in checks))
