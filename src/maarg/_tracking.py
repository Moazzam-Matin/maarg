"""
Decorator module for maarg.

Provides the @track decorator to automatically inspect function parameters,
filter inputs, time execution, split outputs into metrics and artifacts,
and persist the resulting Run to a storage backend.
"""

from __future__ import annotations

import asyncio
import functools
import inspect
import sys
import time
import uuid
import warnings
from contextvars import ContextVar
from pathlib import Path
from typing import Any, Callable, TypeVar, overload

from maarg._capture import (
    DEFAULT_MAX_COLLECTION_LENGTH,
    DEFAULT_MAX_SCALAR_BYTES,
    filter_inputs,
    split_output,
)
from maarg._exceptions import MaargTrackingError, MaargTrackingWarning
from maarg._models import Run
from maarg.storage._base import StorageBackend
from maarg.storage._sqlite import SQLiteStorage

F = TypeVar("F", bound=Callable[..., Any])

_DEFAULT_STORAGE: StorageBackend | None = None
_current_run_id: ContextVar[str | None] = ContextVar(
    "maarg_current_run_id",
    default=None,
)


def _get_default_storage() -> StorageBackend:
    """Lazy singleton initializer for the default SQLite storage backend."""
    global _DEFAULT_STORAGE
    if _DEFAULT_STORAGE is None:
        _DEFAULT_STORAGE = SQLiteStorage()
    return _DEFAULT_STORAGE


@overload
def track(_func: F) -> F: ...


@overload
def track(
    _func: None = None,
    *,
    experiment: str | None = None,
    storage: StorageBackend | None = None,
    artifacts_dir: str | Path = Path(".maarg") / "artifacts",
    max_scalar_bytes: int = DEFAULT_MAX_SCALAR_BYTES,
    max_collection_length: int = DEFAULT_MAX_COLLECTION_LENGTH,
    strict: bool = False,
) -> Callable[[F], F]: ...


