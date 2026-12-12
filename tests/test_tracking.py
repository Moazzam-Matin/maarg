"""Tests for the @track decorator module."""

import asyncio
import inspect
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context

import pytest

import maarg._tracking as tracking_module
from maarg._exceptions import MaargTrackingError, MaargTrackingWarning
from maarg._tracking import track
from maarg.storage._sqlite import SQLiteStorage


@pytest.fixture
def storage(tmp_path):
    return SQLiteStorage(db_path=tmp_path / "test_tracking.db")


class FailingStorage:
    def save(self, run):
        raise RuntimeError("storage is unavailable")


def test_track_bare_decorator_records_run(storage):
    @track(storage=storage)
    def compute_loss(learning_rate=0.01):
        return {"loss": 0.05}

    result = compute_loss(learning_rate=0.02)

    assert result == {"loss": 0.05}

    runs = storage.list_by_function("compute_loss")
    assert len(runs) == 1
    run = runs[0]
    assert run.function == "compute_loss"
    assert run.experiment == "compute_loss"  # defaults to function name
    assert run.inputs == {"learning_rate": 0.02}
    assert run.metrics == {"loss": 0.05}
    assert run.duration_sec >= 0.0


def test_track_restores_parent_context_after_child(storage):
    @track(storage=storage)
    def child_task():
        return {"result": 1}

    @track(storage=storage)
    def parent_task():
        child_task()
        child_task()
        return {"result": 2}

    parent_task()

    parent_run = storage.list_by_function("parent_task")[0]
    child_runs = storage.list_by_function("child_task")

    assert len(child_runs) == 2

    for child_run in child_runs:
        assert child_run.parent_run_id == parent_run.run_id


def test_track_records_parent_child_relationship(storage):
    @track(storage=storage)
    def child_task():
        return {"child_metric": 0.95}

    @track(storage=storage)
    def parent_task():
        child_task()
        return {"parent_metric": 0.90}

    parent_task()

    parent_runs = storage.list_by_function("parent_task")
    child_runs = storage.list_by_function("child_task")

    assert len(parent_runs) == 1
    assert len(child_runs) == 1

    parent_run = parent_runs[0]
    child_run = child_runs[0]

    assert parent_run.parent_run_id is None
    assert child_run.parent_run_id == parent_run.run_id


def test_track_records_async_parent_child_relationship(storage):
    @track(storage=storage)
    async def child_task():
        return {"child_metric": 0.95}

    @track(storage=storage)
    async def parent_task():
        await child_task()
        return {"parent_metric": 0.90}

    asyncio.run(parent_task())

    parent_run = storage.list_by_function("parent_task")[0]
    child_run = storage.list_by_function("child_task")[0]

    assert parent_run.parent_run_id is None
    assert child_run.parent_run_id == parent_run.run_id


def test_track_records_sync_parent_async_child_relationship(storage):
    @track(storage=storage)
    async def child_task():
        return {"child_metric": 0.95}

    @track(storage=storage)
    def parent_task():
        asyncio.run(child_task())
        return {"parent_metric": 0.90}

    parent_task()

    parent_run = storage.list_by_function("parent_task")[0]
    child_run = storage.list_by_function("child_task")[0]

    assert child_run.parent_run_id == parent_run.run_id


def test_track_records_async_parent_sync_child_relationship(storage):
    @track(storage=storage)
    def child_task():
        return {"child_metric": 0.95}

    @track(storage=storage)
    async def parent_task():
        child_task()
        return {"parent_metric": 0.90}

    asyncio.run(parent_task())

    parent_run = storage.list_by_function("parent_task")[0]
    child_run = storage.list_by_function("child_task")[0]

    assert child_run.parent_run_id == parent_run.run_id


def test_track_isolates_concurrent_async_parent_contexts(storage):
    @track(storage=storage)
    async def child_task():
        await asyncio.sleep(0.01)
        return {"result": 1}

    @track(storage=storage)
    async def parent_task(task_id):
        await child_task()
        return {"task_id": task_id}

    async def run_tasks():
        await asyncio.gather(
            parent_task("parent_a"),
            parent_task("parent_b"),
        )

    asyncio.run(run_tasks())

    parent_runs = storage.list_by_function("parent_task")
    child_runs = storage.list_by_function("child_task")

    assert len(parent_runs) == 2
    assert len(child_runs) == 2

    parent_ids = {run.run_id for run in parent_runs}
    child_parent_ids = {run.parent_run_id for run in child_runs}

    assert None not in child_parent_ids
    assert child_parent_ids == parent_ids


