"""Tests for the SQLite storage backend."""

import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from maarg._models import Run
from maarg.storage._sqlite import SQLiteStorage


def make_run(**overrides):
    defaults = {
        "function" : "train_model",
        "experiment" : "my-experiment",
        "inputs" : {"lr": 0.01},
        "metrics" : {"accuracy": 0.9},
    }
    defaults.update(overrides)
    return Run(**defaults)


@pytest.fixture
def storage(tmp_path):
    """A fresh SQLiteStorage backed by a throwaway .db file per test."""
    return SQLiteStorage(db_path=tmp_path / "test_runs.db")


# ── Setup / schema ───────────────────────────────────────────────────

def test_db_file_and_parent_folder_are_created(tmp_path):
    db_path = tmp_path / "nested" / "does" / "not" / "exist" / "runs.db"
    SQLiteStorage(db_path=db_path)
    assert db_path.exists()


def test_default_db_path_is_dot_maarg_runs_db():
    assert SQLiteStorage.__init__.__defaults__ is not None  # sanity: has a default
    from maarg.storage._sqlite import DEFAULT_DB_PATH
    assert str(DEFAULT_DB_PATH) == str(__import__("pathlib").Path(".maarg") / "runs.db")


def test_existing_database_is_migrated(tmp_path):
    db_path = tmp_path / "legacy.db"

    # Simulate a database created by an older maarg version.
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE runs (
            run_id TEXT PRIMARY KEY,
            function TEXT NOT NULL,
            experiment TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            duration_sec REAL NOT NULL,
            inputs TEXT NOT NULL,
            metrics TEXT NOT NULL,
            artifacts TEXT NOT NULL,
            other TEXT NOT NULL
        )
    """)
    conn.execute(
        """
        INSERT INTO runs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "legacy-run-123",
            "old_function",
            "old_experiment",
            "2026-12-01T10:00:00+00:00",
            0.5,
            "{}",
            "{}",
            "[]",
            "{}",
        ),
    )
    conn.commit()
    conn.close()

    # Initializing storage should add the missing column.
    storage = SQLiteStorage(db_path)

    conn = sqlite3.connect(db_path)
    columns = {
        row[1]
        for row in conn.execute("PRAGMA table_info(runs)").fetchall()
    }
    conn.close()

    assert "parent_run_id" in columns
    assert "capture_info" in columns
    assert "tags" in columns
    legacy_run = storage.get_by_id("legacy-run-123")

    assert legacy_run is not None
    assert legacy_run.function == "old_function"
    assert legacy_run.parent_run_id is None
    assert legacy_run.capture_info == {}
    assert legacy_run.tags == ()

    # A migrated database must also accept new rows and survive the next startup.
    child = make_run(
        parent_run_id=legacy_run.run_id,
        tags=("validation",),
        capture_info={"source": "manual"},
    )
    storage.save(child)
    reopened = SQLiteStorage(db_path)
    assert reopened.get_by_id(legacy_run.run_id) == legacy_run
    assert reopened.get_by_id(child.run_id) == child


def test_expected_indexes_are_created(tmp_path):
    db_path = tmp_path / "runs.db"
    SQLiteStorage(db_path=db_path)

    conn = sqlite3.connect(db_path)
    try:
        rows = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'index' AND tbl_name = 'runs'"
        ).fetchall()
    finally:
        conn.close()

    index_names = {row[0] for row in rows}

    assert "idx_runs_function" in index_names
    assert "idx_runs_experiment" in index_names
    assert "idx_runs_timestamp" in index_names


def test_wal_mode_is_enabled(tmp_path):
    db_path = tmp_path / "runs.db"
    SQLiteStorage(db_path=db_path)

    conn = sqlite3.connect(db_path)
    try:
        result = conn.execute("PRAGMA journal_mode").fetchone()
    finally:
        conn.close()

    assert result[0].lower() == "wal"


def test_relative_db_path_is_resolved_at_initialization(
    tmp_path, monkeypatch
):
    initial_dir = tmp_path / "initial"
    other_dir = tmp_path / "other"

    initial_dir.mkdir()
    other_dir.mkdir()

    monkeypatch.chdir(initial_dir)

    storage = SQLiteStorage(db_path="relative/runs.db")

    expected_path = (initial_dir / "relative" / "runs.db").resolve()
    assert storage.db_path == expected_path

    monkeypatch.chdir(other_dir)

    run = make_run()
    storage.save(run)

    assert storage.get_by_id(run.run_id) is not None


# ── save + get_by_id ─────────────────────────────────────────────────

def test_save_and_get_by_id_round_trips_a_run(storage):
    run = make_run(
        capture_info={
            "omitted_inputs": {
                "prompt": "exceeds_max_scalar_bytes"
            }
        }
    )
    storage.save(run)

    retrieved = storage.get_by_id(run.run_id)

    assert retrieved is not None
    assert retrieved.run_id == run.run_id
    assert retrieved.function == run.function
    assert retrieved.experiment == run.experiment
    assert retrieved.inputs == run.inputs
    assert retrieved.metrics == run.metrics
    assert retrieved.artifacts == run.artifacts
    assert retrieved.other == run.other
    assert retrieved.capture_info == run.capture_info


