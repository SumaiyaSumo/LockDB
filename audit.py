def verify(db, expected, commits):
    if db.balances != expected or sum(expected) != sum(db.balances):
        raise AssertionError("Account mismatch")
    if db.sequence != commits:
        raise AssertionError("Unexpected commit count")
    if db.locks.waiting or db.locks.table.held:
        raise AssertionError("Unreleased locks")
