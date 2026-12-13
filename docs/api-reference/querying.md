# Run Retrieval and Selection

maarg provides four public functions for retrieving and selecting execution records:

- `get_runs()`
- `filter_runs()`
- `top_n()`
- `best_run()`

Import them directly from `maarg`:

```python
from maarg import best_run, filter_runs, get_runs, top_n
```

## `get_runs()`

Retrieve recorded runs from storage.

```python
get_runs(
    function=None,
    experiment=None,
    *,
    storage=None,
)
```

| Parameter | Description |
| --- | --- |
| `function` | Optional function name to filter by |
| `experiment` | Optional experiment name to filter by |
| `storage` | Optional storage backend; defaults to the backend used by `@track` |

Returns a list of `Run` objects.

Example:

```python
runs = get_runs(
    function="train_model",
    experiment="baseline",
)
```

## `get_trace()`

Retrieve a run and its nested child executions as a recursive `Trace` object.

```python
get_trace(
    run_id,
    *,
    storage=None,
)
```

| Parameter | Description |
| --- | --- |
| `run_id` | ID of the run whose execution hierarchy should be retrieved |
| `storage` | Optional storage backend; defaults to the backend used by `@track` |

Returns a `Trace` object containing the requested run and its nested children, or `None` if the run does not exist.

Example:

```python
from maarg import get_trace

trace = get_trace(run_id)

if trace is not None:
    print(trace.run.function)

    for child in trace.children:
        print(child.run.function)
```

Unlike `get_runs()`, which returns a flat list of runs, `get_trace()` reconstructs the parent-child execution hierarchy.

## `filter_runs()`

Filter a collection of runs by status, experiment, and captured input values.

```python
filter_runs(
    runs=None,
    *,
    only_successful=True,
    experiment=None,
    function=None,
    storage=None,
    **inputs,
)
```

| Parameter | Default | Description |
| --- | --- | --- |
| `runs` | `None` | Runs to filter; retrieves from storage when omitted |
| `only_successful` | `True` | Excludes failed runs when enabled |
| `experiment` | `None` | Filters by experiment |
| `function` | `None` | Function name used when retrieving runs from storage |
| `storage` | `None` | Optional storage backend |
| `**inputs` | — | Exact-match filters against captured input values |

Example:

```python
runs = filter_runs(
    function="train_model",
    learning_rate=0.01,
    only_successful=True,
)
```

## `top_n()`

Select the top N runs according to a numeric metric.

```python
top_n(
    runs=None,
    *,
    metric,
    n=5,
    higher_is_better=True,
    only_successful=True,
    function=None,
    experiment=None,
    storage=None,
)
```

| Parameter | Default | Description |
| --- | --- | --- |
| `runs` | `None` | Runs to rank; retrieves from storage when omitted |
| `metric` | Required | Metric used for ranking |
| `n` | `5` | Maximum number of runs to return |
| `higher_is_better` | `True` | Sorts descending when enabled, ascending otherwise |
| `only_successful` | `True` | Excludes failed runs when enabled |
| `function` | `None` | Function name used when retrieving runs |
| `experiment` | `None` | Experiment used when retrieving runs |
| `storage` | `None` | Optional storage backend |

Example:

```python
best_runs = top_n(
    metric="accuracy",
    n=5,
    higher_is_better=True,
)
```

Runs without a numeric value for the requested metric are excluded.

## `best_run()`

Return the single best run according to a numeric metric.

```python
best_run(
    runs=None,
    *,
    metric,
    higher_is_better=True,
    only_successful=True,
    function=None,
    experiment=None,
    storage=None,
)
```

Its parameters follow the same selection rules as `top_n()`, except it does not accept `n`.

Example:

```python
best = best_run(
    metric="loss",
    higher_is_better=False,
)
```

Returns a `Run` object, or `None` if no eligible run is found.

## Passing runs explicitly

You can also retrieve runs first and pass them to the selection functions:

```python
runs = get_runs(experiment="baseline")

best = best_run(
    runs,
    metric="accuracy",
)

selected = filter_runs(
    runs,
    learning_rate=0.01,
)
```

This is useful when you want to apply multiple selection operations to the same collection of runs.

## Related guides

- [Querying Runs](../user-guide/querying.md)
- [Comparing and Displaying Runs](../user-guide/comparison.md)
- [The Run data model](run.md)
