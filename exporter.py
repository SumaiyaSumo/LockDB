import csv
from pathlib import Path


RESULTS = Path(__file__).parent / "results"


def export(rows):
    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / "benchmark.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
