
"""
Presentation utilities for maarg results.
"""

from __future__ import annotations

import html
import json
from collections.abc import Sequence
from typing import Any

from maarg._models import Run, Trace


def _format_value(value: Any) -> str:
    """Format a value as readable JSON, falling back to repr."""
    try:
        return json.dumps(value, indent=2, ensure_ascii=False, default=str)
    except (TypeError, ValueError, RecursionError):
        return repr(value)


def _preview_string(value: str, limit: int = 150) -> str:
    """Return a compact, truncated preview of a string."""
    compact = " ".join(value.split())

    if len(compact) <= limit:
        return compact

    return compact[:limit].rstrip() + "..."

def _get_run_status(run: Run) -> str:
    """Return the run status, defaulting to success for older runs."""
    return run.other.get("status", "success")

def _prepare_display_value(value: Any) -> Any:
    """Create a display-safe copy with previews for string values."""
    if isinstance(value, str):
        return _preview_string(value)

    if isinstance(value, dict):
        return {
            key: _prepare_display_value(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [_prepare_display_value(item) for item in value]

    if isinstance(value, tuple):
        return tuple(_prepare_display_value(item) for item in value)

    return value


def _is_notebook() -> bool:
    """Check whether the current environment is a Jupyter notebook."""
    try:
        from IPython import get_ipython

        shell = get_ipython()
        return shell is not None and hasattr(shell, "kernel")
    except ImportError:
        return False


def _render_run_html(run: Run) -> str:
    """Render a single run as an HTML view with concise previews."""

    metadata = {
        "Function": run.function,
        "Experiment": run.experiment,
        "Tags": ", ".join(run.tags) if run.tags else "None",
        "Run ID": run.run_id,
        "Timestamp": run.timestamp,
        "Status": _get_run_status(run),
        "Duration": f"{run.duration_sec:.4f} seconds",
    }

    metadata_rows = "".join(
        "<tr>"
        f'<th style="text-align: left; padding: 6px 12px 6px 0;">'
        f"{html.escape(key)}</th>"
        f'<td style="padding: 6px 0;">{html.escape(str(value))}</td>'
        "</tr>"
        for key, value in metadata.items()
    )

    sections = []

    sections_to_render = [
        ("Inputs", run.inputs),
        ("Metrics", run.metrics),
        ("Artifacts", run.artifacts),
        ("Other Outputs", run.other),
    ]

    stream_info = run.capture_info.get("stream")

    if stream_info:
        sections_to_render.append(("Stream", stream_info))

    capture_info = {
        key: value
        for key, value in run.capture_info.items()
        if key != "stream"
    }

    if capture_info:
        sections_to_render.append(("Capture Information", capture_info))

    for title, value in sections_to_render:
        formatted = _format_value(_prepare_display_value(value))

        sections.append(
            '<div style="margin-top: 16px;">'
            f'<h4 style="margin-bottom: 6px;">{html.escape(title)}</h4>'
            '<pre style="background: #f5f5f5; padding: 12px; '
            'border-radius: 6px; overflow-x: auto;">'
            f"{html.escape(formatted)}"
            "</pre></div>"
        )

    return (
        '<div style="font-family: sans-serif; max-width: 900px;">'
        '<h3 style="margin-bottom: 10px;">Run Details</h3>'
        '<table style="border-collapse: collapse;">'
        f"{metadata_rows}"
        "</table>"
        f"{''.join(sections)}"
        "</div>"
    )


def _render_runs_html(runs: Sequence[Run]) -> str:
    """Render multiple runs as an HTML table."""
    rows = []

    if not runs:
        return "<p>No runs to display.</p>"

    for index, run in enumerate(runs, start=1):
        metrics = html.escape(
            _format_value(_prepare_display_value(run.metrics))
        )
        run_id = html.escape(run.run_id[:12])
        status = _get_run_status(run)
        tags = html.escape(", ".join(run.tags) if run.tags else "None")
        rows.append(
            "<tr>"
            f"<td>{index}</td>"
            f"<td>{html.escape(run.function)}</td>"
            f"<td>{html.escape(run.experiment)}</td>"
            f"<td>{run_id}</td>"
            f"<td>{status}</td>"
            f"<td>{tags}</td>"
            f"<td>{run.duration_sec:.4f}s</td>"
            f"<td><pre>{metrics}</pre></td>"
            "</tr>"
        )

    return (
        '<div style="font-family: sans-serif; overflow-x: auto;">'
        f"<h3>Runs ({len(runs)})</h3>"
        '<table style="border-collapse: collapse; width: 100%;">'
        "<thead><tr>"
        "<th>Rank</th><th>Function</th><th>Experiment</th><th>Run ID</th><th>Status</th><th>Tags</th><th>Duration</th><th>Metrics</th>"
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


def _render_trace_html(trace: Trace) -> str:
    """Render a trace hierarchy as nested HTML."""

    def render_node(node: Trace) -> str:
        run = node.run
        status = _get_run_status(run)
        failure_html = ""

        if status == "failed":
            error_type = run.other.get("error_type")
            error_message = run.other.get("error_message")

            if error_type:
                failure_html += (
                    '<div style="margin-left: 16px; color: #b91c1c;">'
                    f"Error type: {html.escape(str(error_type))}"
                    "</div>"
                )

            if error_message:
                failure_html += (
                    '<div style="margin-left: 16px; color: #b91c1c;">'
                    f"Error: {html.escape(_preview_string(str(error_message)))}"
                    "</div>"
                )

        children_html = ""
        if node.children:
            children_html = (
                "<ul>"
                + "".join(render_node(child) for child in node.children)
                + "</ul>"
            )

        return (
            "<li>"
            f"<strong>{html.escape(run.function)}</strong> "
            f"<span>[{status}] ({run.duration_sec:.4f}s)</span>"
            f"{failure_html}"
            f"{children_html}"
            "</li>"
        )

    return (
        '<div style="font-family: sans-serif;">'
        "<h3>Trace</h3>"
        "<ul>"
        f"{render_node(trace)}"
        "</ul>"
        "</div>"
    )


def _format_trace_terminal(trace: Trace) -> str:
    """Format a trace hierarchy as an indented terminal tree."""

    lines = ["Trace"]

    def add_run(node: Trace, depth: int) -> None:
        run = node.run
        indent = "  " * depth
        status = _get_run_status(run)

        tag_text = f" Tags: {', '.join(run.tags)}" if run.tags else ""

        lines.append(
            f"{indent}- {run.function} "
            f"[{status}] ({run.duration_sec:.4f}s)"
            f"{tag_text}"
        )

        if status == "failed":
            error_type = run.other.get("error_type")
            error_message = run.other.get("error_message")

            if error_type:
                lines.append(f"{indent}  Error type: {error_type}")

            if error_message:
                lines.append(
                    f"{indent}  Error: {_preview_string(str(error_message))}"
                )

        for child in node.children:
            add_run(child, depth + 1)

    add_run(trace, 0)

    return "\n".join(lines)


def _format_terminal(
    result: Run | Trace | Sequence[Run] | dict[str, Any],
) -> str:
    """Create a readable terminal representation."""

    if isinstance(result, Trace):
        return _format_trace_terminal(result)

    if isinstance(result, Run):
        inputs = _prepare_display_value(result.inputs)
        metrics = _prepare_display_value(result.metrics)
        artifacts = _prepare_display_value(result.artifacts)
        other = _prepare_display_value(result.other)
        stream_info = result.capture_info.get("stream", {})
        capture_info_data = {
            key: value
            for key, value in result.capture_info.items()
            if key != "stream"
        }

        stream_display = ""

        if stream_info:
            stream_display = (
                "\n\nStream:\n"
                f"{_format_value(_prepare_display_value(stream_info))}"
            )

        capture_info = ""

        if capture_info_data:
            capture_info = (
                "\n\nCapture Information:\n"
                f"{_format_value(_prepare_display_value(capture_info_data))}"
            )

        return (
            f"{result!r}\n\n"
            f"Tags: {', '.join(result.tags) if result.tags else 'None'}\n\n"
            f"Inputs:\n{_format_value(inputs)}\n\n"
            f"Metrics:\n{_format_value(metrics)}\n\n"
            f"Artifacts:\n{_format_value(artifacts)}\n\n"
            f"Other outputs:\n{_format_value(other)}"
            f"{stream_display}"
            f"{capture_info}"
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
                f"Tags: {', '.join(run.tags) if run.tags else 'None'}\n"
                f"Metrics: {_format_value(_prepare_display_value(run.metrics))}"
            )

        return "\n".join(lines)

    raise TypeError(
        "display() supports a Run, a Trace, a sequence of Run objects, "
        "or a comparison dictionary."
    )


def display(
    result: Run | Trace | Sequence[Run] | dict[str, Any] | None,
) -> None:
    """Display a maarg result in Jupyter or the terminal."""

    if result is None:
        print("No runs to display.")
        return
    
    if isinstance(result, Trace):
        html_output = _render_trace_html(result)
    elif isinstance(result, Run):
        html_output = _render_run_html(result)
    elif isinstance(result, dict):
        _validate_comparison(result)
        html_output = _render_comparison_html(result)
    elif isinstance(result, Sequence) and all(
        isinstance(run, Run) for run in result
    ):
        html_output = _render_runs_html(result)
    else:
        raise TypeError(
            "display() supports a Run, a Trace, a sequence of Run objects, "
            "or a comparison dictionary."
        )

    if _is_notebook():
        from IPython.display import HTML, display as ipython_display  # noqa: I001

        ipython_display(HTML(html_output))
    else:
        print(_format_terminal(result))
