import unittest

from benchmark import measure


class WorkloadTests(unittest.TestCase):
    def test_prevention(self):
        for policy in ("Global", "Ordered"):
            row, _ = measure(policy, workers=4, rounds=8)
            self.assertEqual(row["cycles"], 0)
            self.assertEqual(row["commits"], 16)
