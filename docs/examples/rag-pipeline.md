# RAG Pipeline Tracking

A Retrieval-Augmented Generation (RAG) application typically performs several steps:

1. Retrieve relevant documents.
2. Build a prompt using the retrieved context.
3. Generate an answer.

maarg can track these executions and automatically associate nested function calls through parent-child run relationships.

## 1. Create the pipeline

```python
from maarg import track


@track(experiment="rag-pipeline")
def retrieve_documents(query):
    # Replace this with your vector database or retrieval logic.
    documents = [
        "maarg tracks Python function executions.",
        "maarg supports synchronous and asynchronous tracking.",
    ]

    return documents


@track(experiment="rag-pipeline")
def generate_answer(query, documents):
    # Replace this with your LLM API call.
    context = "\n".join(documents)

    return {
        "answer": f"Based on the context: {context}",
        "context_documents": len(documents),
    }


@track(experiment="rag-pipeline")
def rag_pipeline(query):
    documents = retrieve_documents(query)
    answer = generate_answer(query, documents)

    return answer
```

The retrieval and generation functions are called from inside `rag_pipeline`. maarg records their executions as child runs and associates them with the parent through `parent_run_id`.

## 2. Execute the pipeline

```python
result = rag_pipeline("What does maarg do?")

print(result["answer"])
```

Each invocation produces a parent execution record and records for the nested functions.

## 3. Retrieve the executions

```python
from maarg import get_runs, display

runs = get_runs(experiment="rag-pipeline")

display(runs)
```

You can also retrieve executions for a particular function:

```python
retrieval_runs = get_runs(
    function="retrieve_documents",
    experiment="rag-pipeline",
)

display(retrieval_runs)
```

## 4. Inspect the execution hierarchy

Use `get_trace()` to reconstruct the complete execution hierarchy from a parent run ID.

```python
from maarg import get_trace, display

root_runs = [
    run for run in runs
    if run.parent_run_id is None
]

for root_run in root_runs:
    trace = get_trace(root_run.run_id)

    if trace is not None:
        display(trace)
```

The resulting trace represents the pipeline execution as a nested tree:

```text
rag_pipeline
├── retrieve_documents
└── generate_answer
```

Each node contains its `Run` object and its child traces. You can inspect individual nodes programmatically:

```python
trace = get_trace(root_runs[0].run_id)

if trace is not None:
    print("Root:", trace.run.function)

    for child in trace.children:
        print("Child:", child.run.function)
```

You can also retrieve a child run independently using its run ID. The resulting trace starts at that child and includes its descendants.

## What this example demonstrates

- Tracking a multi-step RAG pipeline.
- Recording retrieval and generation as separate executions.
- Automatically associating nested executions.
- Retrieving runs by experiment and function.
- Reconstructing execution hierarchies with `get_trace()`.
- Displaying nested traces with `display()`.
- Inspecting individual execution nodes programmatically.

**Important:** The retrieval and generation functions above are illustrative placeholders. They do not call a real vector database or LLM provider.

---

[Back to Examples](index.md)
