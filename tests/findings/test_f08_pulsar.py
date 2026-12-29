import unittest
import numpy as np
from experiments.pulse_clock import waveforms
from tests.findings import rows


class PulsarControl(unittest.TestCase):
    def test_only_the_timing_changes(self):
        x = waveforms(np.arange(10000)/8000, 123)
        a, b, c = [x[k]-x["pulsar"] for k in ("aligned", "opposite", "continuous")]
        np.testing.assert_allclose(a, x["gated_alone"]-x["noise"], atol=1e-14)
        self.assertFalse(np.any((a != 0) & (b != 0)))
        np.testing.assert_allclose([np.linalg.norm(a), np.linalg.norm(b)], np.linalg.norm(c))

    def test_period_reports_and_tone_are_distinct(self):
        sample = rows("pulse-clock")
        for case in ("pulsar", "aligned", "opposite", "continuous"):
            short = [r for r in sample if r["case"] == case and r["cap"] == "30"]
            self.assertEqual(len(short), 3)
            for r in short:
                self.assertEqual((int(r["pulses"]), int(r["track_matches"]), int(r["overflow"])),
                                 (30, 0, 1))
        self.assertEqual(sum(int(r["track_matches"]) > 0 for r in sample if r["case"]=="aligned"), 1)

    def test_spread_retains_only_detectable_tones(self):
        data = rows("client-lab")
        for case, count in (("noise", 0), ("pulsar", 0), ("gated_alone", 3),
                            ("aligned", 1), ("opposite", 3), ("continuous", 3)):
            group = [r for r in data if r["mode"] == "spread"
                     and r["input"].endswith(f"/{case}/long")]
            self.assertEqual(len(group), 3)
            self.assertEqual(sum(int(r["after_filter"]) > 0 for r in group), count)
