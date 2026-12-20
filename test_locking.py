import unittest

from lock_table import LockTable
from wait_graph import find_cycle


class LockTests(unittest.TestCase):
    def test_shared_readers(self):
        table = LockTable()
        table.grant(1, 4, "S")
        table.grant(2, 4, "S")
        self.assertEqual(table.blockers(3, 4, "S"), set())
        self.assertEqual(table.blockers(3, 4, "X"), {1, 2})
        table.release(1)
        self.assertEqual(table.blockers(2, 4, "X"), set())

    def test_wait_chain(self):
        self.assertFalse(find_cycle({1: {2}, 2: {3}}, 1))
