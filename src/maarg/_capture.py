"""
Input filtering logic for maarg.

Decides which of a function's arguments are simple "settings" worth
logging automatically, versus large/complex objects (datasets, models,
file handles) that should be skipped.
"""

from __future__ import annotations

import sys
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

# Defaults — overridable per-call via the @track decorator later.
DEFAULT_MAX_SCALAR_BYTES = 32 * 1024
DEFAULT_MAX_COLLECTION_LENGTH = 20

_SCALAR_TYPES = (int, float, bool, str, type(None))
_COLLECTION_TYPES = (list, tuple, dict)


def is_loggable(
    value: Any,
    max_scalar_bytes: int = DEFAULT_MAX_SCALAR_BYTES,
    max_collection_length: int = DEFAULT_MAX_COLLECTION_LENGTH,
    _seen: set[int] | None = None,
) -> bool:
    """
    Decide whether `value` is simple enough to log automatically.

    Circular collections are not loggable.
    """
    if isinstance(value, str):
        try:
            return len(value.encode("utf-8")) <= max_scalar_bytes
        except UnicodeEncodeError:
            return False

    if isinstance(value, _SCALAR_TYPES):
        return sys.getsizeof(value) <= max_scalar_bytes

    if isinstance(value, _COLLECTION_TYPES):
        if _seen is None:
            _seen = set()

        value_id = id(value)

        if value_id in _seen:
            return False

        if len(value) > max_collection_length:
            return False

        _seen.add(value_id)

        try:
            items = value.values() if isinstance(value, dict) else value

            return all(
                is_loggable(
                    item,
                    max_scalar_bytes,
                    max_collection_length,
                    _seen,
                )
                for item in items
            )
        finally:
            _seen.remove(value_id)

    return False


def filter_inputs(
    args: dict[str, Any],
    max_scalar_bytes: int = DEFAULT_MAX_SCALAR_BYTES,
    max_collection_length: int = DEFAULT_MAX_COLLECTION_LENGTH,
) -> dict[str, Any]:
    """
    Given a dict of {param_name: value} (e.g. from a function's bound
    arguments), return only the entries that pass `is_loggable`.
    """
    return {
        name: value
        for name, value in args.items()
        if is_loggable(value, max_scalar_bytes, max_collection_length)
    }


# ── Output splitting ─────────────────────────────────────────────────

@dataclass(frozen=True)
class _Serializer:
    can_serialize: Callable[[Any], bool]
    serialize: Callable[[Any, str, str | Path], str]
    artifact_type: str


_SERIALIZERS: list[_Serializer] = []


def _register_serializer(
    value_type: type | Callable[[Any], bool],
    serialize: Callable[[Any, str, str | Path], str],
    artifact_type: str,
) -> None:
    if isinstance(value_type, type):
        can_serialize = lambda value: isinstance(value, value_type)
    else:
        can_serialize = value_type

    _SERIALIZERS.append(
        _Serializer(
            can_serialize=can_serialize,
            serialize=serialize,
            artifact_type=artifact_type,
        )
    )



def _find_serializer(value: Any) -> _Serializer | None:
    for serializer in _SERIALIZERS:
        try:
            if serializer.can_serialize(value):
                return serializer
        except Exception:               # noqa: BLE001, S112
            continue

    return None


OTHER_REPR_MAX_LEN = 200

def _safe_repr(value: Any) -> str:
    """Return a truncated representation without allowing repr failures to escape."""
    try:
        return repr(value)[:OTHER_REPR_MAX_LEN]
    except Exception:               # noqa: BLE001
        return f"<unrepresentable object of type {type(value).__name__}>"


def _save_figure(fig: Any, name: str, artifacts_dir: str | Path) -> str:
    """Save a figure to `artifacts_dir/<safe-name>.png` and return the path."""
    artifacts_dir = Path(artifacts_dir)
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    safe_name = Path(name).name
    path = artifacts_dir / f"{safe_name}.png"

    fig.savefig(path)
    return str(path)


def _is_matplotlib_figure(value: Any) -> bool:
    """Check for a matplotlib Figure without hard-depending on matplotlib."""
    try:
        import matplotlib.figure
        return isinstance(value, matplotlib.figure.Figure)
    except ImportError:
        return False

_register_serializer(
    _is_matplotlib_figure,
    _save_figure,
    "chart",
)


def _is_structured_output(
    value: Any,
    _seen: set[int] | None = None,
) -> bool:
    """Check whether a value is a JSON-compatible nested structure."""
    if isinstance(value, (bool, int, float, str, type(None))):
        return True

    if isinstance(value, (list, dict)):
        if _seen is None:
            _seen = set()

        value_id = id(value)

        if value_id in _seen:
            return False

        _seen.add(value_id)

        try:
            if isinstance(value, list):
                return all(
                    _is_structured_output(item, _seen)
                    for item in value
                )

            return all(
                isinstance(key, str)
                and _is_structured_output(item, _seen)
                for key, item in value.items()
            )
        finally:
            _seen.remove(value_id)

    return False


def split_output(
    output: Any,
    artifacts_dir: str | Path,
) -> tuple[dict[str, Any], list[dict[str, str]], dict[str, Any]]:
    """
    Classify a function's return value into (metrics, artifacts, other).

    Dictionary outputs preserve JSON-compatible values as structured metrics.
    Registered artifact types are saved separately. Unsupported values fall
    back to a truncated representation.
    """
    metrics: dict[str, Any] = {}
    artifacts: list[dict[str, str]] = []
    other: dict[str, Any] = {}
    items: Iterable[tuple[str, Any]]

    if isinstance(output, dict) and not all(
        isinstance(key, str) for key in output
    ):
        items = [("result", output)]
    else:
        items = output.items() if isinstance(output, dict) else [("result", output)]

    for name, value in items:
        if isinstance(output, dict) and _is_structured_output(value):
            metrics[name] = value
        elif (serializer := _find_serializer(value)) is not None:
            try:
                path = serializer.serialize(value, name, artifacts_dir)
            except Exception:                   # noqa: BLE001
                other[name] = _safe_repr(value)
            else:
                artifacts.append(
                    {
                        "name": name,
                        "path": path,
                        "type": serializer.artifact_type,
                    }
                )
        elif isinstance(value, bool):
            other[name] = value
        elif isinstance(value, (int, float)):
            metrics[name] = value
        elif isinstance(value, (str, type(None))):
            other[name] = value
        else:
            other[name] = _safe_repr(value)

    return metrics, artifacts, other