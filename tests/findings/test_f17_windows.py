import unittest

from experiments.pulse_window import window_seconds
from tests.findings import rows


class PulseWindows(unittest.TestCase):
    def test_beam_scaling(self):
        header = (b"<true_angle_range>5</true_angle_range><beam_width>0.05</beam_width>"
                  b"<center_freq>1420</center_freq><center>1420000000</center>")
        for beams in (1, 4):
            head = header + f"<pulse_beams>{beams}</pulse_beams>".encode()
            duration = window_seconds(head, 9765.625)
            stock = 2**20 / 9765.625 / (100*beams)
            self.assertAlmostEqual(duration/stock, beams**2)

    def test_window_length_is_not_sufficient(self):
        data = {(r["source"], r["edit"]): r for r in rows("pulse-window")
                if r["case"] == "pulse"}
        for key in ("FG53024", "FG76516"):
            self.assertLess(float(data[key, "original"]["nominal_cycles"]), 3)
            self.assertGreater(float(data[key, "longer"]["nominal_cycles"]), 3)
            self.assertEqual(data[key, "longer"]["matches"], "0")
        self.assertEqual(data["FG53024", "swap"]["matches"], "2")
        self.assertEqual(data["FG76516", "swap"]["matches"], "0")
        self.assertEqual(data["FG24857", "original"]["matches"], "2")
        self.assertEqual(data["FG24857", "swap"]["matches"], "0")

    def test_planner_comparison(self):
        data = rows("pulse-plan")
        self.assertEqual(len(data), 20)
        by_key = {(r["source"], r["case"], r["beams"], r["method"]): r for r in data}
        for key, case, beams, method in by_key:
            if method != "stock":
                continue
            a, b = (by_key[key, case, beams, m] for m in ("stock", "plan"))
            if beams == "1":
                self.assertEqual(dict(a, method="plan"), b)
            if case == "crowd":
                self.assertEqual((a["matches"], b["matches"]), ("0", "0"))
            if beams == "4" and case == "pulse":
                self.assertEqual(a["matches"], "0")
                self.assertGreater(int(b["first30"]), 0)
                self.assertGreater(int(b["spread"]), 0)

    def test_new_periods_include_a_miss(self):
        data = rows("pulse-challenge")
        self.assertEqual(len(data), 8)
        for r in data:
            self.assertEqual(r["absent"], "0")
            expected = r["period_s"] == "0.425" and r["method"] == "plan"
            self.assertEqual(int(r["first30"]) > 0, expected)
