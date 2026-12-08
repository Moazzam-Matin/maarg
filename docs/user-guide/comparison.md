# Comparing and Displaying Runs

Recording executions is only the first step. maarg also provides utilities to compare runs and inspect their results.

## Comparing runs

Use `compare()` to create a side-by-side comparison of multiple runs.

The comparison includes:

- **Run IDs:** Identifies each execution.
- **Inputs:** Shows the input values captured for each run.
- **Metrics:** Shows the recorded metrics for each run.
- **Status:** Indicates whether each run succeeded or failed.

```python
from maarg import compare, get_runs

runs = get_runs(function="train_model")

comparison = compare(runs)
```

The returned comparison is a dictionary containing four keys:

```python
{
    "run_ids": [...],
    "inputs": {...},
    "metrics": {...},
    "status": [...],
}
```

Each input and metric is represented as a list, with values corresponding to the order of the run IDs.

Missing input or metric values are represented by `None`.

## Displaying results

Use `display()` to present runs and comparison results.

```python
from maarg import display, get_runs

runs = get_runs(function="train_model")

display(runs)
```

You can also display a comparison:

```python
from maarg import compare, display, get_runs

runs = get_runs(function="train_model")

comparison = compare(runs)

display(comparison)
```

## Notebook and terminal support

maarg adapts its output to the environment:

- **Jupyter notebooks:** Displays HTML tables for runs and comparisons.
- **Terminal:** Prints a readable text representation.

For individual runs, the terminal representation includes inputs, metrics, artifacts, and other captured outputs.

For multiple runs, the display includes execution details and metrics.

## Handling empty results

maarg handles empty results without requiring special checks.

```python
from maarg import display, get_runs

runs = get_runs(function="unknown_function")

display(runs)
```

If there are no runs to display, maarg reports that no results are available.

The same applies to empty comparison results.

## Summary

| Function | Purpose |
| --- | --- |
| `compare()` | Creates a structured comparison of inputs, metrics, and status |
| `display()` | Presents runs or comparison results in notebooks and terminals |

Together, these utilities make it easier to inspect execution history and evaluate differences between runs.
