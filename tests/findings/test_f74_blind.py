import unittest
from pathlib import Path

from experiments import blind, switch_plot
from experiments.blind_inputs import PG, draw
from tests.findings import rows


class BlindTests(unittest.TestCase):
    def test_same_peak_must_match_time_and_track(self):
        p = draw(PG[0], 1)
        row = dict(centre=500, rate=.02, good_bin=500, good_rate=.02, good_score=100,
                   other_bin=550, other_rate=.02, other_score=300)
        self.assertEqual(blind.hits(row, [("good", p.centre+1.25), ("other", p.centre)], row, p),
                         (True, True, False))
        self.assertEqual(blind.hits(row, [("good", p.centre+1)], row, p), (True, True, True))

    def test_transfer_cost_joint_and_nested_hits(self):
        data = blind.study()
        self.assertEqual([list(map(str, r)) for r in blind.summary(data)],
                         [list(r.values()) for r in rows("blind-summary")])
        a, b, c = [data["all", "all", "all", m, k] for m, k in (("original", 2), ("five", 2), ("five", 3))]
        self.assertEqual([len(r["joint"]) for r in (a, b, c)], [64, 93, 122])
        self.assertTrue(a["joint"] < b["joint"] < c["joint"])
        self.assertEqual([len(c[k]) for k in ("n", "controls", "secondary_ctrl", "third_ctrl",
                                             "third_searches", "excluded")], [448, 224, 69, 0, 90, 0])
        short = data["all", "all", 1, "five", 3]
        self.assertEqual([len(short[k]) for k in ("frequency_only", "known", "joint")], [66, 14, 14])
        self.assertEqual(len(data["all", "all", 3, "five", 3]["joint"]), 108)

    def test_chart_rejects_double_counted_controls(self):
        table = rows("blind-summary")
        self.assertEqual(switch_plot.render(table), Path("results/foreground-switch.svg").read_text())
        table[0]["controls"] = "448"
        with self.assertRaises(ValueError):
            switch_plot.render(table)
