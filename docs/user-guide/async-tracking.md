
# Asynchronous Tracking

maarg supports tracking asynchronous Python functions using the same `@track` decorator used for synchronous functions.

You don't need a separate decorator or additional instrumentation.

## Basic usage

```python
import asyncio
from maarg import track

@track
async def fetch_data():
    await asyncio.sleep(1)
    return {"status": "success"}

async def main():
    result = await fetch_data()
    print(result)

asyncio.run(main())
```

maarg tracks the awaited execution, including its duration, result, and execution status.

## Tracking failures

Exceptions raised by asynchronous functions are recorded while preserving normal Python exception behaviour.

```python
import asyncio
from maarg import track

@track
async def fetch_data():
    await asyncio.sleep(0.5)
    raise RuntimeError("Request failed")

async def main():
    try:
        await fetch_data()
    except RuntimeError as error:
        print(f"Caught exception: {error}")

asyncio.run(main())
```

The exception is propagated to the caller, just as it would be without the decorator.

## Concurrent execution

maarg uses context-local execution tracking to maintain parent-child relationships without mixing independent asynchronous execution contexts.

For example:

```python
import asyncio
from maarg import track

@track
async def fetch_data(source):
    await asyncio.sleep(1)
    return {"source": source}

@track
async def process():
    results = await asyncio.gather(
        fetch_data("source_a"),
        fetch_data("source_b"),
    )
    return results

asyncio.run(process())
```

Each concurrent execution maintains its own tracking context.

## Nested asynchronous executions

When a tracked asynchronous function calls another tracked function, maarg automatically records their parent-child relationship.

This makes it possible to understand how an operation is composed of smaller executions.

## When to use asynchronous tracking

Async tracking is particularly useful for applications involving:

- API requests
- Database operations
- Concurrent tasks
- AI and LLM calls
- Retrieval-augmented generation (RAG) pipelines
