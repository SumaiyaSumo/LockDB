from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from audit import verify
from database import Database
from metrics import summarize
from workers import execute
from workloads import opposing


def measure(policy, workers=4, rounds=25, force=False):
    with TemporaryDirectory() as tmp:
        db = Database(Path(tmp), policy)
        jobs = list(opposing(rounds))
        start = perf_counter()
        attempts = execute(db, jobs, workers, force)
        elapsed = perf_counter() - start
        verify(db, [10000] * 8, len(jobs))
        reopened = Database(Path(tmp))
        verify(reopened, db.balances, len(jobs))
        return summarize(db, attempts, elapsed, workers), db.events.history()


def benchmark():
    return [
        measure(mode, workers)[0]
        for workers in (2, 4, 8)
        for mode in ("Global", "Ordered", "Newest", "Adaptive")
    ]
