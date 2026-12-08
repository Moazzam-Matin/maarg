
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
