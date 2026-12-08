# Storage

maarg uses SQLite as its default storage backend. Execution records are stored locally, without requiring an external database server.

This makes maarg easy to introduce into existing Python applications.

## Default storage

By default, maarg creates its SQLite database at:

```text
.maarg/runs.db
```

The `.maarg` directory is created automatically when needed.

You do not need to configure a database to start tracking executions.

## Custom SQLite storage

You can provide a custom `SQLiteStorage` instance to the `@track` decorator.

```python
from maarg import SQLiteStorage, track

storage = SQLiteStorage("experiments/runs.db")


@track(storage=storage)
def train_model(data):
    return {"accuracy": 0.92}
```

This lets you control where execution records are stored.

## Sharing a storage backend

You can reuse the same storage instance across multiple tracked functions.

```python
from maarg import SQLiteStorage, track

storage = SQLiteStorage("experiments/runs.db")


@track(storage=storage)
def preprocess(data):
    return data


@track(storage=storage)
def train(data):
    processed_data = preprocess(data)
    return {"accuracy": 0.92}
```

Using the same storage backend allows related executions to be recorded together.

## Storage backends

maarg exposes two storage-related public classes:

- `SQLiteStorage`: the built-in SQLite implementation.
- `StorageBackend`: the base interface for storage backends.

The storage interface provides a foundation for alternative storage implementations.

## SQLite reliability

maarg configures SQLite with:

- Write-Ahead Logging (WAL) mode to improve reader/writer concurrency.
- A 30-second connection timeout.
- Automatic creation of parent directories for database paths.
- Database migrations for supported schema changes.

SQLite still permits only one writer at a time. WAL improves concurrency between readers and writers, but it does not turn SQLite into a multi-writer database.

## Choosing a storage location

For local development, the default `.maarg/runs.db` location is usually sufficient.

For projects with multiple experiments or environments, consider using separate database paths to keep their execution records organized.

For example:

```text
experiments/
├── development/
│   └── runs.db
└── production/
    └── runs.db
```
