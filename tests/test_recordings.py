import unittest

import numpy as np

from experiments import field_scores as scores
from experiments import field_plot, field_summary, field_trials, inject, recordings
from experiments.offsets import count_filter


class CodecTests(unittest.TestCase):
    def test_armour_including_padding(self):
        for count in [1, 2, 3, 256, 524288]:
            raw = np.arange(count).astype(np.uint8)
            decoded = inject.unarmour(inject.armour(raw))
            np.testing.assert_array_equal(decoded[:count], raw)
            self.assertEqual(len(decoded), count + (-count)%3)

    def test_invalid_text(self):
        for text in [b"ABC", b"\nZZZZxxxx\n"]:
            with self.assertRaises(ValueError):
                inject.unarmour(text)

    def test_four_bit_byte_order(self):
        # Complex codes 0, 5, a, f give 50 and fa, with adjacent bytes exchanged.
        x = np.array([-2-2j, -0.5-0.5j, 0.5+0.5j, 2+2j])
        raw = inject.unarmour(recordings.encode4(x))
        self.assertEqual(list(raw), [0xfa, 0x50, 0])

    def test_all_four_bit_combinations_round_trip(self):
        raw = np.arange(256, dtype=np.uint8)
        for seed in (121, 122):
            x = recordings.restore4(raw, np.random.default_rng(seed))
            np.testing.assert_array_equal(inject.unarmour(recordings.encode4(x))[:256], raw)

    def test_only_pinned_voyager_length_gets_explicit_tail(self):
        short = recordings.Recording("carrier", b"", b"\nXXXX\n", 4, 0, 1, 0)
        with self.assertRaises(ValueError):
            short.explicit_payload()

    def test_limits_checked(self):
        with self.assertRaises(ValueError):
            recordings.change(b"<cap>30</cap>", b"other", 30000)
        with self.assertRaises(ValueError):
            recordings.change(b"<cap>1</cap><cap>2</cap>", b"cap", 1000)


class TrackTests(unittest.TestCase):
    def test_intervals_counted_once(self):
        self.assertEqual(scores.coverage([], 0, 10), 0)
        self.assertEqual(scores.coverage([(-2, 2), (1, 3), (6, 12), (7, 8)], 0, 10), 0.7)

    def test_report_time_determines_burst_match(self):
        source = recordings.Recording("test", b"", b"", 2, 1000, 8192, 10)
        row = {b"fft_len": b"8192", b"detection_freq": b"3100",
               b"time": str(10 + 64/86400).encode()}
        lo, hi = scores.interval(source, b"spike", row, True)
        self.assertAlmostEqual(lo, 2099 + inject.DRIFT*64)
        self.assertAlmostEqual(hi-lo, 2)
        row[b"time"] = str(10 + 20/86400).encode()
        self.assertIsNone(scores.interval(source, b"spike", row, True))
        self.assertIsNone(scores.interval(source, b"triplet", row, False))

    def test_equal_energy(self):
        t = np.arange(4096)/2048
        a, b = (field_trials.signal(t, 200, flag) for flag in (False, True))
        self.assertEqual(np.count_nonzero(b), 1024)
        self.assertAlmostEqual(np.vdot(a, a).real, np.vdot(b, b).real)

    def test_order_can_change_survival_with_fixed_membership(self):
        selected = list(range(1, 11))
        frequencies = list(range(0, 90, 10)) + [302]
        kinds = [b"spike"]*10
        order = scores.group_priority(selected, frequencies, 0)
        self.assertEqual(sorted(order), selected)
        self.assertNotIn(10, count_filter(selected, kinds))
        self.assertIn(10, count_filter(order, kinds))
        self.assertEqual(scores.group_priority([], [], 0), [])

class PublishedResultsTests(unittest.TestCase):
    def test_field_matrix(self):
        rows = field_summary.read("fields.csv")
        tables = {4: field_summary.read("priority.csv"), 8: field_summary.read("priority8.csv")}
        field_summary.validate(rows, tables)
        for peaks, expected in ((4, [4, 0, 4, 0, 0, 3]), (8, [6, 0, 6, 0, 0, 4])):
            trials = tables[peaks]
            self.assertEqual(field_summary.counts([r for r in trials if r["case"] == "target"]),
                             expected)
            self.assertTrue(all(int(r["matches"]) == 0 for r in trials if r["case"] == "control"))
        with self.assertRaises(ValueError):
            field_summary.validate(rows[:-1], tables)

    def test_published_plot_reproduces(self):
        from pathlib import Path
        tables = {4: field_summary.read("priority.csv"), 8: field_summary.read("priority8.csv")}
        self.assertEqual(field_plot.render(tables),
                         Path("results/field-stages.svg").read_text(encoding="utf-8"))
