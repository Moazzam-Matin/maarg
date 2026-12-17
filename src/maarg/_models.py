"""
Core data model for maarg.

A Run is an immutable record of one execution of a tracked function:
what it was called with, what it produced, and when.
"""

from __future__ import annotations

import html
import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class Run:
    """An immutable record of a single tracked function execution."""

    function: str
    experiment: str
    inputs: dict[str, Any]
    metrics: dict[str, Any] = field(default_factory=dict)
    artifacts: list[dict[str, str]] = field(default_factory=list)
    other: dict[str, Any] = field(default_factory=dict)
    duration_sec: float = 0.0

    run_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    parent_run_id: str | None = None
    capture_info: dict[str, Any] = field(default_factory=dict)
    tags: tuple[str, ...] = ()


    def __repr__(self) -> str:
        """Return a compact representation of this run."""
        short_id = f"{self.run_id[:8]}...{self.run_id[-4:]}"

        return (
            f"Run(function={self.function!r}, "
            f"experiment={self.experiment!r}, "
            f"duration_sec={self.duration_sec!r}, "
            f"run_id={short_id!r})"
        )


    def _repr_html_(self) -> str:
        """Return an HTML representation of this run for Jupyter notebooks."""

        def render_section(title: str, value: Any) -> str:
            try:
                formatted = json.dumps(
                    value,
                    indent=2,
                    ensure_ascii=False,
                    default=str,
                )
            except (TypeError, ValueError, RecursionError):
                formatted = repr(value)

            return (
                '<div style="margin-top: 16px;">'
                f'<h4 style="margin-bottom: 6px;">{html.escape(title)}</h4>'
                '<pre style="background: #f5f5f5; padding: 12px; '
                'border-radius: 6px; overflow-x: auto;">'
                f'{html.escape(formatted)}'
                '</pre>'
                '</div>'
            )

        metadata = {
            "Function": self.function,
            "Experiment": self.experiment,
            "Run ID": self.run_id,
            "Timestamp": self.timestamp,
            "Duration": f"{self.duration_sec:.4f} seconds",
        }

        metadata_rows = "".join(
            '<tr>'
            f'<th style="text-align: left; padding: 6px 12px 6px 0;">'
            f'{html.escape(key)}</th>'
            f'<td style="padding: 6px 0;">{html.escape(str(value))}</td>'
            '</tr>'
            for key, value in metadata.items()
        )

        sections = "".join(
            render_section(title, value)
            for title, value in (
                ("Inputs", self.inputs),
                ("Metrics", self.metrics),
                ("Artifacts", self.artifacts),
                ("Other Outputs", self.other),
            )
        )

        return (
            '<div style="font-family: sans-serif; max-width: 900px;">'
            '<h3 style="margin-bottom: 10px;">Run Details</h3>'
            '<table style="border-collapse: collapse;">'
            f'{metadata_rows}'
            '</table>'
            f'{sections}'
            '</div>'
        )


    def to_dict(self) -> dict[str, Any]:
        """Serialize this run to a plain dict (e.g. for JSON/SQLite storage)."""
        return asdict(self)
    

@dataclass(frozen=True)
class Trace:
    """A run and its nested child runs."""

    run: Run
    children: tuple[Trace, ...] = ()