# Exporting Runs

maarg allows you to export recorded execution data so it can be inspected, shared, or processed by other tools.

Two export formats are currently supported: JSON and CSV.

## Exporting to JSON

Use `export_json()` to export runs to a JSON file.

```python
from maarg import export_json, get_runs

runs = get_runs(function="train_model")

export_json(runs, "exports/training_runs.json")
```

JSON is useful when you want to preserve structured execution data, including nested input and output values.

## Exporting to CSV

Use `export_csv()` to export runs to a CSV file.

```python
from maarg import export_csv, get_runs

runs = get_runs(function="train_model")

export_csv(runs, "exports/training_runs.csv")
```

CSV is useful when you want to inspect execution records using spreadsheet applications or data-analysis tools.

## Exporting selected runs

You can combine exporting with maarg's filtering and selection utilities.

For example, export only successful runs:

```python
from maarg import export_json, filter_runs, get_runs

runs = get_runs(function="train_model")

successful_runs = filter_runs(runs)

export_json(successful_runs, "exports/successful_runs.json")
```

Or export the top-performing runs:

```python
from maarg import export_csv, get_runs, top_n

runs = get_runs(function="train_model")

best_runs = top_n(
    runs,
    metric="accuracy",
    n=5,
)

export_csv(best_runs, "exports/top_runs.csv")
```

## Choosing a format

| Format | Best suited for |
| --- | --- |
| JSON | Preserving structured execution data |
| CSV | Spreadsheet inspection and tabular analysis |

Both export functions accept a collection of run records and a destination path.

## Export behavior

Both export functions accept either a single `Run` object or a sequence of `Run` objects.

Their behavior differs slightly:

- `export_json()` writes a single run as a JSON object and multiple runs as a JSON array. It preserves the structured data returned by `Run.to_dict()`.
- `export_csv()` writes each run as a separate row. Structured fields such as inputs, metrics, artifacts, and other outputs are serialized as JSON strings within their respective CSV columns.

Both functions automatically create the parent directory of the destination path if it does not exist.

**Note:** Passing an empty sequence raises a `ValueError`. Passing unsupported objects raises a `TypeError`.

## Summary

Exporting makes it possible to take execution history beyond maarg's local storage and use it in external analysis workflows.
