from pathlib import Path
import unittest

from experiments.edge_plot import render
from tests.findings import rows


class ReplicationTests(unittest.TestCase):
    def test_primary_and_alternate_dates(self):
        named, alt = rows("parkes-check"), rows("parkes-alternate")
        self.assertEqual(len(named), 1260)
        self.assertEqual(len(alt), 126)
        self.assertEqual(len(rows("parkes-visits")), 11)
        self.assertEqual(render(named), Path("results/parkes-edges.svg").read_text())
        self.assertTrue(all(r["rows"] == r["available"] and r["shifted"] == "0" for r in named+alt))
        for r in named+alt:
            self.assertEqual(int(r["detected"]), int(r["matched"])*2 > int(r["rows"]))
        earlier = [r for r in named if r["date"] != "2026-12-03"]+alt
        for data, source, edges in (
                (named, "J0835-4510", [[27, 39, 58], [6, 18, 50]]),
                (named, "J1644-4559", [[2, 14, 41], [0, 4, 47]]),
                (earlier, "J1644-4559", [[2, 12, 40], [0, 4, 47]])):
            for edge, expected in zip(("low", "high"), edges):
                trial = [r for r in data if r["source"] == source and r["edge"] == edge]
                dates = {r["date"] for r in trial}
                self.assertEqual(len(dates), 5)
                def counts(d):
                    return [sum(int(r["detected"]) for r in trial if r["steps_in"] == k and
                                (d is None or r["date"] == d)) for k in ("0", "1", "8")]
                self.assertEqual(counts(None), expected)
                for day in dates:
                    self.assertGreater(counts(day)[2], counts(day)[0])
