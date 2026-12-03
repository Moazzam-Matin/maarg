
"""
Presentation utilities for maarg results.
"""

from __future__ import annotations

import html
import json
from collections.abc import Sequence
from typing import Any

from maarg._models import Run


def _format_value(value: Any) -> str:
    """Format a value as readable JSON, falling back to repr."""
    try:
        return json.dumps(value, indent=2, ensure_ascii=False, default=str)
    except (TypeError, ValueError, RecursionError):
        return repr(value)


def _is_notebook() -> bool:
    """Check whether the current environment is a Jupyter notebook."""
    try:
        from IPython import get_ipython

        shell = get_ipython()
        return shell is not None and hasattr(shell, "kernel")
    except ImportError:
        return False


def _render_runs_html(runs: Sequence[Run]) -> str:
    """Render multiple runs as an HTML table."""
    rows = []

    if not runs:
        return "<p>No runs to display.</p>"

    for index, run in enumerate(runs, start=1):
        metrics = html.escape(_format_value(run.metrics))
        run_id = html.escape(run.run_id[:12])
        status = "failed" if run.other.get("status") == "failed" else "success"
        rows.append(
            "<tr>"
            f"<td>{index}</td>"
            f"<td>{html.escape(run.function)}</td>"
            f"<td>{html.escape(run.experiment)}</td>"
            f"<td>{run_id}</td>"
            f"<td>{status}</td>"
            f"<td>{run.duration_sec:.4f}s</td>"
            f"<td><pre>{metrics}</pre></td>"
            "</tr>"
        )

    return (
        '<div style="font-family: sans-serif; overflow-x: auto;">'
        f"<h3>Runs ({len(runs)})</h3>"
        '<table style="border-collapse: collapse; width: 100%;">'
        "<thead><tr>"
        "<th>Rank</th><th>Function</th><th>Experiment</th><th>Run ID</th><th>Status</th><th>Duration</th><th>Metrics</th>"
        "</tr></thead>"
        f"<tbody>{''.join(rows)}</tbody>"
        "</table></div>"
    )


def _validate_comparison(result: dict[str, Any]) -> None:
    """Validate the structure returned by compare()."""
    required_keys = {"run_ids", "inputs", "metrics", "status"}

    if not required_keys.issubset(result):
        raise TypeError(
            "Comparison results must contain: "
            "'run_ids', 'inputs', 'metrics', and 'status'."
        )

    run_ids = result["run_ids"]
    inputs = result["inputs"]
    metrics = result["metrics"]
    statuses = result["status"]

    if not isinstance(run_ids, list):
        raise TypeError("'run_ids' must be a list.")

    if not isinstance(inputs, dict) or not isinstance(metrics, dict):
        raise TypeError("'inputs' and 'metrics' must be dictionaries.")

    if not isinstance(statuses, list):
        raise TypeError("'status' must be a list.")

    if len(statuses) != len(run_ids):
        raise ValueError("'status' and 'run_ids' must have equal lengths.")

    for section_name, section in (
        ("inputs", inputs),
        ("metrics", metrics),
    ):
        for values in section.values():
            if not isinstance(values, list):
                raise TypeError(
                    f"Each value in '{section_name}' must be a list."
                )

            if len(values) != len(run_ids):
                raise ValueError(
                    f"Each '{section_name}' value list must match "
                    "the number of run IDs."
                )


def _render_comparison_html(result: dict[str, Any]) -> str:
    """Render compare() output as an HTML table."""

    if not result["run_ids"]:
        return "<p>No runs to compare.</p>"
    
    run_ids = result.get("run_ids", [])
    headers = "".join(
        f"<th>{html.escape(str(run_id)[:12])}</th>"
        for run_id in run_ids
    )

    sections = []

    for section in ("inputs", "metrics"):
        values = result.get(section, {})
        rows = []

        for name, run_values in values.items():
            cells = "".join(
                f"<td><pre>{html.escape(_format_value(value))}</pre></td>"
                for value in run_values
            )
            rows.append(
                f"<tr><th>{html.escape(str(name))}</th>{cells}</tr>"
            )

        sections.append(
            f"<h4>{html.escape(section.title())}</h4>"
            f"<table><thead><tr><th>Property</th>{headers}</tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table>"
        )

    statuses = result.get("status", [])
    status_cells = "".join(
        f"<td>{html.escape(str(status))}</td>" for status in statuses
    )
    sections.append(
        "<h4>Status</h4>"
        f"<table><thead><tr><th>Property</th>{headers}</tr></thead>"
        f"<tbody><tr><th>Status</th>{status_cells}</tr></tbody></table>"
    )

    return (
        '<div style="font-family: sans-serif; overflow-x: auto;">'
        "<h3>Run Comparison</h3>"
        f"{''.join(sections)}"
        "</div>"
    )


def _format_terminal(result: Run | Sequence[Run] | dict[str, Any]) -> str:
    """Create a readable terminal representation."""
    if isinstance(result, Run):
        return (
            f"{result!r}\n\n"
            f"Inputs:\n{_format_value(result.inputs)}\n\n"
            f"Metrics:\n{_format_value(result.metrics)}\n\n"
            f"Artifacts:\n{_format_value(result.artifacts)}\n\n"
            f"Other outputs:\n{_format_value(result.other)}"
        )

    if isinstance(result, dict):
        if not result["run_ids"]:
            return "No runs to compare."

        return f"Run Comparison\n\n{_format_value(result)}"

    if isinstance(result, Sequence):
        if not result:
            return "No runs to display."

        lines = [f"Runs ({len(result)})", "=" * 60]

        for index, run in enumerate(result, start=1):
            lines.append(
                f"\nRank {index}\n"
                f"{run!r}\n"
                f"Metrics: {_format_value(run.metrics)}"
            )

        return "\n".join(lines)

    raise TypeError(
        "display() supports a Run, a sequence of Run objects, "
        "or a comparison dictionary."
    )


def display(result: Run | Sequence[Run] | dict[str, Any] | None) -> None:
    """Display a maarg result in Jupyter or the terminal."""

    if result is None:
        print("No runs to display.")
        return
    
    if isinstance(result, Run):
        html_output = result._repr_html_()
    elif isinstance(result, dict):
        _validate_comparison(result)
        html_output = _render_comparison_html(result)
    elif isinstance(result, Sequence) and all(
        isinstance(run, Run) for run in result
    ):
        html_output = _render_runs_html(result)
    else:
        raise TypeError(
            "display() supports a Run, a sequence of Run objects, "
            "or a comparison dictionary."
        )

    if _is_notebook():
        from IPython.display import HTML, display as ipython_display  # noqa: I001

        ipython_display(HTML(html_output))
    else:
        print(_format_terminal(result))
