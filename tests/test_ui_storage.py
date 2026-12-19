import sqlite3
from contextlib import closing

import pytest

from maarg._models import Run
from maarg.storage._sqlite import SQLiteStorage
from maarg.ui.storage import ReadOnlySQLiteStorage


@pytest.fixture
def database(tmp_path):
    db_path = tmp_path / "runs.db"
    storage = SQLiteStorage(db_path)

    runs = [
        Run(
            run_id="run-1",
            function="train_model",
            experiment="experiment-a",
            inputs={"learning_rate": 0.01},
            metrics={"accuracy": 0.95},
            tags=("training", "baseline"),
        ),
        Run(
            run_id="run-2",
            function="evaluate_model",
            experiment="experiment-b",
            inputs={"model": "baseline"},
            metrics={"accuracy": 0.85},
        ),
    ]

    for run in runs:
        storage.save(run)

    return db_path, runs


def test_list_all(database):
    db_path, expected_runs = database
    storage = ReadOnlySQLiteStorage(db_path)

    actual_runs = storage.list_all()

    assert {run.run_id for run in actual_runs} == {run.run_id for run in expected_runs}


def test_get_by_id(database):
    db_path, expected_runs = database
    storage = ReadOnlySQLiteStorage(db_path)

    run = storage.get_by_id("run-1")

    assert run == expected_runs[0]


def test_get_by_id_returns_none_for_unknown_id(database):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    assert storage.get_by_id("unknown") is None


def test_list_by_function(database):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    runs = storage.list_by_function("train_model")

    assert len(runs) == 1
    assert runs[0].run_id == "run-1"


def test_list_by_experiment(database):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    runs = storage.list_by_experiment("experiment-b")

    assert len(runs) == 1
    assert runs[0].run_id == "run-2"


def test_save_is_rejected(database):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    with pytest.raises(NotImplementedError, match="read-only"):
        storage.save(
            Run(
                function="new_run",
                experiment="test",
                inputs={},
            )
        )


def test_missing_database_is_not_created(tmp_path):
    db_path = tmp_path / "missing.db"

    with pytest.raises(FileNotFoundError):
        ReadOnlySQLiteStorage(db_path)

    assert not db_path.exists()


def test_database_is_not_modified(database):
    db_path, _ = database

    before = db_path.read_bytes()

    storage = ReadOnlySQLiteStorage(db_path)
    storage.list_all()

    after = db_path.read_bytes()

    assert after == before


def test_read_only_connection_rejects_sqlite_write(database):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    with closing(storage._connect()) as conn, pytest.raises(sqlite3.OperationalError):
        conn.execute(
            "DELETE FROM runs WHERE run_id = ?",
            ("run-1",),
        )


def test_check_health_succeeds_for_valid_database(database):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    assert storage.check_health() is None


def test_check_health_fails_when_runs_table_is_missing(tmp_path):
    db_path = tmp_path / "invalid.db"

    with closing(sqlite3.connect(db_path)) as conn:
        conn.execute("CREATE TABLE unrelated (id INTEGER)")
        conn.commit()

    storage = ReadOnlySQLiteStorage.__new__(ReadOnlySQLiteStorage)
    storage.db_path = db_path.resolve()
    storage._uri = storage.db_path.as_uri() + "?mode=ro"

    with pytest.raises(sqlite3.OperationalError):
        storage.check_health()


def test_list_page_returns_requested_number_of_runs(database):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    runs = storage.list_page(limit=1, offset=0)

    assert len(runs) == 1


def test_list_page_respects_offset(database):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    first_page = storage.list_page(limit=1, offset=0)
    second_page = storage.list_page(limit=1, offset=1)

    assert first_page[0].run_id != second_page[0].run_id


@pytest.mark.parametrize(
    ("limit", "offset"),
    [
        (0, 0),
        (-1, 0),
        (1, -1),
    ],
)
def test_list_page_rejects_invalid_pagination(database, limit, offset):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    with pytest.raises(ValueError):
        storage.list_page(limit=limit, offset=offset)


def test_list_page_filters_by_function(database):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    runs = storage.list_page(limit=10, offset=0, function="train_model")

    assert len(runs) == 1
    assert runs[0].function == "train_model"


def test_list_page_filters_by_experiment(database):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    runs = storage.list_page(limit=10, offset=0, experiment="experiment-a")

    assert len(runs) == 1
    assert runs[0].experiment == "experiment-a"


def test_list_page_filters_failed_status(database):
    db_path, _ = database

    writer = SQLiteStorage(db_path)
    writer.save(
        Run(
            run_id="run-failed",
            function="train_model",
            experiment="experiment-a",
            inputs={},
            other={"status": "failed"},
        )
    )

    storage = ReadOnlySQLiteStorage(db_path)

    runs = storage.list_page(limit=10, offset=0, status="failed")

    assert len(runs) == 1
    assert runs[0].run_id == "run-failed"
    assert runs[0].other["status"] == "failed"


def test_list_page_filters_success_status(database):
    db_path, _ = database

    writer = SQLiteStorage(db_path)
    writer.save(
        Run(
            run_id="run-failed",
            function="train_model",
            experiment="experiment-a",
            inputs={},
            other={"status": "failed"},
        )
    )

    storage = ReadOnlySQLiteStorage(db_path)

    runs = storage.list_page(limit=10, offset=0, status="success")

    assert len(runs) == 2
    assert all(run.other.get("status") != "failed" for run in runs)


def test_list_page_filters_by_tags(database):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    runs = storage.list_page(limit=10, offset=0, tags=["training"])

    assert len(runs) == 1
    assert runs[0].run_id == "run-1"


def test_list_page_requires_all_requested_tags(database):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    runs = storage.list_page(
        limit=10,
        offset=0,
        tags=["training", "baseline"],
    )

    assert len(runs) == 1
    assert runs[0].run_id == "run-1"


def test_list_page_combines_filters(database):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    runs = storage.list_page(
        limit=10,
        offset=0,
        function="train_model",
        experiment="experiment-a",
        status="success",
        tags=["training"],
    )

    assert len(runs) == 1
    assert runs[0].run_id == "run-1"


@pytest.mark.parametrize("status", ["pending", "FAILED", ""])
def test_list_page_rejects_invalid_status(database, status):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    with pytest.raises(ValueError, match="status must be"):
        storage.list_page(limit=10, offset=0, status=status)


@pytest.mark.parametrize(
    "function",
    ["train", "TRAIN", "train_"],
)
def test_list_page_matches_partial_function_name(database, function):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    runs = storage.list_page(limit=10, offset=0, function=function)

    assert len(runs) == 1
    assert runs[0].function == "train_model"


@pytest.mark.parametrize(
    "experiment",
    ["experiment-a", "EXPERIMENT-A", "ment-a"],
)
def test_list_page_matches_partial_experiment_name(database, experiment):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    runs = storage.list_page(limit=10, offset=0, experiment=experiment)

    assert len(runs) == 1
    assert runs[0].experiment == "experiment-a"


@pytest.mark.parametrize(
    "tag",
    ["train", "TRAIN", "ning"],
)
def test_list_page_matches_partial_tag(database, tag):
    db_path, _ = database
    storage = ReadOnlySQLiteStorage(db_path)

    runs = storage.list_page(limit=10, offset=0, tags=[tag])

    assert len(runs) == 1
    assert runs[0].run_id == "run-1"
