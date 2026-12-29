from types import SimpleNamespace
import unittest

from experiments.fg_scores import resolved_close
from experiments.fg_summary import client_summary
from tests.findings import rows


class FGSelection(unittest.TestCase):
    def test_resolution_depends_on_time(self):
        source = SimpleNamespace(rate=9765.625, jd=2450000.)
        row = {b"time": b"2450000", b"fft_len": b"2048"}
        self.assertFalse(resolved_close(source, row))
        row[b"fft_len"] = b"4096"
        self.assertTrue(resolved_close(source, row))
        row[b"time"] = str(source.jd + 100/86400).encode()
        self.assertFalse(resolved_close(source, row))

    def test_control_coincidence_and_shift(self):
        data = rows("fg-reports")
        summary = list(client_summary(data))
        self.assertEqual([{k: str(v) for k, v in r.items()} for r in summary], rows("fg-comparisons"))
        close = {(r["metric"], r["mode"]): r for r in summary if r["case"] == "close"}
        self.assertEqual(close["close", "full"]["both"], 15)
        self.assertEqual(close["close", "spread"]["positive_only"], 9)
        self.assertEqual(close["resolved_close", "spread"]["positive_only"], 6)
        self.assertEqual(close["resolved_close", "shift8.5"]["positive_only"], 0)
        with self.assertRaises(ValueError):
            list(client_summary(data[:-1]+[data[0]]))

    def test_mixed_pulse_and_tone(self):
        records = rows("fg-reports")
        for method, tone, pulses in [("first", 0, 300), ("spread", 15, 205)]:
            mixed = [r for r in records if r["mode"] == method and r["case"] == "mixed"]
            self.assertEqual(sum(int(r["pulses"]) for r in mixed), pulses)
            self.assertEqual(sum(int(r["near"]) > 0 for r in mixed), tone)
            self.assertEqual({r["source"] for r in mixed if not int(r["clock"])},
                             {"FG53024", "FG76516"})
