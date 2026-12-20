from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from database import Database


def crash_demo():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        Database(folder).checkpoint()
        script = Path(__file__).with_name("crash_worker.py")
        child = subprocess.run([sys.executable, str(script), tmp], timeout=30)
        if child.returncode != 73:
            raise RuntimeError("Child missed the intended crash point")
        db = Database(folder)
        if db.replayed != 1 or db.balances[:2] != [9875, 10125]:
            raise AssertionError("Redo failed")
        db.checkpoint()
        again = Database(folder)
        if again.replayed or again.balances != db.balances:
            raise AssertionError("Duplicate replay")
        return [
            "Initial balances: 10000 and 10000",
            "Child process stopped after flush, before balance update.",
            "Recovery replayed one committed transfer of 125.",
            "Restored balances: 9875 and 10125. Total: 20000.",
            "Second restart replayed zero records after checkpoint.",
        ]
