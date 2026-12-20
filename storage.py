"""Atomic snapshot replacement on the same filesystem."""
import json
import os


def save_snapshot(folder, sequence, balances):
    temporary = folder / "snapshot.tmp"
    with temporary.open("w", encoding="utf8") as stream:
        json.dump({"sequence": sequence, "balances": balances}, stream)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, folder / "snapshot.json")


def load_snapshot(folder):
    path = folder / "snapshot.json"
    return json.loads(path.read_text(encoding="utf8"))
