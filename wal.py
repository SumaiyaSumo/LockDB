"""Each complete newline-delimited record commits one atomic batch."""
import json
import os


def append(path, sequence, updates):
    data = json.dumps({"sequence": sequence, "updates": updates})
    with path.open("ab") as stream:
        stream.write((data + "\n").encode())
        stream.flush()
        os.fsync(stream.fileno())


def records(path):
    if not path.exists():
        return
    with path.open("rb+") as stream:
        while True:
            offset = stream.tell()
            line = stream.readline()
            if not line:
                break
            if not line.endswith(b"\n"):
                stream.truncate(offset)
                break
            yield json.loads(line)
