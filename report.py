from html import escape

from exporter import RESULTS


def report(rows, trace, crash):
    headings = "".join(f"<th>{k}</th>" for k in rows[0])
    body = ""
    peak = max(row["tx_per_second"] for row in rows)
    for row in rows:
        cells = "".join(f"<td>{value}</td>" for value in row.values())
        width = 100 * row["tx_per_second"] / peak
        body += f'<tr>{cells}<td><div style="width:{width}%"></div></td></tr>'
    page = f"""<!doctype html><meta charset="utf-8"><title>LockDB | Experiments</title>
    <style>
    body{{background:#091523;color:#e6f1ff;font:16px/1.55 system-ui;
    max-width:1100px;margin:4% auto;padding:20px}}
    section{{background:#102338;padding:22px;margin:18px 0;border-radius:14px;overflow:auto}}
    h2,b{{color:#68dfc7}}table{{width:100%;text-align:left;border-collapse:collapse}}
    th,td{{padding:9px;border-bottom:1px solid #294258}}div{{height:9px;background:#68dfc7}}
    td:last-child{{min-width:120px}}pre{{line-height:1.7}}
    </style>
    <b>LOCKDB / EXPERIMENT REPORT</b>
    <h1>Concurrent transfers and crash recovery</h1>
    <section><h2>01 / Forced deadlock</h2>
    <p>Each worker holds its source account before requesting the other.
    The selected victim releases its locks, retries and commits.</p>
    <pre>{escape(chr(10).join(trace))}</pre></section>
    <section><h2>02 / Process crash</h2><pre>{escape(chr(10).join(crash))}</pre></section>
    <section><h2>03 / Locking policy benchmark</h2>
    <p>50 transfers per run. All final account values and commit counts
    verified before and after reopening the log.</p>
    <table><tr>{headings}<th>Throughput</th></tr>{body}</table>
    <p>These runs use normal contention. Zero cycles can occur.
    Only experiment 01 forces a cycle. Each measurement includes worker startup
    and disk flushes. Repeat runs before comparing performance.</p></section>"""
    path = RESULTS / "report.html"
    path.write_text(page, encoding="utf8")
    return path