def test_track_restores_parent_context_after_child_exception(storage):
    @track(storage=storage)
    def child(value):
        if value == "bad":
            raise ValueError("child failed")
        return value

    @track(storage=storage)
    def parent():
        try:
            child("bad")
        except ValueError:
            pass

        child("good")

    parent()

    parent_runs = storage.list_by_function("parent")
    child_runs = storage.list_by_function("child")

    parent_run = parent_runs[0]

    assert len(child_runs) == 2
    assert all(run.parent_run_id == parent_run.run_id for run in child_runs)


def test_track_clears_parent_context_after_parent_exception(storage):
    @track(storage=storage)
    def failing_parent():
        raise RuntimeError("parent failed")

    @track(storage=storage)
    def standalone():
        return "success"

    with pytest.raises(RuntimeError, match="parent failed"):
        failing_parent()

    standalone()

    parent_run = storage.list_by_function("failing_parent")[0]
    standalone_run = storage.list_by_function("standalone")[0]

    assert parent_run.parent_run_id is None
    assert standalone_run.parent_run_id is None


def test_track_restores_async_context_after_exceptions(storage):
    @track(storage=storage)
    async def child(value):
        if value == "bad":
            raise ValueError("child failed")
        return value

    @track(storage=storage)
    async def failing_parent():
        try:
            await child("bad")
        except ValueError:
            pass

        await child("good")

        raise RuntimeError("parent failed")

    @track(storage=storage)
    async def standalone():
        return "success"

    async def run_scenario():
        with pytest.raises(RuntimeError, match="parent failed"):
            await failing_parent()

        await standalone()

    asyncio.run(run_scenario())

    parent_run = storage.list_by_function("failing_parent")[0]
    standalone_run = storage.list_by_function("standalone")[0]
    child_runs = storage.list_by_function("child")

    assert len(child_runs) == 2
    assert all(run.parent_run_id == parent_run.run_id for run in child_runs)
    assert parent_run.parent_run_id is None
    assert standalone_run.parent_run_id is None


def test_track_thread_pool_does_not_implicitly_propagate_context(storage):
    @track(storage=storage)
    def child():
        return "child result"

    @track(storage=storage)
    def parent():
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(child)
            future.result()

    parent()

    parent_run = storage.list_by_function("parent")[0]
    child_run = storage.list_by_function("child")[0]

    assert parent_run.parent_run_id is None
    assert child_run.parent_run_id is None


def test_track_thread_pool_with_explicit_context_propagation(storage):
    @track(storage=storage)
    def child():
        return "child result"

    @track(storage=storage)
    def parent():
        with ThreadPoolExecutor(max_workers=1) as executor:
            context = copy_context()
            future = executor.submit(context.run, child)
            future.result()

    parent()

    parent_run = storage.list_by_function("parent")[0]
    child_run = storage.list_by_function("child")[0]

    assert parent_run.parent_run_id is None
    assert child_run.parent_run_id == parent_run.run_id


def test_track_thread_pool_isolates_concurrent_parent_contexts(storage):
    @track(storage=storage)
    def child():
        return "child result"

    @track(storage=storage)
    def parent(value):
        with ThreadPoolExecutor(max_workers=2) as executor:
            context = copy_context()
            future = executor.submit(context.run, child)
            future.result()

        return value

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(parent, "parent_a"),
            executor.submit(parent, "parent_b"),
        ]

        for future in futures:
            future.result()

    parent_runs = storage.list_by_function("parent")
    child_runs = storage.list_by_function("child")

    parent_ids = {run.run_id for run in parent_runs}
    child_parent_ids = {run.parent_run_id for run in child_runs}

    assert len(parent_runs) == 2
    assert len(child_runs) == 2
    assert child_parent_ids == parent_ids


def test_tracking_save_failure_does_not_replace_success_result():
    @track(storage=FailingStorage())
    def compute():
        return {"accuracy": 0.95}

    with pytest.warns(
    MaargTrackingWarning,
    match="Failed to save tracking data",
):
        result = compute()

    assert result == {"accuracy": 0.95}


