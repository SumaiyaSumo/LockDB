import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from benchmark import measure
from crash_demo import crash_demo
from database import Database
from models import Transfer
from transactions import transfer
from victim import select_victim
from wait_graph import find_cycle


class EngineTests(unittest.TestCase):
    def test_deadlock(self):
        for policy in ("Adaptive", "Newest"):
            row, _ = measure(policy, 2, 1, True)
            self.assertEqual((row["commits"], row["cycles"], row["retries"]), (2, 1, 1))

    def test_restart(self):
        self.assertEqual(len(crash_demo()), 5)

    def test_rejection(self):
        with TemporaryDirectory() as tmp:
            db = Database(Path(tmp))
            with self.assertRaises(ValueError):
                transfer(db, Transfer(0, 1, 20000))
            self.assertEqual(db.read(0), 10000)
            self.assertFalse(db.locks.table.held)

    def test_partial_tail(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            db = Database(folder)
            transfer(db, Transfer(0, 1, 10))
            with (folder / "commits.wal").open("ab") as log:
                log.write(b'{"sequence"')
            restored = Database(folder)
            self.assertEqual(restored.read(0), 9990)
            transfer(restored, Transfer(1, 0, 10))
            self.assertEqual(Database(folder).read(0), 10000)

    def test_graph(self):
        self.assertEqual(find_cycle({1: {2}, 2: {3}, 3: {1}}, 1), [1, 2, 3])

    def test_victim(self):
        chosen = select_victim([1, 2], {1: {0}, 2: {1}}, {1: 0, 2: 1}, "Adaptive")
        self.assertEqual(chosen, 1)


if __name__ == "__main__":
    unittest.main()
