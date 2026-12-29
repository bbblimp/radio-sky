import unittest

from experiments.track_scores import FIT_METHODS, MASKS, METHODS
from tests.findings import rows


class BrightnessTests(unittest.TestCase):
    def test_rescore_every_weak_target_from_reported_peaks(self):
        cut = float(rows("drift-cuts")[2]["cut"])
        for file, names in (("track-scores", METHODS), ("curve-scores", METHODS),
                            ("fit-scores", FIT_METHODS)):
            data = rows(file)
            controls = {}
            for r in data:
                if r["case"] in ("noise", "original", "bright", "replay-bright"):
                    controls[r["source"], r["placement"], r["energy"], r["bend"], r["case"]] = r
            for r in data:
                if not r["weak_bin"]:
                    continue
                if r["energy"] == "0":
                    ctrl = controls[r["source"], "-1", "0", "0", "original"]
                else:
                    label = "replay-bright" if r["case"].startswith("replay-") else "bright"
                    ctrl = controls[r["source"], r["placement"], r["energy"], r["bend"], label]
                def matches(row, method):
                    return (float(row[method+"_score"] or 0) > cut and
                            abs(int(row[method+"_bin"])-float(r["weak_bin"])) <= .5 and
                            abs(float(row[method+"_rate"])-float(r["weak_rate"])) <= .010000000001)
                for m in names:
                    absent = matches(ctrl, "primary") or matches(ctrl, m)
                    found = matches(r, "primary") or matches(r, m)
                    self.assertEqual(int(r[m+"_absent"]), absent)
                    self.assertEqual(int(r[m+"_positive"]), found and not absent)

    def test_same_placements_and_cost_of_guard(self):
        data = rows("track-scores")
        for case, expected in (
                ("bright", [[2, 11, 2, 2], [2, 120, 2, 2], [0, 120, 0, 0]]),
                ("cross8", [[22, 73, 22, 61], [0, 12, 0, 61], [0, 0, 0, 58]]),
                ("parallel8", [[1, 62, 56, 58], [0, 20, 56, 57], [0, 0, 66, 68]])):
            first = None
            for energy, values in zip(("256", "1024", "4096"), expected):
                sub = [r for r in data if r["case"] == case and r["energy"] == energy]
                keys = [(r["source"], r["placement"], r["bright_bin"], r["bright_rate"],
                         r["weak_bin"], r["weak_rate"]) for r in sub]
                self.assertEqual(len(set(keys)), 120)
                if first is None:
                    first = keys
                self.assertEqual(keys, first)
                if case == "bright":
                    observed = [sum(r[m+"_reports"] == "2" for r in sub) for m in MASKS]
                else:
                    observed = [sum(int(r[m+"_positive"]) for r in sub) for m in MASKS]
                    self.assertFalse(any(int(r[m+"_absent"]) for r in sub for m in MASKS))
                self.assertEqual(observed, values)
