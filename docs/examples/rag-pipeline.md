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

## 4. Inspect the parent-child relationship

Each child run contains the identifier of its parent.

```python
for run in runs:
    print(
        run.function,
        "->",
        run.parent_run_id,
    )
```

The parent run has `parent_run_id=None` when it is not itself nested.

You can use these identifiers to understand which executions belong to the same pipeline invocation.

## What this example demonstrates

- Tracking a multi-step RAG pipeline.
- Recording retrieval and generation as separate executions.
- Automatically associating nested executions.
- Retrieving runs by experiment and function.
- Inspecting parent-child relationships.

**Current limitation:** maarg records parent-child relationships but does not yet provide a dedicated public trace-tree retrieval helper. You can inspect `parent_run_id` and match run IDs yourself.

**Important:** The retrieval and generation functions above are illustrative placeholders. They do not call a real vector database or LLM provider.

---

[Back to Examples](index.md)
