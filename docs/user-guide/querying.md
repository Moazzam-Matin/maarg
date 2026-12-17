# Querying Runs

maarg provides functions for retrieving and selecting execution records.

You can retrieve runs, filter them by execution details, and identify the best-performing runs using recorded metrics.

## Retrieving runs

Use `get_runs()` to retrieve recorded executions.

```python
from maarg import get_runs

runs = get_runs()

for run in runs:
    print(run)
```

You can narrow retrieval by function name or experiment:

```python
runs = get_runs(function="train_model")
```

## Filtering runs

Use `filter_runs()` to select executions based on their properties.

For example, retrieve only successful runs:

```python
from maarg import filter_runs

successful_runs = filter_runs(only_successful=True)
```

You can also filter by function and experiment:

```python
runs = filter_runs(
    function="train_model",
    experiment="baseline",
    only_successful=True,
)
```

Input values can also be used as filters when they were captured during execution:

```python
runs = filter_runs(
    function="train_model",
    learning_rate=0.01,
)
```

## Selecting top-performing runs

Use `top_n()` to retrieve the top-performing executions according to a recorded metric.

```python
from maarg import top_n

best_runs = top_n(
    metric="accuracy",
    n=5,
    higher_is_better=True,
)
```

For metrics where lower values are better, such as loss:

```python
lowest_loss_runs = top_n(
    metric="loss",
    n=5,
    higher_is_better=False,
)
```

By default, these selection functions consider successful runs.

## Finding the best run

If you only need the single best execution, use `best_run()`.

```python
from maarg import best_run

best = best_run(
    metric="accuracy",
    higher_is_better=True,
)

print(best)
```

You can use the same function for metrics where lower values are better:

```python
best = best_run(
    metric="loss",
    higher_is_better=False,
)
```

## Working with retrieved runs

The retrieval and selection functions return run records that can be passed to other maarg utilities.

For example, you can compare selected runs:

```python
from maarg import compare, top_n

runs = top_n(
    metric="accuracy",
    n=3,
)

comparison = compare(runs)
```

You can also display or export retrieved runs. See the [Comparison and display](comparison.md) and [Exporting runs](exporting.md) guides.

## Summary

| Function | Purpose |
| --- | --- |
| `get_runs()` | Retrieve recorded runs |
| `filter_runs()` | Filter runs by execution properties |
| `top_n()` | Select the top N runs by a metric |
| `best_run()` | Select the best run by a metric |

These functions let you move beyond simply recording executions and start using execution history to evaluate and compare application behavior.
