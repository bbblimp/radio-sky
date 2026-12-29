import unittest

import numpy as np

from experiments import channel_map, inject, offsets, p595, replay, retention, seams, search_windows


class ClientTests(unittest.TestCase):
    def test_two_bit_order_against_known_bytes(self):
        # First four samples = codes 0,1,2,3 => 0xe4. Next four = 0xff.
        # Reverse the pair before armouring into four little-endian sextets.
        x = np.array([-1-1j, -1+1j, 1-1j, 1+1j] + [1+1j]*4)
        self.assertEqual(inject.pack(x), bytes([10, 95, 51, 46, 32, 10]))
        np.testing.assert_array_equal(inject.unpack(inject.pack(x), 8), x)

    def test_roundtrip_with_padding(self):
        rng = np.random.default_rng(50)
        for n in (8, 16, 24, 1024):
            x = rng.normal(size=n) + 1j*rng.normal(size=n)
            np.testing.assert_array_equal(inject.unpack(inject.pack(x), n),
                                          np.sign(x.real) + 1j*np.sign(x.imag))

    def test_linear_drift(self):
        t = np.arange(100) / 100
        phase = np.unwrap(np.angle(inject.tone(t, 10, 3)))
        freqs = np.diff(phase) * 100 / (2*np.pi)
        np.testing.assert_allclose(freqs, 10 + 3*(t[1:] - 0.005))

    def test_records_in_incomplete_xml(self):
        record = b"<spike>\n  <peak_power>3.5</peak_power>\n</spike>"
        data = b"<result>" + record + b"<best_spike>...</best_spike><spike>"
        self.assertEqual(replay.records(data), [record])
        self.assertEqual(replay.compare([record], [record.replace(b"3.5", b"3.4")])[1],
                         {"peak_power": 1})
        with self.assertRaises(ValueError):
            replay.compare([record], [])

    def test_retention(self):
        freq = retention.BASE + np.array([1, 2, 3, 100, 101, 206])
        self.assertEqual(set(retention.diverse(freq, 3)), {1, 4, 6})
        self.assertEqual(set(retention.diverse(freq, 4)), {1, 2, 4, 6})
        self.assertEqual(set(retention.diverse(freq, 8)), set(range(1, 7)))

    def test_count_filter_honours_type_and_order(self):
        kinds = [b"spike", b"autocorr", b"gaussian"] * 10
        indices = list(range(30, 0, -1))
        kept = list(offsets.count_filter(indices, kinds))
        self.assertEqual(kept, indices[:-6] + [6, 3])

    def test_offset_design(self):
        cases = [offsets.parameters(s) for s in offsets.SEEDS]
        self.assertEqual(len(set(hz for hz, _, _ in cases)), 16)
        for i, (hz, gap, amplitude) in enumerate(cases):
            self.assertTrue(0 < hz-gap < hz < inject.RATE/2)
            self.assertAlmostEqual(amplitude, 0.045 + (i//4)*0.01)
            values = {b"time": str(retention.START_JD).encode(), b"fft_len": b"4096",
                      b"detection_freq": str(retention.BASE + inject.RATE - hz).encode()}
            self.assertTrue(retention.on_track(b"spike", values, hz))

    def test_time_dependent_target(self):
        f = retention.BASE + 0.75*inject.RATE
        fields = {b"time": str(retention.START_JD + 80/86400).encode(),
                  b"fft_len": b"8192", b"detection_freq": str(f).encode()}
        self.assertFalse(retention.on_track(b"spike", fields))
        fields[b"detection_freq"] = str(f - 80*inject.DRIFT).encode()
        self.assertTrue(retention.on_track(b"gaussian", fields))
        self.assertFalse(retention.on_track(b"autocorr", fields))


class ObservationTests(unittest.TestCase):
    def test_shared_noise_gives_correct_channel_edge(self):
        rng = np.random.default_rng(291)
        native = rng.normal(size=(164, 1024))
        classroom = native[20:148].reshape(8, 16, -1).sum(axis=1)
        native[:, 400] = 500
        classroom[:, 405] = 200
        scores = channel_map.similarity(channel_map.offpulse(classroom),
                                        channel_map.offpulse(native))
        self.assertEqual(channel_map.scan(scores).argmax(), 20)
        with self.assertRaises(ValueError):
            channel_map.offpulse(np.ones((8, 1024)))

    def test_native_channel_measurement(self):
        # Synthetic pulse arriving later at the low-frequency end.
        freq = np.arange(1348.5, 1460, 1)
        delay = 4148.808 * 60 * (freq**-2 - 1404.5**-2) / 0.00009
        pulse = np.exp(-((np.arange(1024) - 512 - delay[:, None])/10)**2)
        row = {"DAT_FREQ": freq, "DAT_WTS": np.ones(len(freq)),
               "DATA": np.stack([pulse, pulse, -pulse, -pulse]),
               "DAT_SCL": np.ones(4*len(freq)), "DAT_OFFS": np.zeros(4*len(freq))}
        row["DAT_WTS"][0] = 0
        dm, residual, n = p595.measure(row, 0.00009)
        self.assertEqual(n, len(freq)-1)
        self.assertAlmostEqual(dm, 60, places=3)
        self.assertLess(residual, 0.01)

    def test_search_uses_distinct_samples(self):
        for start, length in search_windows.GRID:
            pieces, event = search_windows.gates(start, length)
            seen = set()
            for sl in pieces:
                self.assertTrue(sl.stop <= seams.WINDOW or sl.start >= seams.STRIDE)
                seen.update(range(sl.start, sl.stop))
            self.assertEqual(seen, set(range(event.start, event.stop)))

    def test_unknown_onset(self):
        _, gate = search_windows.gates(40, 60)
        x = np.zeros((1, search_windows.SAMPLES), dtype=complex)
        x[:, gate] = np.exp(2j*np.pi*np.arange(60*seams.FS)/8)
        scores, frequency, starts = search_windows.search(x)
        np.testing.assert_allclose(scores[0], [40*seams.FS, 60*seams.FS])
        np.testing.assert_allclose(frequency, [[2, 2]])
        self.assertEqual(starts[0, 1], 40)

    def test_worst_alignment(self):
        n = 60 * seams.FS
        slices = seams.slices(seams.WINDOW-40*seams.FS, n)
        self.assertEqual([(s.start, s.stop) for s in slices], [(0, 640), (320, 960)])
        score, index = seams.scores(np.ones((1, n), complex), slices)
        np.testing.assert_allclose(score[0], [640, 960])
        self.assertTrue(np.all(index == 0))

    def test_contained_event(self):
        start = seams.WINDOW - 40*seams.FS
        x = np.random.default_rng(123).normal(size=(3, 13*seams.FS))
        score, index = seams.scores(x, seams.slices(start, x.shape[1]))
        np.testing.assert_array_equal(score[:, 0], score[:, 1])
        np.testing.assert_array_equal(index[:, 0], index[:, 1])
