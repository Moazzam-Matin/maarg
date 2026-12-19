"""Read-only SQLite storage adapter for the maarg dashboard."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

from maarg._models import Run
from maarg.storage._base import StorageBackend
from maarg.storage._sqlite import (
    _COLUMNS,
    SQLiteStorage,
)


class ReadOnlySQLiteStorage(StorageBackend):
    """Read-only SQLite backend for dashboard queries."""

    def __init__(self, db_path: str | Path):
        self.db_path = Path(db_path).expanduser().resolve()

        if not self.db_path.exists():
            raise FileNotFoundError(f"maarg database does not exist: {self.db_path}")

        if not self.db_path.is_file():
            raise ValueError(f"Database path is not a file: {self.db_path}")

        self._uri = self.db_path.as_uri() + "?mode=ro"

        # Validate that the existing database is readable and has
        # the expected runs table.
        with closing(self._connect()) as conn:
            conn.execute("SELECT run_id FROM runs LIMIT 0")

    def _connect(self) -> sqlite3.Connection:
        """Open an existing database in read-only mode."""
        return sqlite3.connect(
            self._uri,
            uri=True,
            timeout=5,
        )

    def save(self, run: Run) -> None:
        raise NotImplementedError("The dashboard storage adapter is read-only.")

    def get_by_id(self, run_id: str) -> Run | None:
        with closing(self._connect()) as conn:
            row = conn.execute(
                f"SELECT {', '.join(_COLUMNS)} FROM runs WHERE run_id = ?",
                (run_id,),
            ).fetchone()

        return SQLiteStorage._row_to_run(row) if row else None

    def list_by_function(self, function: str) -> list[Run]:
        with closing(self._connect()) as conn:
            rows = conn.execute(
                f"SELECT {', '.join(_COLUMNS)} "
                "FROM runs WHERE function = ? "
                "ORDER BY timestamp DESC",
                (function,),
            ).fetchall()

        return [SQLiteStorage._row_to_run(row) for row in rows]

    def list_by_experiment(self, experiment: str) -> list[Run]:
        with closing(self._connect()) as conn:
            rows = conn.execute(
                f"SELECT {', '.join(_COLUMNS)} "
                "FROM runs WHERE experiment = ? "
                "ORDER BY timestamp DESC",
                (experiment,),
            ).fetchall()

        return [SQLiteStorage._row_to_run(row) for row in rows]

    def list_all(self) -> list[Run]:
        with closing(self._connect()) as conn:
            rows = conn.execute(
                f"SELECT {', '.join(_COLUMNS)} FROM runs ORDER BY timestamp DESC"
            ).fetchall()

        return [SQLiteStorage._row_to_run(row) for row in rows]

    def check_health(self) -> None:
        """Verify that the database is readable and the runs table exists."""

        with closing(self._connect()) as conn:
            conn.execute("SELECT 1 FROM runs LIMIT 1")

    def list_page(
        self,
        limit: int,
        offset: int,
        *,
        function: str | None = None,
        experiment: str | None = None,
        status: str | None = None,
        tags: list[str] | None = None,
    ) -> list[Run]:
        """Return a filtered page of runs, newest first."""

        if limit < 1:
            raise ValueError("limit must be greater than zero")

        if offset < 0:
            raise ValueError("offset cannot be negative")

        VALID_STATUSES = {"success", "completed", "closed_early", "failed"}

        if status is not None and status not in VALID_STATUSES:
            raise ValueError(f"status must be one of {sorted(VALID_STATUSES)}, or None")

        conditions = []
        parameters: list[str | int] = []

        if function is not None:
            conditions.append("function LIKE ? COLLATE NOCASE")
            parameters.append(f"%{function}%")

        if experiment is not None:
            conditions.append("experiment LIKE ? COLLATE NOCASE")
            parameters.append(f"%{experiment}%")

        if status is not None:
            if status == "success":
                conditions.append(
                    "(json_extract(other, '$.status') IS NULL "
                    "OR json_extract(other, '$.status') = ?)"
                )
                parameters.append("success")
            else:
                conditions.append("json_extract(other, '$.status') = ?")
                parameters.append(status)

        if tags:
            for tag in tags:
                conditions.append(
                    "EXISTS ("
                    "SELECT 1 FROM json_each(runs.tags) "
                    "WHERE json_each.value LIKE ? COLLATE NOCASE"
                    ")"
                )
                parameters.append(f"%{tag}%")

        where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

        parameters.extend([limit, offset])

        with closing(self._connect()) as conn:
            rows = conn.execute(
                f"SELECT {', '.join(_COLUMNS)} "
                f"FROM runs {where_clause} "
                "ORDER BY timestamp DESC, run_id DESC "
                "LIMIT ? OFFSET ?",
                parameters,
            ).fetchall()

        return [SQLiteStorage._row_to_run(row) for row in rows]
