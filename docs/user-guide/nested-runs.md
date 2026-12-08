# Nested Runs

When a tracked function calls another tracked function, maarg automatically records their relationship.

The calling function becomes the **parent run**, while the function it calls becomes a **child run**. This makes it possible to understand how a larger operation is composed of smaller executions.

## Basic example

```python
from maarg import track


@track
def retrieve_documents(query):
    # Simulate document retrieval
    return ["Document A", "Document B"]


@track
def generate_answer(query):
    documents = retrieve_documents(query)

    # Simulate answer generation
    return f"Answer based on {len(documents)} documents"


answer = generate_answer("What is maarg?")
```

In this example:

- `generate_answer` is the parent run.
- `retrieve_documents` is the child run.
- maarg automatically records the relationship between them.

You do not need to manually pass run IDs or configure parent-child relationships.

## How relationships are stored

maarg stores the parent run's ID in the child's `parent_run_id` field.

This allows you to identify which execution initiated a nested operation and provides the foundation for reconstructing execution hierarchies.

## Async and concurrent execution

Nested-run tracking also works with asynchronous functions.

maarg uses Python's context-local execution context to maintain parent-child relationships. This helps keep execution contexts isolated when multiple asynchronous tasks run concurrently.

For example:

```python
import asyncio
from maarg import track


@track
async def retrieve_documents(query):
    await asyncio.sleep(0.1)
    return ["Document A", "Document B"]


@track
async def generate_answer(query):
    documents = await retrieve_documents(query)
    return f"Answer based on {len(documents)} documents"


async def main():
    results = await asyncio.gather(
        generate_answer("Question 1"),
        generate_answer("Question 2"),
    )

    print(results)


asyncio.run(main())
```

Each execution maintains its own parent-child relationship, even when multiple tasks run concurrently.

## Current limitations

Nested relationships are recorded automatically, but maarg does not yet provide a dedicated public helper for retrieving an entire trace tree.

You can inspect individual runs and their `parent_run_id` values using the available run-retrieval functionality.

## When is this useful?

Nested tracking is particularly useful when an application contains multiple execution stages, such as:

- Retrieval-augmented generation (RAG) pipelines
- Multi-step AI workflows
- Agent workflows with nested tool calls
- Applications that separate preprocessing, inference, and postprocessing
