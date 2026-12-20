from models import Transfer


def opposing(rounds):
    for index in range(rounds):
        a = (index % 4) * 2
        yield Transfer(a, a + 1, 5)
        yield Transfer(a + 1, a, 5)
