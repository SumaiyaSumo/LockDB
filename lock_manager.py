from threading import Condition

from lock_table import LockTable
from victim import select_victim
from wait_graph import find_cycle


class Retry(Exception):
    """The transaction must discard its private changes and release all locks."""


class LockManager:
    def __init__(self, events, policy):
        self.condition = Condition()
        self.table = LockTable()
        self.waiting = {}
        self.retries = {}
        self.cancelled = set()
        self.events = events
        self.policy = policy
        self.waits = 0
        self.cycles = 0
        self.last_cycle = []

    def acquire(self, tid, key, attempt, mode="X"):
        with self.condition:
            self.retries[tid] = attempt
            while True:
                if tid in self.cancelled:
                    raise Retry()
                if not self.table.blockers(tid, key, mode):
                    self.waiting.pop(tid, None)
                    self.table.grant(tid, key, mode)
                    self.events.write(f"T{tid} acquired {mode} on {key}")
                    return
                if tid not in self.waiting:
                    self.waits += 1
                    self.events.write(f"T{tid} waits for {key}")
                self.waiting[tid] = (key, mode)
                edges = {
                    worker: self.table.blockers(worker, *request)
                    for worker, request in self.waiting.items()
                    if worker not in self.cancelled
                }
                cycle = find_cycle(edges, tid)
                if cycle:
                    self.cycles += 1
                    self.last_cycle = cycle + [cycle[0]]
                    victim = select_victim(
                        cycle, self.table.held, self.retries, self.policy
                    )
                    self.cancelled.add(victim)
                    self.events.write(f"Cycle {self.last_cycle} | abort T{victim}")
                    self.condition.notify_all()
                    if victim == tid:
                        raise Retry()
                self.condition.wait()

    def release(self, tid):
        with self.condition:
            self.table.release(tid)
            self.waiting.pop(tid, None)
            self.retries.pop(tid, None)
            self.cancelled.discard(tid)
            self.condition.notify_all()
