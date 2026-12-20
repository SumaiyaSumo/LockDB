"""Run only in a disposable directory created by the crash demonstration."""
import os
from pathlib import Path
import sys

from database import Database
from models import Transfer
from transactions import transfer


if __name__ == "__main__":
    store = Database(Path(sys.argv[1]))
    transfer(store, Transfer(0, 1, 125), after_log=lambda: os._exit(73))
