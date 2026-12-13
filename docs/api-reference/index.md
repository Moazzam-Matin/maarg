# API Reference

This section documents maarg's public Python API.

All public objects can be imported directly from `maarg`.

## Execution Tracking

- [`track`](track.md) — Decorator for tracking synchronous and asynchronous function executions.

## Run Retrieval and Selection

- [`get_runs`](querying.md#get_runs) — Retrieve recorded runs.
- [`filter_runs`](querying.md#filter_runs) — Filter runs by status, experiment, and input values.
- [`top_n`](querying.md#top_n) — Rank runs by a metric.
- [`best_run`](querying.md#best_run) — Retrieve the best run for a metric.
- [`get_trace`](querying.md#get_trace) — Reconstruct a parent-child execution hierarchy.

## Comparison and Display

- [`compare`](display.md#compare) — Build a side-by-side comparison of runs.
- [`display`](display.md#display) — Display runs and comparisons in the terminal or Jupyter.

## Export

- [`export_json`](exporting.md#export_json) — Export runs to JSON.
- [`export_csv`](exporting.md#export_csv) — Export runs to CSV.

## Data Model

- [`Run`](run.md) — Immutable record of a tracked execution.
- [`Trace`](run.md#trace) — Recursive representation of a run and its child executions.

## Storage

- [`SQLiteStorage`](storage.md#sqlitestorage) — Built-in SQLite storage backend.
- [`StorageBackend`](storage.md#storagebackend) — Abstract interface for custom storage backends.

## Exceptions and Warnings

- [`MaargTrackingError`](exceptions.md#maargtrackingerror) — Tracking error raised in strict mode.
- [`MaargTrackingWarning`](exceptions.md#maargtrackingwarning) — Warning for handled tracking problems.

## Version

```python
import maarg

print(maarg.__version__)
```

---

Only documented public APIs are covered here. Internal modules and underscore-prefixed names are implementation details and are not part of the supported public API.
