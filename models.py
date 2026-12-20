from dataclasses import dataclass


@dataclass(frozen=True)
class Transfer:
    source: int
    target: int
    amount: int

    def validate(self, size):
        if not 0 <= self.source < size or not 0 <= self.target < size:
            raise ValueError("Unknown account")
        if self.source == self.target or self.amount <= 0:
            raise ValueError("Use different accounts and a positive amount")
