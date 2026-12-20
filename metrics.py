def summarize(db, attempts, elapsed, workers):
    return {
        "policy": db.policy,
        "workers": workers,
        "commits": db.sequence,
        "waits": db.locks.waits,
        "cycles": db.locks.cycles,
        "retries": sum(attempts),
        "ms": round(elapsed * 1000, 2),
        "tx_per_second": round(db.sequence / elapsed),
    }
