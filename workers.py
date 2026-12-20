from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from transactions import transfer


def execute(db, jobs, workers, force_cycle=False):
    if force_cycle and (workers != 2 or len(jobs) != 2 or
                        db.policy not in ("Newest", "Adaptive")):
        raise ValueError("Cycle demo requires two opposite unordered transactions")
    gate = Barrier(2) if force_cycle else None
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(transfer, db, job, gate) for job in jobs]
        return [future.result(timeout=30) for future in futures]