def test_tracking_save_failure_raises_in_strict_mode():
    @track(storage=FailingStorage(), strict=True)
    def compute():
        return {"accuracy": 0.95}

    with pytest.raises(MaargTrackingError) as exc_info:
        compute()

    assert "Failed to save tracking data" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, RuntimeError)
    assert str(exc_info.value.__cause__) == "storage is unavailable"


def test_tracking_save_failure_preserves_original_exception():
    @track(storage=FailingStorage(), strict=True)
    def compute():
        raise ValueError("original function error")

    with pytest.warns(
        MaargTrackingWarning,
        match="Failed to save tracking data",
    ), pytest.raises(ValueError, match="original function error"):
        compute()


def test_track_strict_defaults_to_false():
    @track(storage=FailingStorage())
    def compute():
        return 42

    with pytest.warns(
        MaargTrackingWarning,
        match="Failed to save tracking data",
    ):
        result = compute()

    assert result == 42


def test_track_with_custom_experiment_and_limits(storage):
    class LargeDataset:
        pass

    @track(
        experiment="exp-custom",
        storage=storage,
        max_scalar_bytes=50,
    )
    def train(epochs, dataset, desc):
        return {"accuracy": 0.98, "status": "done"}

    train(10, LargeDataset(), desc="x" * 60)

    runs = storage.list_by_experiment("exp-custom")
    assert len(runs) == 1
    run = runs[0]
    assert run.inputs == {"epochs": 10}
    assert run.capture_info == {
        "omitted_inputs": {
            "dataset": "unsupported_type",
            "desc": "exceeds_max_scalar_bytes",
        }
    }
    assert run.metrics == {"accuracy": 0.98, "status": "done"}
    assert run.other == {}


def test_track_records_omitted_outputs(storage):
    @track(storage=storage)
    def generate_response():
        return {
            "accuracy": 0.95,
            "response": "x" * (32 * 1024 + 1),
        }

    generate_response()

    runs = storage.list_by_function("generate_response")
    assert len(runs) == 1

    run = runs[0]
    assert run.metrics == {"accuracy": 0.95}
    assert run.capture_info == {
        "omitted_outputs": {
            "response": "exceeds_max_scalar_bytes",
        }
    }


def test_track_records_omitted_inputs_and_outputs(storage):
    @track(storage=storage)
    def generate_response(dataset):
        return {
            "response": "x" * (32 * 1024 + 1),
        }

    generate_response(
        dataset="y" * (32 * 1024 + 1),
    )

    runs = storage.list_by_function("generate_response")
    assert len(runs) == 1

    run = runs[0]

    assert run.capture_info == {
        "omitted_inputs": {
            "dataset": "exceeds_max_scalar_bytes",
        },
        "omitted_outputs": {
            "response": "exceeds_max_scalar_bytes",
        },
    }


def test_track_preserves_nested_dictionary_after_sqlite_round_trip(storage):
    expected = {
        "precision": 0.91,
        "recall": 0.87,
        "details": {
            "per_class": [0.89, 0.93],
            "converged": True,
            "checkpoint": None,
        },
    }

    @track(storage=storage)
    def train_model():
        return expected

    train_model()

    runs = storage.list_by_function("train_model")

    assert len(runs) == 1
    assert runs[0].metrics == expected

def test_track_captures_exception_and_reraises(storage):
    @track(storage=storage, experiment="crash-test")
    def faulty_function(x=5, dataset=None):
        raise ValueError("Something went wrong")

    with pytest.raises(ValueError, match="Something went wrong"):
        faulty_function(x=10, dataset="x" * (32 * 1024 + 1))

    runs = storage.list_by_experiment("crash-test")
    assert len(runs) == 1
    run = runs[0]
    assert run.capture_info == {
        "omitted_inputs": {
            "dataset": "exceeds_max_scalar_bytes",
        }
    }
    assert run.metrics == {}
    assert run.other == {
        "status": "failed",
        "error_type": "ValueError",
        "error_message": "Something went wrong",
    }


def test_track_preserves_function_metadata():
    @track
    def sample_function():
        """Sample docstring."""
        return 42

    assert sample_function.__name__ == "sample_function"
    assert sample_function.__doc__ == "Sample docstring."


