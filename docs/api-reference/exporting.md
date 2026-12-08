# Exporting

maarg provides utilities to export recorded runs into JSON and CSV files.

Both functions create missing parent directories automatically.

## `export_json()`

Exports a single run as a JSON object or a sequence of runs as a JSON array.

```python
export_json(runs: Run | Sequence[Run], path: str | Path) -> None
```

### Example

```python
from maarg import get_runs, export_json

runs = get_runs(experiment="recommendation-models")

export_json(runs, "exports/recommendation-runs.json")
```

A single `Run` can also be exported:

```python
export_json(runs[0], "exports/best-run.json")
```

### Output

The JSON data is generated using `Run.to_dict()` and includes all run fields.

- A single `Run` produces a JSON object.
- A sequence of runs produces a JSON array.

## `export_csv()`

Exports runs into a CSV file, with one row per run.

```python
export_csv(runs: Run | Sequence[Run], path: str | Path) -> None
```

### Example

```python
from maarg import get_runs, export_csv

runs = get_runs(experiment="recommendation-models")

export_csv(runs, "exports/recommendation-runs.csv")
```

### Output columns

| Column | Description |
| --- | --- |
| `function` | Tracked function name |
| `experiment` | Experiment label |
| `inputs` | Captured inputs |
| `metrics` | Recorded metrics |
| `artifacts` | Artifact metadata |
| `other` | Other captured outputs and information |
| `duration_sec` | Execution duration |
| `run_id` | Unique run identifier |
| `timestamp` | UTC timestamp |
| `parent_run_id` | Parent execution identifier, if present |

Nested fields such as inputs and metrics are serialized as JSON strings within their CSV cells.

## Errors

Both export functions raise:

- `ValueError` when given an empty sequence of runs.
- `TypeError` when given an unsupported input type.

---

[Back to API Reference](index.md)
