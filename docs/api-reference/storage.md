# Storage API

maarg uses a storage backend to persist tracked executions. The default backend is SQLite, and the public `StorageBackend` interface defines the contract for alternative backends.

## `SQLiteStorage`

SQLite-backed implementation of `StorageBackend`.

```python
SQLiteStorage(db_path: str | Path = Path(".maarg") / "runs.db")
```

### Parameters

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `db_path` | `str \| Path` | `.maarg/runs.db` | Path to the SQLite database file |

### Example

```python
from maarg import SQLiteStorage, track

storage = SQLiteStorage("data/maarg.db")

@track(storage=storage)
def process_data(value):
    return value * 2
```

The constructor resolves the path, creates missing parent directories, and initializes the database schema.

### Storage behavior

- Uses SQLite as the persistence layer.
- Enables Write-Ahead Logging (WAL).
- Uses a 30-second SQLite connection timeout.
- Opens a fresh connection for each storage operation.
- Creates indexes for function, experiment, and timestamp fields.
- Includes a schema migration for the `parent_run_id` column.

WAL improves reader/writer concurrency, but SQLite still permits only one writer at a time.

## `StorageBackend`

Abstract base class defining the storage contract used by maarg.

```python
class StorageBackend(ABC):
    def save(self, run: Run) -> None: ...
    def get_by_id(self, run_id: str) -> Run | None: ...
    def list_by_function(self, function: str) -> list[Run]: ...
    def list_by_experiment(self, experiment: str) -> list[Run]: ...
    def list_all(self) -> list[Run]: ...
```

A custom backend must implement all five abstract methods.

| Method | Description |
| --- | --- |
| `save(run)` | Persist a completed `Run` |
| `get_by_id(run_id)` | Retrieve a run by ID, or return `None` |
| `list_by_function(function)` | Retrieve runs for a function, newest first |
| `list_by_experiment(experiment)` | Retrieve runs for an experiment, newest first |
| `list_all()` | Retrieve all runs, newest first |

### Custom backend example

A custom backend can subclass `StorageBackend` and implement its required methods.

```python
from maarg import StorageBackend, Run

class CustomStorage(StorageBackend):
    def save(self, run: Run) -> None:
        ...

    def get_by_id(self, run_id: str) -> Run | None:
        ...

    def list_by_function(self, function: str) -> list[Run]:
        ...

    def list_by_experiment(self, experiment: str) -> list[Run]:
        ...

    def list_all(self) -> list[Run]:
        ...
```

The ellipses represent application-specific persistence logic; they are not a working storage implementation.

Pass an instance of the backend to `@track` using its `storage` parameter.

---

[Back to API Reference](index.md)
