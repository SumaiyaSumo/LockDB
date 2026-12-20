from benchmark import benchmark, measure
from crash_demo import crash_demo
from exporter import export
from report import report


def run_all():
    forced, trace = measure("Adaptive", 2, 1, True)
    crash = crash_demo()
    rows = benchmark()
    export(rows)
    path = report(rows, trace, crash)
    return {
        "metrics": forced,
        "events": trace + crash,
        "rows": rows,
        "report": str(path),
    }
