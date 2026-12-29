import unittest
from experiments.report_limits import COMPARE
from tests.findings import baseline


class GuardBoundary(unittest.TestCase):
    def test_exact_limit(self):
        decisions = {name: [COMPARE[op](n, 30) for n in (29, 30, 31)]
                     for _, name, op in baseline("guards")}
        self.assertEqual(decisions.pop("result_spike"), [False, True, True])
        self.assertEqual(list(decisions.values()), [[False, False, True]]*3)
