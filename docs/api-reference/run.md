# Run

`Run` is an immutable data record representing one tracked function execution.

Import it directly from maarg:

```python
from maarg import Run
```

## Fields

| Field | Type | Description |
| --- | --- | --- |
| `function` | `str` | Name of the tracked function |
| `experiment` | `str` | Experiment label associated with the run |
| `inputs` | `dict[str, Any]` | Captured function inputs |
| `metrics` | `dict[str, Any]` | Captured numeric metrics |
| `artifacts` | `list[dict[str, str]]` | Recorded artifact metadata |
| `other` | `dict[str, Any]` | Other captured outputs and run information |
| `duration_sec` | `float` | Execution duration in seconds |
| `run_id` | `str` | Unique identifier, generated automatically by default |
| `timestamp` | `str` | UTC timestamp, generated automatically by default |
| `parent_run_id` | `str \| None` | ID of the parent run, if this execution is nested |
| `capture_info` | `dict[str, Any]` | Additional capture metadata, including omitted inputs and outputs and streaming execution information |

## Creating a Run

Although maarg normally creates `Run` objects through `@track`, you can also construct one directly.

```python
from maarg import Run

run = Run(
    function="train_model",
    experiment="recommendation-models",
    inputs={"learning_rate": 0.01, "epochs": 10},
    metrics={"accuracy": 0.94},
    duration_sec=2.5,
)
```

Fields with defaults can be omitted. In particular:

- `metrics` defaults to an empty dictionary.
- `artifacts` defaults to an empty list.
- `other` defaults to an empty dictionary.
- `duration_sec` defaults to `0.0`.
- `run_id` is generated as a UUID.
- `timestamp` is generated using the current UTC time.
- `parent_run_id` defaults to `None`.
- `capture_info` defaults to an empty dictionary.

## Capture Information

maarg may omit input or output values when they exceed configured capture limits or cannot be captured safely.

Instead of silently truncating these values, maarg records the omission reason in `capture_info`.

For example:

```python
{
    "omitted_inputs": {
        "dataset": "exceeds_max_scalar_bytes"
    },
    "omitted_outputs": {
        "response": "exceeds_max_scalar_bytes"
    }
}
```

The `capture_info` dictionary can contain:

- `omitted_inputs`: Input arguments that were omitted during capture.
- `omitted_outputs`: Output values that were omitted during capture.

Each entry maps the input argument or output name to its omission reason. If no values were omitted, `capture_info` remains an empty dictionary.

You can inspect this information directly:

```python
print(run.capture_info)
```

You can also use `display(run)` to view capture information alongside the rest of the run details.

### Streaming Information

For tracked generator and asynchronous generator functions, `capture_info` also contains a `stream` entry with metadata about yielded values.

For example:

```python
{
    "stream": {
        "chunk_count": 3,
        "total_bytes": 12,
        "status": "completed",
        "preview": ["Hello", " world", "!"]
    }
}
```

The stream metadata contains:

- `chunk_count`: Number of yielded chunks.
- `total_bytes`: Total UTF-8 byte length of string chunks and actual byte length of bytes chunks. Other object types contribute zero bytes.
- `status`: Stream status — `completed`, `closed_early`, or `failed`.
- `preview`: A bounded list of yielded string chunks.

Streaming metadata is recorded even when a generator produces no chunks. Partial metadata is preserved when a stream fails or is explicitly closed early.

For failed streams, the run's `other` dictionary also contains the failure status, exception type, and error message.

## Immutability

`Run` is a frozen dataclass. Its fields cannot be reassigned after creation.

```python
run.duration_sec = 3.0  # Raises FrozenInstanceError
```

The frozen dataclass prevents field reassignment; it does not make nested dictionaries and lists deeply immutable.

## Methods

### `to_dict()`

Converts the `Run` into a plain Python dictionary.

```python
data = run.to_dict()
```

The returned dictionary includes all fields, including `run_id`, `timestamp`, `parent_run_id`, and `capture_info`.

### `repr(run)`

The string representation provides a compact summary containing the function name, experiment, duration, and shortened run ID.

In Jupyter notebooks, `Run` also provides an HTML representation showing its metadata, inputs, metrics, artifacts, and other outputs.

## Trace

A `Trace` represents a run and its nested child executions. It provides a recursive view of an execution hierarchy.

### Attributes

| Attribute | Type | Description |
| --- | --- | --- |
| `run` | `Run` | The run represented by this trace node. |
| `children` | `tuple[Trace, ...]` | Child traces nested under this run. Empty by default. |

`Trace` is an immutable dataclass.

### Example

```python
from maarg import get_trace

trace = get_trace(run_id)

if trace is not None:
    print(trace.run.function)

    for child in trace.children:
        print(child.run.function)
```

---

[Back to API Reference](index.md)
