from time import sleep

from lock_manager import Retry


def transfer(db, job, gate=None, after_log=None):
    job.validate(len(db.balances))
    tid = next(db.ids)
    keys = [job.source, job.target]
    if db.policy == "Ordered":
        keys.sort()
    for attempt in range(64):
        try:
            if db.policy == "Global":
                db.locks.acquire(tid, "all", attempt)
            for index, key in enumerate(keys):
                db.locks.acquire(tid, key, attempt)
                if index == 0 and gate is not None and attempt == 0:
                    gate.wait(timeout=10)
            if db.balances[job.source] < job.amount:
                raise ValueError("Insufficient funds")

            # Deferred writes: an aborted attempt has no public changes to undo.
            changes = {
                job.source: db.balances[job.source] - job.amount,
                job.target: db.balances[job.target] + job.amount,
            }
            db.commit(changes, after_log)
            db.events.write(f"T{tid} committed after {attempt} retries")
            return attempt
        except Retry:
            db.events.write(f"T{tid} rolled back")
        finally:
            db.locks.release(tid)
        sleep(min(0.001 * (attempt + 1), 0.02))
    raise RuntimeError("Retry limit exceeded")
