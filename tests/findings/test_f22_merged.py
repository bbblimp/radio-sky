from itertools import product
import unittest

from tests.findings import rows


class RerankTests(unittest.TestCase):
    def test_separate_placements_and_cut(self):
        data = rows("grid-check")
        keys = {(r["source"], r["case"]) for r in data}
        self.assertEqual(len({k for k, c in keys}), 4)
        self.assertEqual(len(keys), 12)
        index = {((r["source"], r["case"]), r["origin"], r["method"]): r for r in data}
        self.assertEqual(len(index), len(data))
        self.assertEqual(set(index), set(product(keys, ("0", "8.5"),
                                                ("spread", "overlap", "detail", "merged"))))
        for (key, origin, mode), r in index.items():
            self.assertEqual((int(r["absent"]), int(r["absent_before"])), (0, 0))
            self.assertEqual(int(r["positive_only"]), int(r["matches"]) > 0)
            self.assertLessEqual(int(r["matches"]), int(r["before"]))
            for field in ("clock", "control_clock", "neighbour_hz", "signed_gap_hz", "amplitude"):
                self.assertEqual(r[field], index[key, origin, "spread"][field])

        for origin, expected in (("0", (7, 3, 1, 11, 9)), ("8.5", (9, 1, 1, 11, 10))):
            def hits(mode, field="positive_only"):
                return {k for k in keys if int(index[k, origin, mode][field])}
            base, merged = hits("spread"), hits("merged")
            self.assertEqual((len(base), len(merged-base), len(base-merged),
                              len(hits("overlap", "before")), len(hits("overlap"))), expected)

    def test_exploratory_fg(self):
        data = rows("overlap-scores")
        for origin, count in (("0", 15), ("8.5", 13)):
            self.assertEqual(sum(int(r["positive_only"]) for r in data
                                 if r["case"] == "present" and r["method"] == "merged"
                                 and r["origin"] == origin), count)
