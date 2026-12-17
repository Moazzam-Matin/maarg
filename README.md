<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Moazzam-Matin/maarg/main/docs/assets/maarg_logo_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Moazzam-Matin/maarg/main/docs/assets/maarg_logo.svg">
  <img src="https://raw.githubusercontent.com/Moazzam-Matin/maarg/main/docs/assets/maarg_logo.svg" alt="maarg logo" width="220">
</picture></p>

<p align="center">
  <strong>Track Experiments with Zero Boilerplate.</strong>
</p>

<div align="center">

[![Documentation](https://img.shields.io/badge/docs-online-blue?logo=readthedocs&logoColor=white)](https://moazzam-matin.github.io/maarg/)
[![PyPI Downloads](https://static.pepy.tech/personalized-badge/maarg?period=total&units=INTERNATIONAL_SYSTEM&left_color=BLACK&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/maarg)
[![PyPI Downloads](https://img.shields.io/pypi/dm/maarg?label=PyPI%20downloads&color=blue)](https://pypi.org/project/maarg/)
[![PyPI](https://img.shields.io/pypi/v/maarg.svg)](https://pypi.org/project/maarg/)
[![CI](https://github.com/Moazzam-Matin/maarg/actions/workflows/ci.yaml/badge.svg)](https://github.com/Moazzam-Matin/maarg/actions/workflows/ci.yaml)
[![codecov](https://codecov.io/gh/Moazzam-Matin/maarg/branch/main/graph/badge.svg?token=Q365H42XFD)](https://codecov.io/gh/Moazzam-Matin/maarg)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://pypi.org/project/maarg/)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](https://github.com/Moazzam-Matin/maarg/blob/main/LICENSE)

</div>

<p align="center">
  <a href="https://github.com/Moazzam-Matin/maarg/blob/main/CHANGELOG.md"><img src="https://raw.githubusercontent.com/Moazzam-Matin/maarg/main/docs/assets/changelog_button.svg" alt="View Changelog"></a>
  &nbsp;&nbsp;
  <a href="https://github.com/Moazzam-Matin/maarg/discussions"><img src="https://raw.githubusercontent.com/Moazzam-Matin/maarg/main/docs/assets/discussions_button.svg" alt="Join Discussions"></a>
</p>

## What is maarg?

`maarg` is a lightweight experiment tracking library for Python built to stay out of your way. With a simple `@track` decorator, it automatically records the information behind your experiments — from inputs and metrics to artifacts, execution time, and failures — so you can understand and compare your runs without adding tracking code throughout your project.

## Start Tracking in 3 Steps

### 1. Install

```bash
pip install maarg
```

If you want artifact capture for Matplotlib figures, install the optional plotting dependencies:

```bash
pip install "maarg[plotting]"
```

### 2. Track your first experiment

Add `@track` to your experiment function and run it as usual. `maarg` automatically captures the supported inputs and the numeric result as a metric, along with execution time and run status.

```python
from maarg import track

@track
def train_model(learning_rate=0.01, epochs=10):
    accuracy = 0.92
    return accuracy

train_model()
```

### 3. Retrieve your runs

Retrieve your tracked runs with the simple query API:

```python
from maarg import get_runs

runs = get_runs(function="train_model")

for run in runs:
    print(run)
```

Your runs are stored locally in SQLite and can be queried, filtered, compared, and ranked using the `maarg` query API.

## Features

### 🎯 Zero-Boilerplate Tracking

Track Python functions with a simple `@track` decorator. No manual logging calls or experiment setup required.

### 📥 Automatic Input Capture

Automatically captures supported function inputs, including scalars and common collections, while safely skipping or limiting unsupported and oversized values.

### 📊 Automatic Metrics

Numeric function outputs are automatically recorded as metrics, while JSON-compatible dictionary outputs preserve their nested structure.

### 📦 Artifact Capture

Capture supported artifacts such as Matplotlib figures and store them alongside your experiment runs.

### ⏱️ Execution Tracking

Every run records its execution duration, giving you a simple way to understand how long experiments take.

### ⚡ Async Tracking

Track asynchronous functions with `@track`, including execution duration, results, and exceptions.

### 🌊 Generator & Streaming Tracking

Track synchronous and asynchronous generator functions with `@track`. maarg captures stream metadata, including chunk counts, total bytes, execution status, and a bounded preview, while preserving normal generator behavior.

### 🔗 Parent-Child Execution Tracking

Automatically capture relationships between nested tracked functions.

Nested tracked executions can be inspected as a complete hierarchy using `get_trace()`, which returns a `Trace` object containing the parent run and its descendants.

### ⚙️ Configurable Capture

Control experiment names, storage, artifact locations, capture limits, and failure behavior through `@track` options. Capture safeguards help keep unsupported, oversized, and circular objects from disrupting tracking.

### ❌ Failure Tracking

Failed experiments are recorded with their exception type and message while the original exception is re-raised unchanged.

### 🗄️ Local-First Storage

Runs are stored locally in SQLite by default. No tracking server or external database is required.

### 🔌 Pluggable Storage

Use the built-in `SQLiteStorage` or implement the `StorageBackend` interface to provide your own storage backend.

### 🔎 Query & Compare

Retrieve, filter, compare, and rank experiment runs using `get_runs()`, `filter_runs()`, `compare()`, `top_n()`, and `best_run()`.

### 🖥️ Result Presentation

Inspect experiment results directly in your terminal or Jupyter Notebook using `display()`. Runs and comparisons are formatted for readability, with rich HTML output in supported notebook environments.

### 📤 Result Export

Export experiment runs to JSON or CSV using `export_json()` and `export_csv()`. JSON preserves nested data structures, while CSV provides one row per run with nested values serialized as JSON strings.

## Workflow

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Moazzam-Matin/maarg/main/docs/assets/workflow_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Moazzam-Matin/maarg/main/docs/assets/workflow_light.svg">
    <img src="https://raw.githubusercontent.com/Moazzam-Matin/maarg/main/docs/assets/workflow_light.svg" alt="maarg workflow diagram" width="900">
  </picture>
</p>

## Tracking

The `@track` decorator is the core of `maarg`. Add it to an experiment function and `maarg` automatically records the execution as a run.

### Custom Experiment Names

By default, the experiment name is the function name. You can provide a custom experiment name when needed:

```python
@track(experiment="model-training")
def train_model(learning_rate=0.01):
    return 0.92
```

This allows multiple functions to be grouped under the same experiment.

### Async Tracking

`@track` also supports asynchronous functions. It records execution duration, results, and exceptions just as it does for synchronous functions.

```python
import asyncio
from maarg import track

@track
async def train_model(learning_rate=0.01, epochs=10):
    await asyncio.sleep(1)
    return 0.92

asyncio.run(train_model())
```

### Parent-Child Execution Tracking

When a tracked function calls another tracked function, `maarg` automatically records their parent-child relationship.

```python
from maarg import track

@track
def train_model():
    return evaluate_model()

@track
def evaluate_model():
    return 0.92

train_model()
```

The `evaluate_model` run is recorded as a child of the `train_model` run.

### Tracking Options

`@track` supports additional options for controlling how runs are captured and stored:

```python
@track(
    experiment="model-training",
    storage=storage,
    artifacts_dir="artifacts",
    max_scalar_bytes=32 * 1024,
    max_collection_length=20,
    strict=False,
)
def train_model(learning_rate=0.01, epochs=10):
    return 0.92
```

| Option | Description |
| --- | --- |
| `experiment` | Name used to group related runs. Defaults to the function name. |
| `storage` | Storage backend used to persist the run. |
| `artifacts_dir` | Directory used for captured artifacts. |
| `max_scalar_bytes` | Maximum captured scalar size; defaults to 32 KiB. Strings use UTF-8 bytes. |
| `max_collection_length` | Maximum number of elements captured from supported collections. |
| `strict` | Controls whether output-capture and successful-run persistence failures raise `MaargTrackingError` or produce a warning. |

### What Gets Recorded

For each tracked execution, `maarg` can record:

* Function inputs
* Numeric outputs as metrics
* Structured dictionary outputs
* Other supported outputs
* Artifacts
* Parent Run ID — Identifies the parent run when a tracked function is called from another tracked function. Top-level runs have no parent run ID.
* Execution duration
* Run status
* Exception type and message for failed runs

The function itself remains unchanged from the user's perspective: call it normally, receive its normal return value, and handle exceptions as usual.

## Querying

Once your experiments have been tracked, `maarg` provides a simple query API for retrieving, filtering, comparing, and ranking runs.

### Retrieve Runs

Use `get_runs()` to retrieve tracked runs. You can query all runs or narrow the results by function or experiment.

```python
from maarg import get_runs

runs = get_runs()

training_runs = get_runs(function="train_model")

experiment_runs = get_runs(experiment="model-training")
```

### Filter Runs

Use `filter_runs()` to find runs matching specific inputs or conditions.

```python
from maarg import filter_runs

runs = filter_runs(
    function="train_model",
    learning_rate=0.01,
    epochs=10,
)
```

### Compare Runs

Use `compare()` to create a side-by-side view of selected runs.

```python
from maarg import compare

comparison = compare(runs)

print(comparison)
```

### Rank Runs

Use `top_n()` to find the highest- or lowest-performing runs for a metric.

```python
from maarg import top_n

top_runs = top_n(
    runs=runs,
    metric="accuracy",
    n=5,
    higher_is_better=True,
)
```

By default, failed runs are excluded from ranking.

### Find the Best Run

Use `best_run()` when you only need the single best run for a metric.

```python
from maarg import best_run

best = best_run(
    runs=runs,
    metric="accuracy",
    higher_is_better=True,
)
```

### Query API at a Glance

| Function        | Purpose                              |
| --------------- | ------------------------------------ |
| `get_runs()`    | Retrieve tracked runs                |
| `filter_runs()` | Filter runs by inputs and metadata   |
| `compare()`     | Compare selected runs                |
| `top_n()`       | Rank runs and return the top results |
| `best_run()`    | Return the best run for a metric     |

The query API works with both stored runs and in-memory `Run` objects, making it possible to use the same query logic whether runs come directly from storage or from a previous query.

## Result Presentation

`maarg` provides built-in utilities to make experiment results easier to inspect in terminals and Jupyter Notebooks.

### Display Runs and Comparisons

Use `display()` to inspect individual runs, multiple runs, or the comparison returned by `compare()`.

```python
from maarg import get_runs, compare, display

runs = get_runs(function="train_model")

# Display runs
display(runs)

# Display a comparison
comparison = compare(runs)
display(comparison)
```

### Automatic Representation

`Run` objects also provide readable representations automatically:

- **Terminal:** `print(run)` displays a compact representation of the run.
- **Jupyter Notebook:** Evaluating a `Run` object displays a rich HTML representation containing its metadata, inputs, metrics, artifacts, and other outputs.

`display()` uses rich HTML rendering in supported Jupyter environments and falls back to readable terminal output elsewhere.

## Exporting Runs

Export tracked runs to JSON or CSV for external analysis, reporting, or archiving.

### Export to JSON

Use `export_json()` to save runs in JSON format.

```python
from maarg import get_runs, export_json

runs = get_runs(function="train_model")

export_json(runs, "results.json")
```

### Export to CSV

Use `export_csv()` to export runs in a tabular format, with one row per run.

```python
from maarg import get_runs, export_csv

runs = get_runs(function="train_model")

export_csv(runs, "results.csv")
```

Both functions support exporting a single run or multiple runs and create parent directories when needed.

## Storage

`maarg` uses a local-first storage model. By default, tracked runs are stored in a SQLite database inside the `.maarg` directory:

```text
.maarg/
└── runs.db
```

No tracking server or external database is required for the default setup.

### SQLite Storage

The built-in `SQLiteStorage` backend provides persistent local storage for experiment runs.

```python
from maarg import SQLiteStorage, track

storage = SQLiteStorage()

@track(storage=storage)
def train_model(learning_rate=0.01):
    return 0.92
```

You can also provide a custom database path:

```python
storage = SQLiteStorage("experiments.db")
```

### Custom Storage Backends

`maarg` separates tracking logic from persistence through the `StorageBackend` interface, allowing you to implement your own storage backend without changing how experiments are tracked.

## Capture & Failure Handling

`maarg` automatically captures supported experiment data while keeping tracking failures from unnecessarily interrupting your application.

### Input & Output Capture

`maarg` captures supported function inputs, including scalars and common collections, and automatically records function outputs.

Numeric outputs are available as metrics, while JSON-compatible dictionary outputs preserve their nested structure. Unsupported or oversized values are handled safely using configurable capture limits.

### Artifact Capture

`maarg` supports artifact serializers for objects that can be stored separately from run metadata.

Matplotlib figures can be captured as PNG artifacts when the optional plotting dependencies are installed.

### Failure Handling

When a tracked function raises an exception, `maarg` records the failed run when possible and re-raises the original exception unchanged.

By default, tracking and capture failures produce warnings rather than interrupting successful experiments. Set `strict=True` when capture or successful-run persistence failures should raise `MaargTrackingError`.

## Scope

`maarg` focuses on lightweight, local-first experiment tracking for Python applications.

### What `maarg` Provides

- Zero-boilerplate function tracking
- Automatic input and output capture
- Artifact capture
- Execution timing and failure tracking
- Local SQLite storage and pluggable storage backends
- Querying, filtering, comparing, and ranking runs
- Synchronous and asynchronous function tracking
- Synchronous and asynchronous generator tracking with stream metadata
- Parent-child trace inspection

### What `maarg` Does Not Provide

`maarg` is not intended to be a full experiment management platform. It does not currently include:

- A tracking server or web dashboard
- Distributed or multi-machine tracking
- Authentication or access control
- A model registry
- Built-in remote storage
- Step-wise metric logging
- Workflow orchestration

The goal is to keep the core library lightweight and useful without requiring additional infrastructure.

## Roadmap

`maarg` is evolving around practical needs in lightweight experiment tracking.

Potential future improvements include:

- Additional storage backends
- More artifact serializers
- Capture hooks and callbacks
- Experiment tags and metadata
- A CLI for common tracking and querying workflows
- Further improvements to querying and comparison

These are areas of exploration, not fixed release commitments. Development priorities will be guided by practical use cases and community feedback.

If you have an idea, use case, or limitation you'd like to discuss, contributions and feedback are welcome.

## Contributing

Contributions to `maarg` are welcome.

Before opening a pull request:

1. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) for development and contribution guidelines.
2. Create a focused change that addresses one problem or improvement.
3. Add or update tests for behavioral changes.
4. Run the test suite locally.
5. Keep public APIs and documentation consistent with the implementation.

For larger changes, consider opening an issue or discussing the proposed approach first.

## License

`maarg` is licensed under the Apache License 2.0.

See [`LICENSE`](LICENSE) for the full license text.

---

Copyright © 2026 Moazzam Matin. All rights reserved.
