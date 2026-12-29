import unittest
from experiments.archive_sample import bounds, draw, paired, COLUMNS
from experiments.impact import comparisons
from tests.findings import rows


class ImpactTests(unittest.TestCase):
    def test_paired_outcomes(self):
        sample = draw(100, 4, seed=123)
        self.assertEqual(len(set(k for k, _ in sample)), 4)
        table = [dict(zip(COLUMNS, map(str, (*key, a, b, 0, 0))))
                 for key, (a,b) in zip(sample, ((0,1),(1,0),(0,0),(1,1)))]
        result = paired(table, sample)
        self.assertEqual((result["net"], result["gained"], result["lost"]), (0, 1, 1))
        for bad in (table[:-1], table+[table[1]], [dict(table[0], baseline="")]+table[1:]):
            with self.assertRaises(ValueError):
                paired(bad, sample)
        self.assertGreater(bounds(0, 20000)[1], 0)
        self.assertLess(bounds(0, 20000)[1], 0.01)

    def test_local_effects(self):
        published = [list(r.values()) for r in rows("impact")]
        self.assertEqual(published, [list(map(str, r)) for r in comparisons()])

    def test_wrong_band_or_invalid_indicator_rejected(self):
        key = (3, 20)
        row = dict(zip(COLUMNS, ("3", "20", "1", "1", "0", "0")))
        for change in (dict(band_rank="21"), dict(absent_alt="2")):
            with self.assertRaises(ValueError):
                paired([dict(row, **change)], [key])
        self.assertEqual(bounds(0, 20000, signed=True)[1], 2*bounds(0, 20000)[1])