def test_parent_run_id_survives_sqlite_round_trip(storage):
    parent_id = "parent-run-123"

    run = Run(
        function="child_function",
        experiment="test",
        inputs={},
        parent_run_id=parent_id,
    )

    storage.save(run)
    retrieved = storage.get_by_id(run.run_id)

    assert retrieved is not None
    assert retrieved.parent_run_id == parent_id


def test_tags_survive_sqlite_round_trip(storage):
    run = make_run(tags=("training", "baseline", "production"))
    storage.save(run)

    retrieved = storage.get_by_id(run.run_id)

    assert retrieved is not None
    assert retrieved.tags == ("training", "baseline", "production")
    assert isinstance(retrieved.tags, tuple)


def test_get_by_id_returns_none_for_missing_run(storage):
    assert storage.get_by_id("does-not-exist") is None


def test_saving_duplicate_run_id_raises(storage):
    run = make_run()
    storage.save(run)
    with pytest.raises(sqlite3.IntegrityError):
        storage.save(run)


def test_duplicate_from_another_instance_does_not_overwrite_or_lock_db(tmp_path):
    db_path = tmp_path / "shared.db"
    first = SQLiteStorage(db_path)
    second = SQLiteStorage(db_path)
    original = make_run()
    first.save(original)

    with pytest.raises(sqlite3.IntegrityError):
        second.save(make_run(run_id=original.run_id, metrics={"accuracy": 0.0}))

    follow_up = make_run(parent_run_id=original.run_id)
    first.save(follow_up)
    assert second.get_by_id(original.run_id) == original
    assert second.get_by_id(follow_up.run_id) == follow_up


def test_nested_fields_survive_json_round_trip(storage):
    run = make_run(
        inputs={"layers": [128, 64], "config": {"beta1": 0.9}},
        artifacts=[{"name": "chart", "path": "x.png", "type": "chart"}],
        other={"status": "converged", "flag": True},
    )
    storage.save(run)
    retrieved = storage.get_by_id(run.run_id)

    assert retrieved.inputs == {"layers": [128, 64], "config": {"beta1": 0.9}}
    assert retrieved.artifacts == [{"name": "chart", "path": "x.png", "type": "chart"}]
    assert retrieved.other == {"status": "converged", "flag": True}


def test_concurrent_saves(storage):
    runs = [make_run() for _ in range(20)]

    with ThreadPoolExecutor(max_workers=5) as executor:
        list(executor.map(storage.save, runs))

    saved_runs = storage.list_all()

    assert len(saved_runs) == 20
    assert {run.run_id for run in saved_runs} == {
        run.run_id for run in runs
    }


# ── list_by_function / list_by_experiment / list_all ────────────────

def test_list_by_function_returns_only_matching_runs(storage):
    r1 = make_run(function="train_model")
    r2 = make_run(function="train_model")
    r3 = make_run(function="other_function")
    for r in (r1, r2, r3):
        storage.save(r)

    results = storage.list_by_function("train_model")

    assert {r.run_id for r in results} == {r1.run_id, r2.run_id}


def test_list_by_experiment_returns_only_matching_runs(storage):
    r1 = make_run(experiment="exp-a")
    r2 = make_run(experiment="exp-b")
    storage.save(r1)
    storage.save(r2)

    results = storage.list_by_experiment("exp-a")

    assert len(results) == 1
    assert results[0].run_id == r1.run_id


def test_list_all_returns_every_run(storage):
    runs = [make_run() for _ in range(3)]
    for r in runs:
        storage.save(r)

    results = storage.list_all()

    assert {r.run_id for r in results} == {r.run_id for r in runs}


def test_list_methods_return_empty_list_when_nothing_matches(storage):
    assert storage.list_by_function("nonexistent") == []
    assert storage.list_by_experiment("nonexistent") == []
    assert storage.list_all() == []


def test_results_are_ordered_newest_first(storage):
    r1 = make_run()
    storage.save(r1)
    time.sleep(0.01)  # ensure a distinct timestamp
    r2 = make_run()
    storage.save(r2)

    results = storage.list_all()

    assert results[0].run_id == r2.run_id  # newest first
    assert results[1].run_id == r1.run_id


def test_list_by_function_is_also_ordered_newest_first(storage):
    r1 = make_run(function="train_model")
    storage.save(r1)
    time.sleep(0.01)
    r2 = make_run(function="train_model")
    storage.save(r2)

    results = storage.list_by_function("train_model")

    assert results[0].run_id == r2.run_id
    assert results[1].run_id == r1.run_id

def test_save_empty_metrics_and_inputs(storage):
    run = make_run(inputs={}, metrics={})
    storage.save(run)
    retrieved = storage.get_by_id(run.run_id)
    assert retrieved.inputs == {}
    assert retrieved.metrics == {}

def test_save_unicode_chars(storage):
    run = make_run(inputs={"text": "😊"}, metrics={"loss": 0.1})
    storage.save(run)
    retrieved = storage.get_by_id(run.run_id)
    assert retrieved.inputs["text"] == "😊"

def test_get_by_id_weird_chars(storage):
    assert storage.get_by_id("id-with-'quotes'-and-\\-") is None