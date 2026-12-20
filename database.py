"""Single-process, multithreaded account store with durable redo logging."""
from itertools import count
from threading import Lock

from events import Events
from lock_manager import LockManager
from recovery import recover
from storage import save_snapshot
from wal import append


class Database:
    def __init__(self, folder, policy="Adaptive", size=8):
        folder.mkdir(parents=True, exist_ok=True)
        self.folder = folder
        if not (folder / "snapshot.json").exists():
            save_snapshot(folder, 0, [10000] * size)
        self.balances, self.sequence, self.replayed = recover(folder)
        self.events = Events()
        self.locks = LockManager(self.events, policy)
        self.commit_guard = Lock()
        self.ids = count(1)
        self.policy = policy

    def commit(self, updates, after_log=None):
        # Serialize log appends and publish both account values together.
        with self.commit_guard:
            sequence = self.sequence + 1
            append(self.folder / "commits.wal", sequence, updates)
            if after_log:
                after_log()
            for key, value in updates.items():
                self.balances[key] = value
            self.sequence = sequence

    def checkpoint(self):
        with self.commit_guard:
            save_snapshot(self.folder, self.sequence, self.balances)

    def read(self, account):
        tid = next(self.ids)
        try:
            if self.policy == "Global":
                self.locks.acquire(tid, "all", 0, "S")
            self.locks.acquire(tid, account, 0, "S")
            return self.balances[account]
        finally:
            self.locks.release(tid)
