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
| `capture_info` | `dict[str, Any]` | Information about inputs and outputs omitted during capture, including the reason for each omission |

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

---

[Back to API Reference](index.md)
