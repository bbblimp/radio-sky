import unittest
from tests.findings import rows


class SampleCounts(unittest.TestCase):
    def test_payload_shortfall(self):
        for r in rows("decoded-lengths"):
            missing = int(r["required_bytes"])-int(r["text_bytes"])
            if r["file"].startswith("voyager"):
                self.assertEqual(missing*8//4, 4)
                self.assertEqual(r["last_used_bytes"], "220 67")
            else:
                self.assertLessEqual(missing, 0)

    def test_alternate_ending(self):
        checks = rows("tail-check")
        for r in checks:
            if r["replacement"] == "explicit":
                self.assertEqual(r["exact"], r["cap"])
        self.assertEqual([r["changed_freq_record"] for r in checks if int(r["freq_changes"])], ["7886"])
