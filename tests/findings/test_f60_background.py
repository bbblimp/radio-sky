import unittest

from experiments.background_audit import SOURCES, study, summary, veto
from tests.findings import rows


class BackgroundTests(unittest.TestCase):
    def test_veto_uses_both_frequency_and_rate(self):
        original = {(s,-1): {"primary_bin": 100+i, "primary_rate": 0}
                    for i,s in enumerate(SOURCES)}
        row = {"source": SOURCES[0], "reach8_bin": 100, "reach8_rate": .01, "reach8_score": 55}
        same, other = (veto(lambda r: "reach8", original, j) for j in (0,1))
        self.assertIsNone(same(row))
        self.assertEqual(other(row), "reach8")
        self.assertEqual(same(dict(row, reach8_rate=.01125)), "reach8")

    def test_original_and_rotated_controls(self):
        data = study()
        self.assertEqual([list(r.values()) for r in rows("background-audit")],
                         [list(map(str, r)) for r in summary(data)])
        all_, same, other = [data[16,"none","original",mode][1] for mode in ("all","same","next")]
        self.assertEqual((len(all_),len(same),len(other)), (35,15,35))
        self.assertEqual(sum(k[0]=="FG04221" for k in all_-same), 17)
        self.assertEqual(data[16,"full","original","all"][2], data[16,"full","original","same"][2])
