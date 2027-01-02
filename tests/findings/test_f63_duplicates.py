import unittest

from experiments.nearby import close, cuts, discount, study, summary
from tests.findings import rows


class DuplicateTests(unittest.TestCase):
    def test_close_in_the_middle_only(self):
        row = dict(primary_rate=0, primary_bin=65535, reach8_rate=0, reach8_bin=11, reach8_score=100, reach12_score="")
        self.assertTrue(close(row, "reach8"))
        self.assertEqual(discount(row)["reach8_score"], 25)
        self.assertEqual(row["reach8_score"], 100)
        row["reach8_rate"] = .00125
        self.assertFalse(close(row, "reach8"))
        self.assertEqual(discount(row)["reach8_score"], 100)

    def test_crossing_evaluation_is_insufficient(self):
        self.assertEqual([list(map(str, r)) for r in cuts()], [list(r.values()) for r in rows("duplicate-cuts")])
        output = list(summary(study(False)))
        self.assertEqual([list(map(str, r)) for r in output], [list(r.values()) for r in rows("duplicate-summary")])
        self.assertEqual(output[0][11:13], (55, 51))
        self.assertEqual(output[0][-4:], (307, 307, 0, 0))
        parallel = [r for r in summary(study()) if r[1] == "parallel" and r[5] == "all" and r[8] == "discount"]
        self.assertEqual(sum(r[9] for r in parallel), 1728)
        self.assertEqual(sum(r[-4] for r in parallel), 1299)
        self.assertEqual(sum(r[-3] for r in parallel), 0)
