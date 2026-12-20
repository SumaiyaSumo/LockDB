# LockDB

**What happens when two transfers lock each other’s accounts, or a database stops halfway through a commit?** LockDB lets you reproduce both failures and inspect how the system recovers.

![Python 3.10 or newer](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Standard library only](https://img.shields.io/badge/dependencies-standard%20library-136B5C)
![Threading](https://img.shields.io/badge/OS-multithreading-394F77)
![Recovery](https://img.shields.io/badge/recovery-write--ahead%20logging-714589)

I built LockDB for CSE323 to explore shared resources, thread synchronization and persistent storage. In the forced deadlock experiment, two threads block each other, one retries, and both transfers finish.

## Video demonstration

[![Play the LockDB demonstration on Google Drive](https://img.shields.io/badge/%E2%96%B6%20%20WATCH%20DEMO-LockDB.mp4-00796B?style=for-the-badge&logo=googledrive&logoColor=white)](https://drive.google.com/file/d/1NbbP4btdv7KnpdcN6vmFyk469QUSA5fr/view?usp=sharing)

[Watch the demonstration on Google Drive](https://drive.google.com/file/d/1NbbP4btdv7KnpdcN6vmFyk469QUSA5fr/view?usp=sharing) · Opens in a separate viewer.

<a href="https://drive.google.com/file/d/1NbbP4btdv7KnpdcN6vmFyk469QUSA5fr/view?usp=sharing"><img src="./lockdb-demo.png" alt="Watch LockDB on Google Drive. Dashboard showing two commits, one cycle and one retry." width="720"></a>

## Start the project

LockDB runs locally with **Python 3.10+** and the Python standard library. No package installation or external database is required.

```bash
git clone https://github.com/SumaiyaSumo/LockDB.git
cd LockDB
python main.py
```

On Windows, you can also double-click `run.cmd`. If the browser does not open, copy the **full local URL** printed in the terminal. The port can change on every run. Keep the terminal open and press **Ctrl+C** to stop the server. Use `python3` if that is the Python command on your system.

### Try these experiments

The dashboard starts with eight accounts holding 10,000 units each. Manual transfers persist in `data/`. The experiments use temporary databases, so you can repeat them without changing your saved balances.

| Dashboard action | What to look for |
|---|---|
| **Transfer** 125 units from account 0 to 1 | On a fresh database the balances become 9,875 and 10,125. The total across all eight accounts stays at 80,000. |
| **Checkpoint** | Save the current balances and commit number. Restart the server and select **View ledger** to check persistence. |
| **Force deadlock** | Two real worker threads each hold one account lock. Follow the event trace through one cycle, one retry and two commits. |
| **Crash & recover** | A disposable child process exits after flushing the transaction log. The first restart replays one record. A second restart after checkpointing replays none. |
| **Compare 4 policies** | Run 12 experiments with 2, 4 and 8 workers. Inspect the table and open the generated HTML report. |

## How LockDB works

```mermaid
flowchart TD
    UI["Browser dashboard"] --> API["Local Python server"]
    API --> TX["Manual transfer"]
    API --> W["Experiment worker pool"]
    W --> TXN["Transaction engine"]
    TX --> TXN
    TXN --> L["Lock manager"]
    L -->|Conflict| G["Wait-for graph"]
    G -->|Cycle| V["Select victim and release locks"]
    V -->|Retry| TXN
    L -->|Both locks granted| C["Compute new balances"]
    C --> WAL["Append and flush log record"]
    WAL --> M["Publish balances in memory"]
    M --> S["Checkpoint snapshot"]
    S --> R["Restart and replay newer commits"]
    WAL --> R
```

### Deadlock detection and recovery

Suppose T1 moves money from account 0 to 1 while T2 moves money in the opposite direction.

| Transaction | Holds | Requests | Waits for |
|---|---|---|---|
| T1 | Account 0 | Account 1 | T2 |
| T2 | Account 1 | Account 0 | T1 |

The dependency chain **T1 → T2 → T1** forms a cycle. The lock manager uses depth-first search to detect it. A blocked request by itself is not enough to prove a deadlock.

LockDB holds exclusive locks on both accounts until the transfer commits. Readers can share a read lock. A transaction selected for rollback releases its locks before changing any public balance, then retries after a short delay.

| Policy | How it handles contention |
|---|---|
| **Global** | One writer at a time, even for unrelated accounts. |
| **Ordered** | Locks the lower account ID first to prevent circular wait. |
| **Newest** | On a cycle, rolls back the transaction with the highest ID. |
| **Adaptive** | On a cycle, selects the lowest rollback cost. The newest ID breaks ties. |

```text
Adaptive cost = number of locks held + 4 × previous retries
```

A thread holding one lock with no retries scores **1**. A thread holding one lock after one retry scores **5**. The first thread is selected, giving the previously interrupted thread a chance to finish. The weight of four is an experimental choice. With equal costs, Adaptive and Newest select the same victim.

### Crash recovery

Each commit records both new account values and a sequence number in a write-ahead log (WAL). LockDB flushes the record with `os.fsync()` before publishing the balances in memory. A checkpoint stores the last included sequence number alongside the balances.

| Crash experiment | Account 0 | Account 1 | Records replayed |
|---|---:|---:|---:|
| Before transfer | 10,000 | 10,000 | — |
| First restart after forced exit | 9,875 | 10,125 | 1 |
| Restart after checkpoint | 9,875 | 10,125 | 0 |

The restored total remains 20,000. Checking the individual balances also proves the transfer occurred. The total alone would be unchanged even if the transfer had been lost.

## Benchmarks

```bash
python main.py --benchmark
```

Open `results/report.html` for the charts and event traces. The raw measurements are written to `results/benchmark.csv`. Each run replaces these two files.

The following measurements come from the project’s technical report. Each cell shows **committed transfers per second** for a fresh database processing 50 transfers. Across the 12 runs, all 600 transfers committed.

| Worker threads | Global | Ordered | Newest | Adaptive |
|---:|---:|---:|---:|---:|
| 2 | 20 | 65 | **162** | 150 |
| 4 | 184 | 129 | 116 | **202** |
| 8 | 163 | 150 | **181** | 150 |

```mermaid
xychart-beta
    title "Throughput by policy and worker count"
    x-axis ["2G", "2O", "2N", "2A", "4G", "4O", "4N", "4A", "8G", "8O", "8N", "8A"]
    y-axis "Transfers per second" 0 --> 220
    bar [20, 65, 162, 150, 184, 129, 116, 202, 163, 150, 181, 150]
```

Each label combines the worker count with the policy initial (G, O, N or A).

**Why run a separate deadlock experiment?** The recorded benchmark observed lock waits but no cycles. None of those runs needed to select a victim. Their timings include worker startup and disk flushes, so they cannot establish which victim-selection strategy is better. The forced experiment uses a barrier to create a reproducible cycle.

## Automated tests

```bash
python -B -m unittest discover -v
```

The ten tests cover shared and exclusive locks, wait chains, cycles, victim selection, deadlock recovery, insufficient funds, partial log records, checkpoint replay, process crashes and prevention policies. The benchmark also checks each final balance, the expected number of commits and whether all locks were released.

## Code guide

| Area | Source files | Operating systems concepts |
|---|---|---|
| Dashboard and local server | [main.py](main.py), [panel.html](panel.html), [server.py](server.py), [service.py](service.py) | Client–server communication |
| Transactions | [transactions.py](transactions.py), [workers.py](workers.py), [database.py](database.py) | Threads, worker pools, critical sections |
| Locking | [lock_manager.py](lock_manager.py), [lock_table.py](lock_table.py) | Mutual exclusion, condition variables, shared resources |
| Deadlocks | [wait_graph.py](wait_graph.py), [victim.py](victim.py) | Circular wait, detection, rollback |
| Persistence | [wal.py](wal.py), [storage.py](storage.py), [recovery.py](recovery.py) | File I/O, checkpoints and redo logging |
| Crash experiment | [crash_demo.py](crash_demo.py), [crash_worker.py](crash_worker.py) | Child processes and termination |
| Measurements | [benchmark.py](benchmark.py), [metrics.py](metrics.py), [audit.py](audit.py), [report.py](report.py) | Contention, throughput and correctness checks |

## Scope and future work

LockDB is a teaching database for integer account balances. Run only one server per data directory. The crash experiment covers process termination, not power loss or disk failure. The application has no authentication and is intended for local experiments with fictional accounts.

Future experiments could vary the proportion of transfers targeting the same accounts, measure repeated victim selection and report median and tail latency across multiple runs.

---

**Sumaiya Chowdhury Sumo** · CSE323 — Operating Systems  
[GitHub profile](https://github.com/SumaiyaSumo) · [LockDB repository](https://github.com/SumaiyaSumo/LockDB)