def test_track_experiment_defaults_to_function_name_not_shared_across_functions(storage):
    """Two different functions, both bare @track, should NOT collide under
    a shared 'default' experiment label — each gets its own function name."""

    @track(storage=storage)
    def func_a():
        return 1

    @track(storage=storage)
    def func_b():
        return 2

    func_a()
    func_b()

    assert storage.list_by_experiment("func_a")[0].function == "func_a"
    assert storage.list_by_experiment("func_b")[0].function == "func_b"

def test_track_save_failure_strict_false_preserves_original_exception():
    @track(storage=FailingStorage(), strict=False)
    def compute():
        raise ValueError("original error")

    with pytest.warns(MaargTrackingWarning, match="Failed to save tracking data"), \
         pytest.raises(ValueError, match="original error"):
        compute()

def test_track_returns_non_dict_scalar(storage):
    @track(storage=storage)
    def compute_scalar():
        return 42

    result = compute_scalar()
    assert result == 42
    runs = storage.list_by_function("compute_scalar")
    assert runs[0].metrics == {"result": 42}


def test_track_records_async_function(storage):
    @track(storage=storage)
    async def compute_loss(learning_rate=0.01):
        return {"loss": 0.05}

    result = asyncio.run(compute_loss(learning_rate=0.02))

    assert result == {"loss": 0.05}

    runs = storage.list_by_function("compute_loss")
    assert len(runs) == 1

    run = runs[0]
    assert run.inputs == {"learning_rate": 0.02}
    assert run.metrics == {"loss": 0.05}
    assert run.duration_sec >= 0.0


def test_track_records_async_function_exception(storage):
    @track(storage=storage)
    async def failing_task():
        raise ValueError("Async task failed")

    with pytest.raises(ValueError, match="Async task failed"):
        asyncio.run(failing_task())

    runs = storage.list_by_function("failing_task")
    assert len(runs) == 1

    run = runs[0]
    assert run.other["status"] == "failed"
    assert run.other["error_type"] == "ValueError"
    assert run.other["error_message"] == "Async task failed"
    assert run.duration_sec >= 0.0


def test_track_preserves_async_function_metadata(storage):
    @track(storage=storage)
    async def compute():
        """Calculate something."""
        return {"result": 42}

    assert inspect.iscoroutinefunction(compute)
    assert compute.__name__ == "compute"
    assert compute.__doc__ == "Calculate something."



def test_capture_failure_strict_false_preserves_result(storage, monkeypatch):
    def failing_split_output(*args, **kwargs):
        raise RuntimeError("capture failed")

    monkeypatch.setattr(
        tracking_module,
        "split_output",
        failing_split_output,
    )

    @track(storage=storage, strict=False)
    def compute():
        return {"accuracy": 0.95}

    with pytest.warns(MaargTrackingWarning, match="Failed to capture output"):
        result = compute()

    assert result == {"accuracy": 0.95}


def test_capture_failure_strict_true_raises_tracking_error(storage, monkeypatch):
    def failing_split_output(*args, **kwargs):
        raise RuntimeError("capture failed")

    monkeypatch.setattr(
        tracking_module,
        "split_output",
        failing_split_output,
    )

    @track(storage=storage, strict=True)
    def compute():
        return {"accuracy": 0.95}

    with pytest.raises(MaargTrackingError) as exc_info:
        compute()

    assert "Failed to capture output" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, RuntimeError)
    assert str(exc_info.value.__cause__) == "capture failed"


def test_capture_failure_does_not_replace_function_exception(storage, monkeypatch):
    def failing_split_output(*args, **kwargs):
        raise RuntimeError("capture failed")

    monkeypatch.setattr(
        tracking_module,
        "split_output",
        failing_split_output,
    )

    @track(storage=storage, strict=True)
    def compute():
        raise ValueError("original function error")

    with pytest.raises(ValueError, match="original function error"):
        compute()


def test_async_capture_failure_strict_false_preserves_result(storage, monkeypatch):
    def failing_split_output(*args, **kwargs):
        raise RuntimeError("capture failed")

    monkeypatch.setattr(
        tracking_module,
        "split_output",
        failing_split_output,
    )

    @track(storage=storage, strict=False)
    async def compute():
        return {"accuracy": 0.95}

    with pytest.warns(MaargTrackingWarning, match="Failed to capture output"):
        result = asyncio.run(compute())

    assert result == {"accuracy": 0.95}

    runs = storage.list_by_function("compute")
    assert len(runs) == 1
    assert runs[0].metrics == {}
    assert runs[0].other == {}