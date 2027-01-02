import unittest

import numpy as np

from experiments.peak_shapes import FFT, N, SEGMENTS, measure, shape, summary
from tests.findings import rows


class PeakShapeTests(unittest.TestCase):
    def test_coherent_and_concentrated_are_different(self):
        z = np.exp(2j*np.pi*3*np.arange(SEGMENTS)/SEGMENTS)
        np.testing.assert_allclose(shape(z)[:4], [16, 1/16, 1, 3/16])
        z[1:] = 0
        np.testing.assert_allclose(shape(z)[:3], [1, 1, 1/16])

    def test_signed_bin_and_phase_correction(self):
        t = (np.arange(N)-N/2)/9765.625
        x = np.exp(1j*np.pi*.04*t*t-2j*np.pi*np.arange(N)/FFT)
        r = measure("tone", x, t, .04, FFT-1, N, True)
        np.testing.assert_allclose(r[4:8], [N, 1/16, 1, 0])

    def test_compare_winners_to_winners(self):
        data = list(summary())
        self.assertEqual([list(map(str, r)) for r in data], [list(r.values()) for r in rows("peak-summary")])
        self.assertEqual(len(data), 10)
        self.assertEqual({r[0]: r[6:9] for r in data if r[0] in ("FG03853", "FG04221")},
                         {"FG03853": (4096, 284, 1155), "FG04221": (4096, 109, 1155)})
