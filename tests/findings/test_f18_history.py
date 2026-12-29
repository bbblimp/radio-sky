import unittest

from tests.findings import rows


class SettingsTests(unittest.TestCase):
    def test_repeated_inputs_are_not_new_observations(self):
        inventory = rows("beam-history")
        self.assertEqual({float(r["pulse_beams"]) for r in inventory}, {1.0})
        counts = {kind: sum(int(r["copies"]) for r in inventory if r["kind"] == kind)
                  for kind in {r["kind"] for r in inventory}}
        self.assertEqual(counts, {"input": 68, "config": 20, "result": 19, "FG": 15})
        hashes = set()
        for r in inventory:
            if r["kind"] in ("result", "config"):
                self.assertFalse(r["stored_sha256"])
            else:
                self.assertRegex(r["stored_sha256"], "^[0-9a-f]{64}$")
                hashes.add(r["stored_sha256"])
        self.assertEqual(len(hashes), 22)
        self.assertEqual({r["stored_sha256"] for r in inventory if r["kind"] == "FG"},
                         {r["symbols_sha256"] for r in rows("fg-sources")})
