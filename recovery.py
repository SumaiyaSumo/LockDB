from storage import load_snapshot
from wal import records


def recover(folder):
    snapshot = load_snapshot(folder)
    balances = snapshot["balances"]
    sequence = snapshot["sequence"]
    replayed = 0
    for record in records(folder / "commits.wal"):
        number = record["sequence"]
        if number <= sequence:
            continue
        if number != sequence + 1:
            raise ValueError("Missing commit in transaction log")
        for key, value in record["updates"].items():
            balances[int(key)] = value
        replayed += 1
        sequence = number
    return balances, sequence, replayed
