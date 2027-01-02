import unittest
from collections import Counter

import numpy as np

from experiments import parkes_average as avg, parkes_inventory
from tests.findings import rows


class ParkesAverageTests(unittest.TestCase):
    def test_delay_sign_reference_and_removal(self):
        ref = np.sin(2*np.pi*np.arange(1024)/1024)
        profiles = np.tile(np.roll(ref, 7), (128, 1))
        aligned = avg.align(profiles, np.full(128, 7))
        np.testing.assert_allclose(aligned[0], ref, atol=1e-12)
        template, selections = avg.masks()
        self.assertEqual([int(s.sum()) for s in (template, *selections)], [16, 112, 112, 102, 102])
        self.assertTrue(all(not (template & s).any() for s in selections))
        aligned[-1] = 200*np.roll(ref, 256)
        stored, _, uniform, _, edge, shifted, interior, _ = avg.scores(aligned, np.ones(128))
        self.assertEqual((stored, edge, shifted), (uniform, 1, 0))
        self.assertLess(stored, .8)
        self.assertLess(interior, .8)

    def test_headers_and_known_pulsars(self):
        files = rows("parkes-inventory")
        parkes_inventory.validate(files)
        self.assertEqual(Counter(r["obs_mode"] for r in files), {"PSR": 30, "CAL": 23, "": 73})
        self.assertEqual({r["cal_method"] for r in files if r["obs_mode"]}, {"NONE"})
        data = avg.study()
        self.assertEqual([list(map(str, r)) for r in avg.summary(data)],
                         [list(r.values()) for r in rows("parkes-average-summary")])
        for src, count in (("J0835-4510", 1), ("J1644-4559", 5)):
            a, b, off = avg.paired(data[src, "all", "edges"])
            self.assertEqual((len(b-a), len(a-b), len(off)), (count, 0, 0))
            self.assertEqual({band for f, band in b-a}, {14})
            for method in ("uniform", "interior"):
                self.assertEqual(avg.paired(data[src, "all", method])[1], a)

    def test_band_14_one_side_and_single_channel_controls(self):
        detail = rows("parkes-band14-summary")
        self.assertEqual([list(map(str, r)) for r in avg.detail_summary()], [list(r.values()) for r in detail])
        j1644 = [r for r in detail if r["source"] == "J1644-4559" and r["alternate"] == "0"]
        for key, expected in (("stored", 0), ("low", 0), ("high", 1), ("edges", 5), ("shifted", 0)):
            self.assertEqual(sum(int(r[key]) for r in j1644), expected)
        self.assertTrue(all(r[f"omit{k}"] == "0" for k in avg.CHANNELS for r in j1644))
        alt, = [r for r in detail if r["alternate"] == "1"]
        self.assertEqual((alt["stored"], alt["edges"]), ("0", "1"))
