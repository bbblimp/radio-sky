from pathlib import Path
import hashlib
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from experiments import dispersion, voyager


class DispersionTests(unittest.TestCase):
    def test_known_slope_with_offset(self):
        freq = np.arange(1348., 1461, 16)
        dt = 0.0001
        lags = 42 * 4148.808 * (freq**-2 - freq[-1]**-2) / dt + 13
        dm, error = dispersion.fit(lags, freq, dt)
        self.assertAlmostEqual(dm, 42)
        self.assertLess(error, 1e-10)

    def test_axes_must_match_profiles(self):
        profiles = np.arange(16).reshape(8, 2)
        html = "".join('title:{text: "%dMHz"}' % (1348+16*i) +
                       "".join("{x:%d,y:%d}" % (x, profiles[i, x%2]) for x in range(4))
                       for i in range(8))
        with patch.object(dispersion, "BINS", 2):
            self.assertEqual(dispersion.axes(html, profiles)[1], 1)
            with self.assertRaises(ValueError):
                dispersion.axes(html, profiles[::-1])
            with self.assertRaises(ValueError):
                dispersion.axes(html.replace("1348MHz", "1350MHz"), profiles)


class VoyagerTests(unittest.TestCase):
    def test_count_detections_excluding_summaries_and_limit_prefix(self):
        record = b"<spike>\n  <chirp_rate>0</chirp_rate>\n</spike>\n"
        header = b"<workunit_header>\n<max_signals>30</max_signals>\n</workunit_header>\n"
        raw = header + record*31 + b"<best_spike>\n<chirp_rate>0</chirp_rate>\n</best_spike>\n"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "example"
            path.write_bytes(raw)
            with patch.dict(voyager.DIGESTS, example=hashlib.sha256(raw).hexdigest()):
                counts, zero, normal, prefix = voyager.summary(path)
                self.assertEqual(counts, {"spike": 31})
                self.assertEqual(zero, 31)
                self.assertEqual(prefix, record*30)
                self.assertEqual(normal, voyager.normalise(header.replace(b"30", b"3000")))
                path.write_bytes(raw + b"\n")
                with self.assertRaises(ValueError):
                    voyager.summary(path)
