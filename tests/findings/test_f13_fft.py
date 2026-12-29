"""Check the recorded FFT comparison without requiring CUDA at test time."""
from statistics import median
import unittest

from tests.findings import rows


class FFTComparison(unittest.TestCase):
    def test_recorded_batches(self):
        data = rows("fft-4060")
        self.assertCountEqual(
            [(int(r["run"]), int(r["length"])) for r in data],
            [(i, n) for i in range(1, 6) for n in (2048, 8192, 65536, 1048576)],
        )
        for row in data:
            self.assertEqual(int(row["length"]) * int(row["batch"]), 1 << 20)
            self.assertTrue(0 <= float(row["relative_l2"]) < 1e-5)
            for field in ("fftw_ms", "cufft_resident_ms", "cufft_roundtrip_ms"):
                self.assertGreater(float(row[field]), 0)

    def test_reported_speedups(self):
        data = rows("fft-4060")
        for n, resident, total in ((2048, 27.95, 0.51), (8192, 69.26, 1.45),
                                   (65536, 49.95, 2.12), (1048576, 92.12, 5.78)):
            batch = [r for r in data if int(r["length"]) == n]
            cpu = median(float(r["fftw_ms"]) for r in batch)
            for key, reported in (("cufft_resident_ms", resident),
                                  ("cufft_roundtrip_ms", total)):
                gpu = median(float(r[key]) for r in batch)
                self.assertAlmostEqual(cpu/gpu, reported, places=2)