def track(
    _func: F | None = None,
    *,
    experiment: str | None = None,
    storage: StorageBackend | None = None,
    artifacts_dir: str | Path = Path(".maarg") / "artifacts",
    max_scalar_bytes: int = DEFAULT_MAX_SCALAR_BYTES,
    max_collection_length: int = DEFAULT_MAX_COLLECTION_LENGTH,
    strict: bool = False,
) -> Any:
    """
    Decorator to track function execution, parameters, metrics, and artifacts.

    Usage:
        @track
        def train(lr=0.01, epochs=10):
            return {"accuracy": 0.95}

        @track(experiment="resnet-50", max_scalar_bytes=2000)
        def evaluate(model, dataset):
            return {"loss": 0.12}

    `experiment` defaults to the wrapped function's own name if not given.
    """

    def decorator(func: F) -> F:
        # Resolved once, at decoration time — the function's name and
        # signature never change between calls, so no need to redo this
        # work on every invocation.
        resolved_experiment = experiment if experiment is not None else func.__name__
        sig = inspect.signature(func)
        is_async_generator = inspect.isasyncgenfunction(func)
        is_generator = inspect.isgeneratorfunction(func)
        is_async = inspect.iscoroutinefunction(func)

        def prepare_run(
            args: tuple[Any, ...],
            kwargs: dict[str, Any],
        ) -> tuple[
            StorageBackend,
            str,
            str | None,
            Path,
            dict[str, Any],
            dict[str, str],
        ]:
            backend = storage if storage is not None else _get_default_storage()

            run_id = str(uuid.uuid4())
            parent_run_id = _current_run_id.get()
            run_artifacts_dir = Path(artifacts_dir) / run_id

            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()

            filtered_inputs, omitted_inputs = filter_inputs(
                bound.arguments,
                max_scalar_bytes=max_scalar_bytes,
                max_collection_length=max_collection_length,
            )

            return (
                backend,
                run_id,
                parent_run_id,
                run_artifacts_dir,
                filtered_inputs,
                omitted_inputs,
            )

        def create_stream_info() -> dict[str, Any]:
            return {
                "chunk_count": 0,
                "total_bytes": 0,
                "status": "completed",
                "preview": [],
            }

        def update_stream_info(stream_info: dict[str, Any], chunk: Any) -> None:
            """Update bounded stream metadata without disrupting user iteration."""
            stream_info["chunk_count"] += 1

            if isinstance(chunk, str):
                # Count only strings that can be represented as valid UTF-8.
                # An unpaired surrogate is still a yielded chunk, but has no
                # valid UTF-8 byte length and must not break the user's stream.
                try:
                    encoded = chunk.encode("utf-8")
                except UnicodeEncodeError:
                    return

                stream_info["total_bytes"] += len(encoded)

                if len(stream_info["preview"]) < max_collection_length:
                    preview = encoded[:max_scalar_bytes].decode(
                        "utf-8",
                        errors="ignore",
                    )
                    stream_info["preview"].append(preview)

            elif isinstance(chunk, bytes):
                stream_info["total_bytes"] += len(chunk)

        def record_failed_run(
            backend: StorageBackend,
            run_id: str,
            parent_run_id: str | None,
            filtered_inputs: dict[str, Any],
            omitted_inputs: dict[str, str],
            exc: BaseException,
            duration_sec: float,
            stream_info: dict[str, Any] | None = None,
        ) -> None:
            failed_run = Run(
                run_id=run_id,
                function=func.__name__,
                experiment=resolved_experiment,
                inputs=filtered_inputs,
                duration_sec=duration_sec,
                parent_run_id=parent_run_id,
                capture_info={
                    **({"omitted_inputs": omitted_inputs} if omitted_inputs else {}),
                    **({"stream": stream_info} if stream_info is not None else {}),
                },
                other={
                    "status": "failed",
                    "error_type": type(exc).__name__,
                    "error_message": str(exc),
                },
            )

            try:
                backend.save(failed_run)
            except Exception as tracking_exc:  # noqa: BLE001
                warnings.warn(
                    f"Failed to save tracking data for run {run_id}: {tracking_exc}",
                    MaargTrackingWarning,
                    stacklevel=2,
                )

        def record_successful_run(
            backend: StorageBackend,
            run_id: str,
            parent_run_id: str | None,
            run_artifacts_dir: Path,
            filtered_inputs: dict[str, Any],
            omitted_inputs: dict[str, str],
            result: Any,
            duration_sec: float,
            stream_info: dict[str, Any] | None = None,
        ) -> None:
            try:
                metrics, artifacts, other, omitted_outputs = split_output(
                    result,
                    run_artifacts_dir,
                )
            except Exception as capture_exc:
                if strict:
                    raise MaargTrackingError(
                        f"Failed to capture output for run {run_id}"
                    ) from capture_exc

                warnings.warn(
                    f"Failed to capture output for run {run_id}: {capture_exc}",
                    MaargTrackingWarning,
                    stacklevel=2,
                )

                metrics, artifacts, other, omitted_outputs = {}, [], {}, {}

            if stream_info is not None:
                other["status"] = stream_info["status"]

            successful_run = Run(
                run_id=run_id,
                function=func.__name__,
                experiment=resolved_experiment,
                inputs=filtered_inputs,
                metrics=metrics,
                artifacts=artifacts,
                other=other,
                duration_sec=duration_sec,
                parent_run_id=parent_run_id,
                capture_info={
                    **({"omitted_inputs": omitted_inputs} if omitted_inputs else {}),
                    **({"omitted_outputs": omitted_outputs} if omitted_outputs else {}),
                    **({"stream": stream_info} if stream_info is not None else {}),
                },
            )

            try:
                backend.save(successful_run)
            except Exception as tracking_exc:
                if strict:
                    raise MaargTrackingError(
                        f"Failed to save tracking data for run {run_id}"
                    ) from tracking_exc

                warnings.warn(
                    f"Failed to save tracking data for run {run_id}: {tracking_exc}",
                    MaargTrackingWarning,
                    stacklevel=2,
                )

        @functools.wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            (
                backend,
                run_id,
                parent_run_id,
                run_artifacts_dir,
                filtered_inputs,
                omitted_inputs,
            ) = prepare_run(args, kwargs)

            token = _current_run_id.set(run_id)

            try:
                start_time = time.perf_counter()
                try:
                    result = await func(*args, **kwargs)
                except Exception as exc:
                    duration_sec = time.perf_counter() - start_time
                    record_failed_run(
                        backend,
                        run_id,
                        parent_run_id,
                        filtered_inputs,
                        omitted_inputs,
                        exc,
                        duration_sec,
                    )
                    raise

                duration_sec = time.perf_counter() - start_time
                record_successful_run(
                    backend,
                    run_id,
                    parent_run_id,
                    run_artifacts_dir,
                    filtered_inputs,
                    omitted_inputs,
                    result,
                    duration_sec,
                )

                return result
            finally:
                _current_run_id.reset(token)

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            (
                backend,
                run_id,
                parent_run_id,
                run_artifacts_dir,
                filtered_inputs,
                omitted_inputs,
            ) = prepare_run(args, kwargs)

            token = _current_run_id.set(run_id)

            try:
                start_time = time.perf_counter()
                try:
                    result = func(*args, **kwargs)
                except Exception as exc:
                    duration_sec = time.perf_counter() - start_time
                    record_failed_run(
                        backend,
                        run_id,
                        parent_run_id,
                        filtered_inputs,
                        omitted_inputs,
                        exc,
                        duration_sec,
                    )
                    raise

                duration_sec = time.perf_counter() - start_time

                record_successful_run(
                    backend,
                    run_id,
                    parent_run_id,
                    run_artifacts_dir,
                    filtered_inputs,
                    omitted_inputs,
                    result,
                    duration_sec,
                )

                return result
            finally:
                _current_run_id.reset(token)

        @functools.wraps(func)
        def generator_wrapper(*args: Any, **kwargs: Any):
            (
                backend,
                run_id,
                parent_run_id,
                run_artifacts_dir,
                filtered_inputs,
                omitted_inputs,
            ) = prepare_run(args, kwargs)

            generator = func(*args, **kwargs)
            stream_info = create_stream_info()

            # Generator execution starts on first iteration, not when the
            # generator object is created.
            start_time = time.perf_counter()

            final_value = None
            first = True
            sent_value = None
            pending_exception = None
            close_requested = False

            try:
                while True:
                    token = _current_run_id.set(run_id)

                    try:
                        if pending_exception is not None:
                            _exc_type, exc_value, exc_traceback = pending_exception
                            if exc_value is None:
                                raise RuntimeError("Missing exception to forward")
                            chunk = generator.throw(
                                exc_value.with_traceback(exc_traceback)
                            )
                        elif first:
                            chunk = next(generator)
                        else:
                            chunk = generator.send(sent_value)

                    except StopIteration as stop:
                        final_value = stop.value
                        break

                    finally:
                        _current_run_id.reset(token)

                    # A generator must not yield after receiving GeneratorExit.
                    if close_requested:
                        raise RuntimeError("generator ignored GeneratorExit")

                    update_stream_info(stream_info, chunk)

                    try:
                        sent_value = yield chunk
                        first = False
                        pending_exception = None

                    # Forward exceptions injected by the caller to the
                    # underlying generator, preserving their traceback.
                    except BaseException:  # noqa: BLE001
                        pending_exception = sys.exc_info()
                        sent_value = None
                        first = False

                        if isinstance(pending_exception[1], GeneratorExit):
                            close_requested = True

            except GeneratorExit:
                stream_info["status"] = "closed_early"
                duration_sec = time.perf_counter() - start_time

                record_successful_run(
                    backend,
                    run_id,
                    parent_run_id,
                    run_artifacts_dir,
                    filtered_inputs,
                    omitted_inputs,
                    None,
                    duration_sec,
                    stream_info,
                )
                raise

            except Exception as exc:
                stream_info["status"] = "failed"
                duration_sec = time.perf_counter() - start_time

                record_failed_run(
                    backend,
                    run_id,
                    parent_run_id,
                    filtered_inputs,
                    omitted_inputs,
                    exc,
                    duration_sec,
                    stream_info,
                )
                raise

            else:
                stream_info["status"] = (
                    "closed_early" if close_requested else "completed"
                )
                duration_sec = time.perf_counter() - start_time

                record_successful_run(
                    backend,
                    run_id,
                    parent_run_id,
                    run_artifacts_dir,
                    filtered_inputs,
                    omitted_inputs,
                    final_value,
                    duration_sec,
                    stream_info,
                )
                return final_value

        @functools.wraps(func)
        async def async_generator_wrapper(*args: Any, **kwargs: Any):
            (
                backend,
                run_id,
                parent_run_id,
                run_artifacts_dir,
                filtered_inputs,
                omitted_inputs,
            ) = prepare_run(args, kwargs)

            generator = func(*args, **kwargs)
            stream_info = create_stream_info()

            # Async-generator execution starts on first iteration, not when
            # the async-generator object is created.
            start_time = time.perf_counter()

            first = True
            sent_value = None
            pending_exception = None

            try:
                while True:
                    token = _current_run_id.set(run_id)

                    try:
                        if pending_exception is not None:
                            _exc_type, exc_value, exc_traceback = pending_exception
                            if exc_value is None:
                                raise RuntimeError("Missing exception to forward")
                            chunk = await generator.athrow(
                                exc_value.with_traceback(exc_traceback)
                            )
                        elif first:
                            chunk = await generator.__anext__()
                        else:
                            chunk = await generator.asend(sent_value)

                    except StopAsyncIteration:
                        break

                    finally:
                        _current_run_id.reset(token)

                    update_stream_info(stream_info, chunk)

                    try:
                        sent_value = yield chunk
                        first = False
                        pending_exception = None

                    except GeneratorExit:
                        raise

                    except BaseException:  # noqa: BLE001
                        # Forward exceptions injected by the consumer.
                        pending_exception = sys.exc_info()
                        sent_value = None
                        first = False

            except GeneratorExit:
                cleanup_error: BaseException | None = None
                token = _current_run_id.set(run_id)
                try:
                    await generator.aclose()
                except BaseException as exc:  # noqa: BLE001
                    cleanup_error = exc
                finally:
                    _current_run_id.reset(token)

                duration_sec = time.perf_counter() - start_time

                if cleanup_error is not None:
                    stream_info["status"] = "failed"
                    record_failed_run(
                        backend,
                        run_id,
                        parent_run_id,
                        filtered_inputs,
                        omitted_inputs,
                        cleanup_error,
                        duration_sec,
                        stream_info,
                    )
                    raise cleanup_error

                stream_info["status"] = "closed_early"
                record_successful_run(
                    backend,
                    run_id,
                    parent_run_id,
                    run_artifacts_dir,
                    filtered_inputs,
                    omitted_inputs,
                    None,
                    duration_sec,
                    stream_info,
                )
                raise

            except asyncio.CancelledError as exc:
                cleanup_error = None
                token = _current_run_id.set(run_id)
                try:
                    await generator.aclose()
                except BaseException as close_exc:  # noqa: BLE001
                    cleanup_error = close_exc
                finally:
                    _current_run_id.reset(token)

                duration_sec = time.perf_counter() - start_time

                if cleanup_error is not None:
                    warnings.warn(
                        "Async generator cleanup failed after cancellation: "
                        f"{cleanup_error}",
                        MaargTrackingWarning,
                        stacklevel=2,
                    )

                stream_info["status"] = "failed"
                record_failed_run(
                    backend,
                    run_id,
                    parent_run_id,
                    filtered_inputs,
                    omitted_inputs,
                    exc,
                    duration_sec,
                    stream_info,
                )
                raise

            except Exception as exc:
                stream_info["status"] = "failed"
                duration_sec = time.perf_counter() - start_time

                record_failed_run(
                    backend,
                    run_id,
                    parent_run_id,
                    filtered_inputs,
                    omitted_inputs,
                    exc,
                    duration_sec,
                    stream_info,
                )
                raise

            else:
                stream_info["status"] = "completed"
                duration_sec = time.perf_counter() - start_time

                record_successful_run(
                    backend,
                    run_id,
                    parent_run_id,
                    run_artifacts_dir,
                    filtered_inputs,
                    omitted_inputs,
                    None,
                    duration_sec,
                    stream_info,
                )

        if is_async_generator:
            return async_generator_wrapper  # type: ignore[return-value]

        if is_async:
            return async_wrapper  # type: ignore[return-value]

        if is_generator:
            return generator_wrapper  # type: ignore[return-value]

        return wrapper  # type: ignore[return-value]

    if _func is None:
        return decorator
    return decorator(_func)
