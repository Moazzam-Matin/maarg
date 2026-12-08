# Exceptions and Warnings

maarg exposes two public exception classes for reporting tracking-related problems.

## `MaargTrackingError`

An exception raised when maarg encounters certain tracking or persistence failures while running in strict mode.

```python
from maarg import MaargTrackingError
```

Enable strict mode through the `@track` decorator:

```python
from maarg import track, MaargTrackingError

@track(strict=True)
def process_data(value):
    return value * 2
```

When a qualifying tracking failure occurs, maarg raises `MaargTrackingError`.

Strict mode does not replace exceptions raised by the application function itself. Those exceptions are recorded as failed executions and re-raised.

See the [Tracking API](track.md) for details about strict mode.

## `MaargTrackingWarning`

A warning emitted when maarg encounters a tracking or persistence problem that it can handle without replacing the application's result or original exception.

```python
from maarg import MaargTrackingWarning
```

You can use Python's standard warning filters to control how these warnings are handled.

```python
import warnings
from maarg import MaargTrackingWarning

warnings.simplefilter("always", MaargTrackingWarning)
```

## Summary

| Class | Type | Purpose |
| --- | --- | --- |
| `MaargTrackingError` | Exception | Reports qualifying tracking failures in strict mode |
| `MaargTrackingWarning` | Warning | Reports tracking problems handled without raising a tracking error |

---

[Back to API Reference](index.md)
