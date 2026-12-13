# Comparison and Display

maarg provides utilities to compare multiple executions and present run data in a readable format.

## `compare()`

Builds a side-by-side comparison of inputs, metrics, and execution status across multiple runs.

```python
compare(runs: Sequence[Run]) -> dict
```

### Parameters

| Parameter | Type | Description |
| --- | --- | --- |
| `runs` | `Sequence[Run]` | Runs to compare |

### Example

```python
from maarg import compare, display, get_runs

runs = get_runs(experiment="recommendation-models")

comparison = compare(runs)
display(comparison)
```

### Return value

Returns a dictionary containing:

| Key | Description |
| --- | --- |
| `run_ids` | Run IDs in the same order as the supplied runs |
| `inputs` | Input parameters, with one value per run |
| `metrics` | Recorded metrics, with one value per run |
| `status` | Execution status (`success` or `failed`) for each run |

If a run does not contain a particular input or metric, its value is represented as `None`.

An empty sequence produces an empty comparison:

```python
{
    "run_ids": [],
    "inputs": {},
    "metrics": {},
    "status": []
}
```

## `display()`

Displays maarg results in a readable format.

```python
display(
    result: Run | Trace | Sequence[Run] | dict[str, Any] | None
) -> None
```

### Parameters

| Parameter | Type | Description |
| --- | --- | --- |
| `result` | `Run`, `Trace`, `Sequence[Run]`, `dict`, or `None` | Result to display |

### Supported inputs

**A single `Run`**

```python
from maarg import display, get_runs

runs = get_runs()
display(runs[0])
```

Displays run metadata, inputs, metrics, artifacts, and other outputs.

If the run contains omission information, a separate **Capture Information** section displays the affected inputs or outputs and their omission reasons.

**A `Trace`**

```python
from maarg import display, get_trace

trace = get_trace(run_id="your-run-id")

if trace is not None:
    display(trace)
```

Displays the execution hierarchy as a nested tree, including each run's function, status, and duration. Failed runs also show their recorded error information.

**A sequence of runs**-

```python
display(runs)
```

Displays a summary of the runs, including their function, experiment, run ID, status, duration, and metrics.

**A comparison dictionary**-

```python
comparison = compare(runs)
display(comparison)
```

Displays the comparison of inputs, metrics, and execution status.

**`None`**

```python
display(None)
```

Displays a message indicating that there are no runs to display.

### Output environments

- **Jupyter notebooks:** Uses HTML formatting for run details, run lists, comparisons, and execution traces.
- **Terminal:** Prints a text representation of the supplied result.

### Capture Information

When input or output values are omitted during capture, maarg records the omission reasons in the run's `capture_info` dictionary.

For an individual `Run`, `display()` renders this information in a separate **Capture Information** section when the dictionary is non-empty.

For example, the section may show:

```python
{
    "omitted_outputs": {
        "response": "exceeds_max_scalar_bytes"
    }
}
```

If no values were omitted, the section is not displayed.

### Streaming Information

For tracked generator and asynchronous generator executions, `display()` presents streaming metadata in a separate **Stream** section.

The section includes:

| Field | Description |
| --- | --- |
| `chunk_count` | Number of yielded chunks |
| `total_bytes` | Total UTF-8 bytes from string chunks and actual bytes from byte chunks |
| `preview` | Bounded preview of yielded string chunks |
| `status` | Stream completion status: `completed`, `closed_early`, or `failed` |

For example:

```python
{
    "chunk_count": 3,
    "total_bytes": 18,
    "status": "completed",
    "preview": ["Hello", " world", "!"]
}
```

The stream section is displayed independently of **Capture Information**. Both sections appear when their respective metadata is available.

### String previews

Long strings are shortened to keep displayed output readable.

- Whitespace is collapsed into single spaces.
- Strings longer than 150 characters are truncated and followed by `...`.
- This applies to strings in inputs, metrics, artifacts, other outputs, and failure messages.
- The original recorded data is not modified. Full values remain available in the underlying `Run` objects and stored records.

### Errors

`display()` raises `TypeError` when the supplied value is not a supported input or when a comparison dictionary has an invalid structure.

A comparison dictionary must contain `run_ids`, `inputs`, `metrics`, and `status`, with corresponding value lists matching the number of run IDs.

---

[Back to API Reference](index.md)
