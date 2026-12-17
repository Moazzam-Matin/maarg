"""Tests for the top-level convenience layer (get_runs, and storage-aware
top_n / best_run / filter_runs)."""

import maarg
from maarg import best_run, filter_runs, get_runs, get_trace, top_n
from maarg._models import Run
from maarg.storage._sqlite import SQLiteStorage


def make_run(**overrides):
    defaults = {
        "function": "train_model",
        "experiment": "my-experiment",
        "inputs": {"lr": 0.01},
        "metrics": {"accuracy": 0.9},
    }
    defaults.update(overrides)
    return Run(**defaults)


def seed(storage, runs):
    for r in runs:
        storage.save(r)
    return runs


def test_get_runs_with_no_filters_returns_everything(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")
    r1, r2 = make_run(function="a"), make_run(function="b")
    seed(storage, [r1, r2])
    result = get_runs(storage=storage)
    assert {r.run_id for r in result} == {r1.run_id, r2.run_id}


def test_get_runs_filters_by_function(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")
    r1, r2 = make_run(function="a"), make_run(function="b")
    seed(storage, [r1, r2])
    assert [r.run_id for r in get_runs(function="a", storage=storage)] == [r1.run_id]


def test_get_runs_filters_by_experiment(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")
    r1, r2 = make_run(experiment="exp-a"), make_run(experiment="exp-b")
    seed(storage, [r1, r2])
    assert [r.run_id for r in get_runs(experiment="exp-a", storage=storage)] == [r1.run_id]


def test_get_runs_combines_function_and_experiment_filters(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")
    r1 = make_run(function="a", experiment="exp-a")
    r2 = make_run(function="a", experiment="exp-b")
    r3 = make_run(function="b", experiment="exp-a")
    seed(storage, [r1, r2, r3])
    result = get_runs(function="a", experiment="exp-a", storage=storage)
    assert [r.run_id for r in result] == [r1.run_id]


def test_top_n_auto_fetches_from_storage_when_runs_not_given(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")
    r1, r2 = make_run(metrics={"accuracy": 0.7}), make_run(metrics={"accuracy": 0.95})
    seed(storage, [r1, r2])
    assert top_n(metric="accuracy", n=1, storage=storage) == [r2]


def test_top_n_still_accepts_an_explicit_runs_list():
    r1, r2 = make_run(metrics={"accuracy": 0.7}), make_run(metrics={"accuracy": 0.95})
    assert top_n([r1, r2], metric="accuracy", n=1) == [r2]


def test_best_run_auto_fetches_from_storage(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")
    r1, r2 = make_run(metrics={"accuracy": 0.7}), make_run(metrics={"accuracy": 0.95})
    seed(storage, [r1, r2])
    assert best_run(metric="accuracy", storage=storage) == r2


def test_filter_runs_auto_fetches_from_storage(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")
    r1, r2 = make_run(experiment="exp-a"), make_run(experiment="exp-b")
    seed(storage, [r1, r2])
    assert filter_runs(experiment="exp-a", storage=storage) == [r1]


def test_filter_runs_by_tags(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "tags.db")

    r1 = make_run(run_id="1", tags=("training",))
    r2 = make_run(run_id="2", tags=("baseline",))
    r3 = make_run(run_id="3", tags=("training", "baseline"))

    seed(storage, [r1, r2, r3])

    result = filter_runs(
        storage=storage,
        tags=["training", "baseline"],
    )

    assert result == [r3]


def test_query_is_no_longer_a_confusing_top_level_attribute():
    """Regression test for the maarg.query collision found during dogfooding —
    internal modules are now underscore-prefixed and shouldn't surface here."""
    assert "query" not in dir(maarg)


def test_get_trace_returns_root_with_multiple_children(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")

    root = make_run(run_id="root", timestamp="2026-01-01T00:00:00")
    child1 = make_run(
        run_id="child-1",
        parent_run_id="root",
        timestamp="2026-01-01T00:01:00",
    )
    child2 = make_run(
        run_id="child-2",
        parent_run_id="root",
        timestamp="2026-01-01T00:02:00",
    )
    seed(storage, [root, child2, child1])

    trace = get_trace("root", storage=storage)

    assert trace.run == root
    assert [child.run.run_id for child in trace.children] == [
        "child-1",
        "child-2",
    ]


def test_get_trace_reconstructs_nested_hierarchy(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")

    root = make_run(run_id="root")
    child = make_run(run_id="child", parent_run_id="root")
    grandchild = make_run(run_id="grandchild", parent_run_id="child")
    seed(storage, [root, child, grandchild])

    trace = get_trace("root", storage=storage)

    assert trace.children[0].run == child
    assert trace.children[0].children[0].run == grandchild


def test_get_trace_can_start_from_child(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")

    root = make_run(run_id="root")
    child = make_run(run_id="child", parent_run_id="root")
    grandchild = make_run(run_id="grandchild", parent_run_id="child")
    seed(storage, [root, child, grandchild])

    trace = get_trace("child", storage=storage)

    assert trace.run == child
    assert trace.children[0].run == grandchild


def test_get_trace_returns_leaf_and_none_for_unknown_id(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")

    leaf = make_run(run_id="leaf")
    seed(storage, [leaf])

    trace = get_trace("leaf", storage=storage)

    assert trace.run == leaf
    assert trace.children == ()
    assert get_trace("missing", storage=storage) is None


def test_get_trace_handles_child_saved_before_parent(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")

    root = make_run(run_id="root")
    child = make_run(run_id="child", parent_run_id="root")

    seed(storage, [child, root])

    trace = get_trace("root", storage=storage)

    assert trace.run == root
    assert len(trace.children) == 1
    assert trace.children[0].run == child


def test_get_trace_includes_failed_child_run(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")

    root = make_run(run_id="root")
    failed_child = make_run(
        run_id="failed-child",
        parent_run_id="root",
        other={
            "status": "failed",
            "error_type": "ValueError",
            "error_message": "Invalid input",
        },
    )
    seed(storage, [root, failed_child])

    trace = get_trace("root", storage=storage)

    assert len(trace.children) == 1
    assert trace.children[0].run == failed_child
    assert trace.children[0].run.other["status"] == "failed"


def test_get_trace_handles_cycle_without_infinite_recursion(tmp_path):
    storage = SQLiteStorage(db_path=tmp_path / "t.db")

    run_a = make_run(run_id="a", parent_run_id="b")
    run_b = make_run(run_id="b", parent_run_id="a")
    seed(storage, [run_a, run_b])

    trace = get_trace("a", storage=storage)

    assert trace.run == run_a
    assert len(trace.children) == 1
    assert trace.children[0].run == run_b
    assert trace.children[0].children == ()