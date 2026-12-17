"""
maarg — zero-instrumentation experiment tracking for Python.

    from maarg import track

    @track
    def train_model(learning_rate, epochs):
        return {"accuracy": 0.95}
"""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("maarg")
except PackageNotFoundError:
    # Fallback for uninstalled local development mode
    __version__ = "0.5.1"

from maarg._convenience import best_run, filter_runs, get_runs, get_trace, top_n
from maarg._display import display
from maarg._exceptions import MaargTrackingError, MaargTrackingWarning
from maarg._export import export_csv, export_json
from maarg._models import Run, Trace
from maarg._query import compare
from maarg._tracking import add_tags, tag, track
from maarg.storage._base import StorageBackend
from maarg.storage._sqlite import SQLiteStorage

__all__ = [
    "MaargTrackingError",
    "MaargTrackingWarning",
    "Run",
    "SQLiteStorage",
    "StorageBackend",
    "Trace",
    "add_tags",
    "best_run",
    "compare",
    "display",
    "export_csv",
    "export_json",
    "filter_runs",
    "get_runs",
    "get_trace",
    "tag",
    "top_n",
    "track",
]