# Execution Tracking

maarg provides execution tracking through the `@track` decorator.

Instead of manually recording function inputs, outputs, execution time, and failures, you can let maarg capture this information automatically.

## Basic tracking

Import the decorator:

```python
from maarg import track
```

Apply it to a function:

```python
@track
def process_order(order_id, quantity):
    return {
        "order_id": order_id,
        "quantity": quantity,
        "status": "processed",
    }

result = process_order(101, 2)
```

maarg records information about the execution without requiring changes to the function's internal logic.

## What does maarg capture?

For a tracked execution, maarg captures:

| Information | Description |
| --- | --- |
| Function name | Name of the executed function |
| Inputs | Function arguments |
| Output | Function return value |
| Duration | Execution time |
| Status | Whether execution succeeded or failed |
| Exception | Error information when execution fails |
| Run ID | Unique identifier for the execution |

## Handling oversized inputs and outputs

maarg applies capture limits to avoid storing excessively large values.

When an input or output exceeds the applicable capture limits, maarg may omit that value rather than truncate it. This prevents partial values from being mistaken for complete data.

Omission information is recorded in the run's `capture_info` dictionary, including the affected input or output and the reason it was omitted.

You can inspect this information using `display()`:

```python
from maarg import display, get_runs

runs = get_runs()
display(runs[0])
```

You can also access it directly:

```python
print(runs[0].capture_info)
```

If no values were omitted, `capture_info` remains an empty dictionary.

## Tracking failures

maarg also records failed executions.

```python
@track
def divide(a, b):
    return a / b

divide(10, 2)  # Successful execution
divide(10, 0)  # Raises ZeroDivisionError
```

The original function exception is preserved and propagated to the caller. maarg records the failed execution so it can be inspected later.

## Why use a decorator?

A decorator keeps tracking separate from application logic.

You can introduce execution tracking without filling your business logic with manual logging statements.

This makes it easier to observe existing Python applications while keeping their code readable.

## Tracking streaming executions

maarg also supports synchronous and asynchronous generator functions.

Unlike regular functions, generators produce values incrementally. maarg tracks their execution while they are being consumed. The execution timer starts when iteration begins, rather than when the generator object is created.

For example:

```python
@track
def generate_response():
    yield "Hello"
    yield " world!"
```

You can consume the generated values normally:

```python
for chunk in generate_response():
    print(chunk, end="")
```

maarg records streaming metadata, including the number of yielded chunks, total bytes, a bounded preview, execution duration, and completion status.

Streams that complete normally, are explicitly closed early, or fail are recorded with their respective statuses.

For `total_bytes`, string chunks are measured using their UTF-8 byte length, bytes chunks use their actual byte length, and other object types contribute zero bytes.

For detailed examples and streaming behavior, see the [Asynchronous Tracking guide](async-tracking.md) and the [track API Reference](../api-reference/track.md).
