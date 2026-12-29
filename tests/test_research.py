import unittest
from unittest.mock import patch
import hashlib
import numpy as np

from experiments import report_limits, vela


class VelaTests(unittest.TestCase):
    def test_signed_delays_across_phase_zero_and_change_of_reference(self):
        pulse = np.zeros(1024)
        pulse[-1] = 1
        shifts = np.array([259, -5, 0])
        profiles = np.array([np.roll(pulse, s) * (i+1) + 10 for i, s in enumerate(shifts)])
        lag, peak = vela.delays(profiles)
        np.testing.assert_allclose(lag, shifts, atol=1e-10)
        np.testing.assert_allclose(peak, 1)
        np.testing.assert_allclose(vela.delays(profiles, 1)[0], shifts + 5)

    def test_fractional_delay_with_noise(self):
        rng = np.random.default_rng(9)
        x = np.arange(1024) - 250
        profiles = np.array([np.exp(-((x - shift) / 10)**2) for shift in (18.25, 0)])
        profiles += rng.normal(0, 0.001, profiles.shape)
        self.assertAlmostEqual(vela.delays(profiles)[0][0], 18.25, delta=0.02)

    def test_no_signal(self):
        with self.assertRaises(ValueError):
            vela.delays(np.ones((8, 1024)))

    def test_order_check(self):
        a = np.arange(7, -1, -1, dtype=float)**2
        error, baseline, count = vela.compare(a, a)
        self.assertEqual(error, 0)
        self.assertGreater(baseline, 0)
        self.assertEqual(count, 1)
        self.assertGreater(vela.compare(a, a[[1, 0, 2, 3, 4, 5, 6, 7]])[2], 1)

    def test_parse_and_integrity(self):
        rows = "".join(f"0 {i} {j} {j}\n" for i in range(8) for j in range(1024))
        header = "File: ./test Src: J0835-4510 Nsub: 1 Nch: 8 Npol: 1 Nbin: 1024\n"
        with patch.dict(vela.FILES, test=hashlib.sha256(rows.encode()).hexdigest()):
            self.assertEqual(vela.parse(header + rows.replace(" ", "  "), "test")[5, 42], 42)
            for corrupt in (rows[8:], rows.replace("0 0 0 0", "0 0 1 0"),
                            rows.replace("0 0 0 0", "0 0 0 1"), rows.replace("0 0 0 0", "0 0 0 nan")):
                with self.assertRaises(ValueError):
                    vela.parse(header + corrupt, "test")


class LimitTests(unittest.TestCase):
    def test_extract_and_evaluate_guards(self):
        source = "".join(f'if (signal_count {op} swi.analysis_cfg.max_signals) {{\n'
                         f'SETIERROR(RESULT_OVERFLOW,"in example{i}");\n}}\n'
                         for i, op in enumerate([">=", ">", ">", ">"]))
        cases = report_limits.guards(source)
        self.assertEqual(cases[1], (4, "example1", ">"))
        self.assertEqual([report_limits.COMPARE[op](30, 30) for _, _, op in cases],
                         [True, False, False, False])
        with self.assertRaises(ValueError):
            report_limits.guards("")
