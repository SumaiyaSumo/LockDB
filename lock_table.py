from collections import defaultdict


class LockTable:
    def __init__(self):
        self.owners = defaultdict(dict)
        self.held = defaultdict(set)

    def blockers(self, tid, key, mode):
        return {
            other for other, grant in self.owners[key].items()
            if other != tid and (mode == "X" or grant == "X")
        }

    def grant(self, tid, key, mode):
        self.held[tid].add(key)
        if self.owners[key].get(tid) != "X":
            self.owners[key][tid] = mode

    def release(self, tid):
        for key in self.held.pop(tid, set()):
            self.owners[key].pop(tid, None)
