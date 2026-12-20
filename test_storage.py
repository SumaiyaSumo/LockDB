import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from database import Database
from models import Transfer
from transactions import transfer


class StorageTests(unittest.TestCase):
    def test_checkpoint_then_tail(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            db = Database(folder)
            transfer(db, Transfer(0, 1, 50))
            db.checkpoint()
            transfer(db, Transfer(1, 2, 15))
            reopened = Database(folder)
            self.assertEqual(reopened.replayed, 1)
            self.assertEqual(reopened.balances[:3], [9950, 10035, 10015])
