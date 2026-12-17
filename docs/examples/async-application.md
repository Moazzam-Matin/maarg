# Async Application Tracking

maarg supports asynchronous Python functions through the same `@track` decorator used for synchronous functions.

It records execution duration after the coroutine completes and captures its result or exception.

## 1. Track an asynchronous function

```python
import asyncio
from maarg import track


@track(experiment="async-application")
async def fetch_data(item_id):
    await asyncio.sleep(0.5)

    return {
        "item_id": item_id,
        "status": "success",
    }
```

The decorator preserves normal coroutine behavior, so the function can be awaited as usual.

## 2. Execute multiple tasks concurrently

```python
async def main():
    results = await asyncio.gather(
        fetch_data(1),
        fetch_data(2),
        fetch_data(3),
    )

    return results


results = asyncio.run(main())
print(results)
```

Each invocation is recorded independently.

maarg uses context-local tracking state to keep concurrent asynchronous executions isolated.

## 3. Track nested asynchronous functions

```python
@track(experiment="async-application")
async def process_item(item_id):
    result = await fetch_data(item_id)

    return {
        "item_id": item_id,
        "result": result,
    }
```

When a tracked asynchronous function invokes another tracked function, maarg records the parent-child relationship.

## 4. Retrieve asynchronous executions

Async executions can be queried using the same API as synchronous executions.

```python
from maarg import get_runs, display

runs = get_runs(experiment="async-application")

display(runs)
```

## 5. Handle failures

Exceptions raised inside asynchronous functions are recorded as failed executions and re-raised.

```python
@track(experiment="async-application")
async def unreliable_request():
    raise RuntimeError("Request failed")


async def main():
    try:
        await unreliable_request()
    except RuntimeError:
        print("Handled application error")


asyncio.run(main())
```

The original application exception remains visible to the caller.

## What this example demonstrates

- Tracking asynchronous functions.
- Measuring awaited execution duration.
- Tracking concurrent coroutine executions.
- Maintaining parent-child relationships in nested async calls.
- Recording failed executions without swallowing application exceptions.

**Current limitation:** maarg supports coroutine functions, but does not currently provide streaming tracking for asynchronous generators or token-by-token LLM responses.

---

[Back to Examples](index.md)
