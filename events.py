from collections import deque
from threading import Lock


class Events:
    def __init__(self):
        self.items = deque(maxlen=500)
        self.guard = Lock()

    def write(self, text):
        with self.guard:
            self.items.append(text)

    def history(self):
        with self.guard:
            return list(self.items)
