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

## Retrieving a trace

Use `get_trace()` to retrieve a run and its complete nested execution hierarchy.

```python
from maarg import get_trace

trace = get_trace(run_id="your-run-id")

if trace is not None:
    print(trace.run.function)

    for child in trace.children:
        print(child.run.function)
```

The returned `Trace` object contains:

- `run`: The `Run` represented by the current node.
- `children`: A tuple of child `Trace` objects.

Because each child is also a `Trace`, you can recursively inspect deeper levels of execution.

### Displaying a trace

```python
from maarg import display, get_trace

trace = get_trace(run_id="your-run-id")

if trace is not None:
    display(trace)
```

`display()` presents the trace as a nested tree in both terminal and Jupyter environments. Each node shows the function name, execution status, and duration. Failed executions also include their recorded error information.

### Inspecting nested runs

For example, consider this hierarchy:

```text
generate_answer
└── retrieve_documents
    └── search_database
```

You can access each level through `children`:

```python
trace = get_trace(run_id="root-run-id")

if trace is not None and trace.children:
    retrieval = trace.children[0]

    if retrieval.children:
        search = retrieval.children[0]
        print(search.run.function)
```

### Retrieving a child independently

You can also pass a child run's ID to `get_trace()`. The returned trace starts at that child and includes its descendants, without automatically ascending to its parent.

If the requested run does not exist, `get_trace()` returns `None`.

Failed executions are included in the trace, allowing you to inspect their recorded status and error information.

`get_runs()` remains available for retrieving a flat list of runs. Use `get_trace()` when you need to inspect their parent-child hierarchy.

## When is this useful?

Nested tracking is particularly useful when an application contains multiple execution stages, such as:

- Retrieval-augmented generation (RAG) pipelines
- Multi-step AI workflows
- Agent workflows with nested tool calls
- Applications that separate preprocessing, inference, and postprocessing
