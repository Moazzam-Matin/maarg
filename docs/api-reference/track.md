# `track`

The `track` decorator automatically records Python function executions.

It captures function inputs, execution duration, outputs, failures, and nested execution relationships.

## Import

```python
from maarg import track
```

## Usage

The decorator supports two forms.

### Without configuration

```python
@track
def train_model(learning_rate, epochs):
    return {"accuracy": 0.95}
```

### With configuration

```python
@track(
    experiment="model-training",
    max_scalar_bytes=16384,
)
def train_model(learning_rate, epochs):
    return {"accuracy": 0.95}
```

## Parameters

| Parameter | Default | Description |
| --- | --- | --- |
| `experiment` | Function name | Name used to group the execution |
| `storage` | Default SQLite storage | Storage backend used for the run |
| `artifacts_dir` | `.maarg/artifacts` | Directory used for captured artifacts |
| `max_scalar_bytes` | `32768` | Maximum UTF-8 byte length for captured scalar strings |
| `max_collection_length` | `20` | Maximum collection length considered during input capture |
| `strict` | `False` | Controls whether certain tracking and output-capture failures raise `MaargTrackingError` |

All configuration parameters are keyword-only.

## What gets recorded?

For each execution, maarg records:

- Function name and experiment
- Captured input parameters
- Execution duration
- Captured metrics and artifacts
- Other captured outputs
- Run ID and parent run ID, when applicable

If the decorated function raises an exception, maarg records the failed execution and re-raises the original exception.

## Async functions

`track` also supports asynchronous functions.

```python
@track
async def fetch_data(query):
    return {"records": 10}
```

The function remains asynchronous and must still be awaited.

```python
result = await fetch_data("example")
```

## Generator functions and streaming

`track` supports both synchronous and asynchronous generator functions.

### Synchronous generators

```python
@track
def generate_response():
    yield "Hello"
    yield " world!"
    return {"tokens": 2}

stream = generate_response()

while True:
    try:
        chunk = next(stream)
        print(chunk)
    except StopIteration as stop:
        final_result = stop.value
        break

print(final_result)
```

The generator is tracked while it is consumed. Its final return value, if any, is captured separately from the yielded chunks.

### Asynchronous generators

```python
@track
async def generate_response():
    yield "Hello"
    yield " world!"

async for chunk in generate_response():
    print(chunk)
```

Asynchronous generators are tracked during iteration and support explicit closure using `aclose()`.

### Streaming metadata

Streaming metadata is stored in `Run.capture_info["stream"]`:

Streaming metadata is recorded when iteration begins, even if the generator produces no chunks. The execution duration measures the time spent executing and consuming the generator.

| Field | Description |
| --- | --- |
| `chunk_count` | Number of yielded chunks |
| `total_bytes` | Total bytes from yielded strings (UTF-8) and bytes objects |
| `preview` | Bounded preview of yielded string chunks |
| `status` | `completed`, `closed_early`, or `failed` |

The `preview` contains only string chunks and is bounded by the configured collection and scalar capture limits.

Other yielded object types contribute to the chunk count but not to `total_bytes`.

Exceptions are recorded and propagated. Explicitly closing a stream records `closed_early`, not an application failure.

Abandoned generators may not be finalized immediately. Fully consume or explicitly close streams for reliable tracking.

## Strict mode

By default, tracking failures produce warnings rather than replacing the application's successful result.

With `strict=True`, certain output-capture and successful-run persistence failures raise `MaargTrackingError`.

This setting does not replace exceptions raised by the decorated application function. Those original exceptions are recorded when possible and re-raised.

## Notes

- Inputs and outputs exceeding the configured capture limits may be omitted from captured data.
- maarg does not automatically truncate oversized values. Omission avoids storing partial values that could be misleading during debugging.
- Omission reasons are recorded in the run's `capture_info` dictionary, under `omitted_inputs` or `omitted_outputs`, as applicable.
- Input values that cannot be captured safely may also be omitted with a recorded reason.
- Nested execution relationships are recorded automatically.

You can inspect omission information through `run.capture_info` or by calling `display(run)`.

For details about the recorded fields and omission metadata, see the [Run API Reference](run.md).

## Related guides

- [Getting Started](../getting-started/quickstart.md)
- [Async Tracking](../user-guide/async-tracking.md)
- [Nested Runs](../user-guide/nested-runs.md)
- [Storage](../user-guide/storage.md)
