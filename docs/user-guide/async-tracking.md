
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

## Asynchronous generators and streaming

maarg also supports tracking asynchronous generator functions.

Unlike regular asynchronous functions, asynchronous generators produce values incrementally using `yield`. maarg tracks their execution while they are being consumed.

```python
import asyncio
from maarg import track

@track
async def generate_response():
    for chunk in ["Hello", " ", "world!"]:
        await asyncio.sleep(0.2)
        yield chunk

async def main():
    async for chunk in generate_response():
        print(chunk, end="")

asyncio.run(main())
```

maarg records streaming metadata in `Run.capture_info["stream"]`, including:

- `chunk_count`: Number of yielded chunks.
- `total_bytes`: Total UTF-8 bytes from yielded strings and the actual bytes from yielded `bytes` objects. Other types contribute zero bytes.
- `preview`: A bounded preview of yielded string chunks.
- `status`: Whether the stream completed, was closed early, or failed.

Streaming metadata is recorded even when a stream produces no chunks.

### Handling failures and early closure

Exceptions raised during iteration are recorded, including metadata for chunks yielded before the failure. The original exception is propagated to the caller.

Explicitly closing an asynchronous generator using `aclose()` records its status as `closed_early`. This is not treated as an application failure.

If a generator is abandoned without being explicitly closed, finalization is not guaranteed to happen immediately. For reliable tracking, consume the stream fully or close it explicitly.

### Streaming limitations

Asynchronous generators cannot return a final value using `return value`. Their tracked output consists of the yielded chunks and streaming metadata.
