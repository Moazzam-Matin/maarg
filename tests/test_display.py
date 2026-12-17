
import sys
from dataclasses import replace
from types import ModuleType

import pytest

import maarg._display as display_module
from maarg import Run, Trace, display


def make_run(
    function="train_model",
    experiment="baseline",
    metrics=None,
    other=None,
):
    return Run(
        function=function,
        experiment=experiment,
        inputs={"learning_rate": 0.01},
        metrics=metrics or {"accuracy": 0.95},
        other=other or {},
    )


# Terminal display tests


def test_display_single_run_in_terminal(capsys, monkeypatch):
    monkeypatch.setattr(display_module, "_is_notebook", lambda: False)

    run = make_run()
    display(run)

    output = capsys.readouterr().out

    assert "train_model" in output
    assert "baseline" in output
    assert "Inputs:" in output
    assert "Metrics:" in output
    assert "0.95" in output


def test_display_capture_info_in_terminal(capsys, monkeypatch):
    monkeypatch.setattr(display_module, "_is_notebook", lambda: False)

    run = Run(
        function="generate_response",
        experiment="baseline",
        inputs={},
        capture_info={
            "omitted_outputs": {
                "response": "exceeds_max_scalar_bytes",
            }
        },
    )

    display(run)

    output = capsys.readouterr().out

    assert "Capture Information:" in output
    assert "omitted_outputs" in output
    assert "response" in output
    assert "exceeds_max_scalar_bytes" in output


def test_display_hides_empty_capture_info_in_terminal(capsys, monkeypatch):
    monkeypatch.setattr(display_module, "_is_notebook", lambda: False)

    run = make_run()
    display(run)

    output = capsys.readouterr().out

    assert "Capture Information:" not in output


def test_display_multiple_runs_in_terminal(capsys, monkeypatch):
    monkeypatch.setattr(display_module, "_is_notebook", lambda: False)

    runs = [
        make_run(experiment="baseline", metrics={"accuracy": 0.90}),
        make_run(experiment="optimized", metrics={"accuracy": 0.95}),
    ]

    display(runs)

    output = capsys.readouterr().out

    assert "Runs (2)" in output
    assert "baseline" in output
    assert "optimized" in output
    assert "0.9" in output
    assert "0.95" in output


def test_display_previews_long_metrics_in_multiple_runs_terminal(
    capsys, monkeypatch
):
    monkeypatch.setattr(display_module, "_is_notebook", lambda: False)

    long_text = "A" * 200
    runs = [
        make_run(metrics={"response": long_text}),
        make_run(metrics={"accuracy": 0.95}),
    ]

    display(runs)

    output = capsys.readouterr().out

    assert ("A" * 150) + "..." in output
    assert ("A" * 151) not in output
    assert runs[0].metrics["response"] == long_text


def test_display_empty_runs_in_terminal(capsys, monkeypatch):
    monkeypatch.setattr(display_module, "_is_notebook", lambda: False)

    display([])

    assert "No runs to display." in capsys.readouterr().out


def test_display_comparison_in_terminal(capsys, monkeypatch):
    monkeypatch.setattr(display_module, "_is_notebook", lambda: False)

    comparison = {
        "run_ids": ["run-1", "run-2"],
        "inputs": {"learning_rate": [0.01, 0.02]},
        "metrics": {"accuracy": [0.90, 0.95]},
        "status": ["success", "failed"],
    }

    display(comparison)

    output = capsys.readouterr().out

    assert "Run Comparison" in output
    assert "learning_rate" in output
    assert "accuracy" in output
    assert "success" in output
    assert "failed" in output


def test_display_trace_in_terminal(capsys, monkeypatch):
    monkeypatch.setattr(display_module, "_is_notebook", lambda: False)

    root = make_run(function="pipeline")
    child = replace(make_run(function="load_data"), tags=("training",))
    grandchild = make_run(function="preprocess_data")

    trace = Trace(
        run=root,
        children=(
            Trace(
                run=child,
                children=(Trace(run=grandchild),),
            ),
        ),
    )

    display(trace)

    output = capsys.readouterr().out
    lines = output.splitlines()

    assert "Trace" in output
    assert "Tags: training" in output
    assert "Tags: None" not in output
    assert any("pipeline" in line for line in lines)
    assert any("load_data" in line for line in lines)
    assert any("preprocess_data" in line for line in lines)

    root_line = next(i for i, line in enumerate(lines) if "pipeline" in line)
    child_line = next(i for i, line in enumerate(lines) if "load_data" in line)
    grandchild_line = next(
        i for i, line in enumerate(lines) if "preprocess_data" in line
    )

    assert root_line < child_line < grandchild_line
    assert len(lines[child_line]) - len(lines[child_line].lstrip()) > (
        len(lines[root_line]) - len(lines[root_line].lstrip())
    )
    assert len(lines[grandchild_line]) - len(lines[grandchild_line].lstrip()) > (
        len(lines[child_line]) - len(lines[child_line].lstrip())
    )


def test_display_trace_shows_failure_details_in_terminal(
    capsys, monkeypatch
):
    monkeypatch.setattr(display_module, "_is_notebook", lambda: False)

    failed_run = make_run(
        function="load_data",
        other={
            "status": "failed",
            "error_type": "ValueError",
            "error_message": "Invalid dataset path",
        },
    )

    display(Trace(run=failed_run))

    output = capsys.readouterr().out

    assert "failed" in output
    assert "ValueError" in output
    assert "Invalid dataset path" in output


# HTML rendering tests


def test_display_multiple_runs_in_jupyter(monkeypatch):
    captured = []

    class FakeHTML:
        def __init__(self, data):
            self.data = data

    def fake_display(value):
        captured.append(value)

    ipython_module = ModuleType("IPython")
    ipython_module.__path__ = []

    display_module_ipython = ModuleType("IPython.display")
    display_module_ipython.HTML = FakeHTML
    display_module_ipython.display = fake_display

    monkeypatch.setitem(sys.modules, "IPython", ipython_module)
    monkeypatch.setitem(
        sys.modules,
        "IPython.display",
        display_module_ipython,
    )
    monkeypatch.setattr(display_module, "_is_notebook", lambda: True)

    runs = [
        make_run(experiment="baseline"),
        make_run(
            experiment="failed-run",
            other={"status": "failed"},
        ),
    ]

    display(runs)

    assert len(captured) == 1

    output = captured[0].data

    assert "Runs (2)" in output
    assert "baseline" in output
    assert "failed-run" in output
    assert "Run ID" in output
    assert "Status" in output
    assert "success" in output
    assert "failed" in output


def test_display_capture_info_in_jupyter(monkeypatch):
    captured = []

    class FakeHTML:
        def __init__(self, data):
            self.data = data

    def fake_display(value):
        captured.append(value)

    ipython_module = ModuleType("IPython")
    ipython_module.__path__ = []

    display_module_ipython = ModuleType("IPython.display")
    display_module_ipython.HTML = FakeHTML
    display_module_ipython.display = fake_display

    monkeypatch.setitem(sys.modules, "IPython", ipython_module)
    monkeypatch.setitem(
        sys.modules, "IPython.display", display_module_ipython
    )
    monkeypatch.setattr(display_module, "_is_notebook", lambda: True)

    run = Run(
        function="generate_response",
        experiment="baseline",
        inputs={},
        capture_info={
            "omitted_outputs": {
                "<response>": "exceeds_max_scalar_bytes",
            }
        },
    )

    display(run)

    assert len(captured) == 1

    output = captured[0].data

    assert "Capture Information" in output
    assert "omitted_outputs" in output
    assert "&lt;response&gt;" in output
    assert "<response>" not in output
    assert "exceeds_max_scalar_bytes" in output


def test_display_stream_info_in_jupyter(monkeypatch):
    captured = []

    class FakeHTML:
        def __init__(self, data):
            self.data = data

    def fake_display(value):
        captured.append(value)

    ipython_module = ModuleType("IPython")
    ipython_module.__path__ = []

    display_module_ipython = ModuleType("IPython.display")
    display_module_ipython.HTML = FakeHTML
    display_module_ipython.display = fake_display

    monkeypatch.setitem(sys.modules, "IPython", ipython_module)
    monkeypatch.setitem(
        sys.modules, "IPython.display", display_module_ipython
    )
    monkeypatch.setattr(display_module, "_is_notebook", lambda: True)

    run = Run(
        function="generate_response",
        experiment="baseline",
        inputs={},
        capture_info={
            "stream": {
                "chunk_count": 3,
                "total_bytes": 15,
                "status": "completed",
                "preview": ["Hello", " world", "!"],
            }
        },
    )

    display(run)

    assert len(captured) == 1

    output = captured[0].data

    assert "Stream" in output
    assert "chunk_count" in output
    assert "total_bytes" in output
    assert "completed" in output
    assert "Hello" in output
    assert "Capture Information" not in output


def test_display_previews_long_metrics_in_multiple_runs_jupyter(monkeypatch):
    captured = []

    class FakeHTML:
        def __init__(self, data):
            self.data = data

    def fake_display(value):
        captured.append(value)

    ipython_module = ModuleType("IPython")
    ipython_module.__path__ = []

    display_module_ipython = ModuleType("IPython.display")
    display_module_ipython.HTML = FakeHTML
    display_module_ipython.display = fake_display

    monkeypatch.setitem(sys.modules, "IPython", ipython_module)
    monkeypatch.setitem(
        sys.modules, "IPython.display", display_module_ipython
    )
    monkeypatch.setattr(display_module, "_is_notebook", lambda: True)

    long_text = "A" * 200
    runs = [
        make_run(metrics={"response": long_text}),
        make_run(metrics={"accuracy": 0.95}),
    ]

    display(runs)

    output = captured[0].data

    assert ("A" * 150) + "..." in output
    assert ("A" * 151) not in output
    assert runs[0].metrics["response"] == long_text


def test_display_comparison_in_jupyter(monkeypatch):
    captured = []

    class FakeHTML:
        def __init__(self, data):
            self.data = data

    def fake_display(value):
        captured.append(value)

    ipython_module = ModuleType("IPython")
    ipython_module.__path__ = []

    display_module_ipython = ModuleType("IPython.display")
    display_module_ipython.HTML = FakeHTML
    display_module_ipython.display = fake_display

    monkeypatch.setitem(sys.modules, "IPython", ipython_module)
    monkeypatch.setitem(
        sys.modules,
        "IPython.display",
        display_module_ipython,
    )
    monkeypatch.setattr(display_module, "_is_notebook", lambda: True)

    comparison = {
        "run_ids": ["run-1", "run-2"],
        "inputs": {"learning_rate": [0.01, 0.02]},
        "metrics": {"accuracy": [0.90, 0.95]},
        "status": ["success", "failed"],
    }

    display(comparison)

    assert len(captured) == 1

    output = captured[0].data

    assert "Run Comparison" in output
    assert "learning_rate" in output
    assert "accuracy" in output
    assert "success" in output
    assert "failed" in output


def test_display_escapes_trace_failure_details(monkeypatch):
    captured = []

    class FakeHTML:
        def __init__(self, data):
            self.data = data

    def fake_display(value):
        captured.append(value)

    ipython_module = ModuleType("IPython")
    ipython_module.__path__ = []

    display_module_ipython = ModuleType("IPython.display")
    display_module_ipython.HTML = FakeHTML
    display_module_ipython.display = fake_display

    monkeypatch.setitem(sys.modules, "IPython", ipython_module)
    monkeypatch.setitem(
        sys.modules, "IPython.display", display_module_ipython
    )
    monkeypatch.setattr(display_module, "_is_notebook", lambda: True)

    failed_run = make_run(
        function="load_data",
        other={
            "status": "failed",
            "error_type": "ValueError",
            "error_message": "<script>alert('x')</script>",
        },
    )

    display(Trace(run=failed_run))

    output = captured[0].data

    assert "<script>" not in output
    assert "&lt;script&gt;" in output


def test_display_escapes_comparison_html(monkeypatch):
    captured = []

    class FakeHTML:
        def __init__(self, data):
            self.data = data

    def fake_display(value):
        captured.append(value)

    ipython_module = ModuleType("IPython")
    ipython_module.__path__ = []

    display_module_ipython = ModuleType("IPython.display")
    display_module_ipython.HTML = FakeHTML
    display_module_ipython.display = fake_display

    monkeypatch.setitem(sys.modules, "IPython", ipython_module)
    monkeypatch.setitem(
        sys.modules,
        "IPython.display",
        display_module_ipython,
    )
    monkeypatch.setattr(display_module, "_is_notebook", lambda: True)

    comparison = {
        "run_ids": ["run-1"],
        "inputs": {"<script>": ["<script>alert('x')</script>"]},
        "metrics": {},
        "status": ["success"],
    }

    display(comparison)

    output = captured[0].data

    assert "<script>" not in output
    assert "&lt;script&gt;" in output


def test_display_previews_long_strings_in_jupyter(monkeypatch):
    captured = []

    class FakeHTML:
        def __init__(self, data):
            self.data = data

    def fake_display(value):
        captured.append(value)

    ipython_module = ModuleType("IPython")
    ipython_module.__path__ = []

    display_module_ipython = ModuleType("IPython.display")
    display_module_ipython.HTML = FakeHTML
    display_module_ipython.display = fake_display

    monkeypatch.setitem(sys.modules, "IPython", ipython_module)
    monkeypatch.setitem(
        sys.modules, "IPython.display", display_module_ipython
    )
    monkeypatch.setattr(display_module, "_is_notebook", lambda: True)

    long_text = "A" * 200
    run = make_run(
        other={"prompt": long_text},
    )

    display(run)

    output = captured[0].data

    assert ("A" * 150) + "..." in output
    assert ("A" * 151) not in output
    assert run.other["prompt"] == long_text


def test_display_trace_in_jupyter(monkeypatch):
    captured = []

    class FakeHTML:
        def __init__(self, data):
            self.data = data

    def fake_display(value):
        captured.append(value)

    ipython_module = ModuleType("IPython")
    ipython_module.__path__ = []

    display_module_ipython = ModuleType("IPython.display")
    display_module_ipython.HTML = FakeHTML
    display_module_ipython.display = fake_display

    monkeypatch.setitem(sys.modules, "IPython", ipython_module)
    monkeypatch.setitem(
        sys.modules, "IPython.display", display_module_ipython
    )
    monkeypatch.setattr(display_module, "_is_notebook", lambda: True)

    root = make_run(function="pipeline")
    child = make_run(function="load_data")
    grandchild = make_run(function="preprocess_data")

    trace = Trace(
        run=root,
        children=(
            Trace(
                run=child,
                children=(Trace(run=grandchild),),
            ),
        ),
    )

    display(trace)

    assert len(captured) == 1

    output = captured[0].data

    assert "pipeline" in output
    assert "load_data" in output
    assert "preprocess_data" in output
    assert output.count("<ul>") >= 2


def test_display_trace_shows_failure_details_in_jupyter(monkeypatch):
    captured = []

    class FakeHTML:
        def __init__(self, data):
            self.data = data

    def fake_display(value):
        captured.append(value)

    ipython_module = ModuleType("IPython")
    ipython_module.__path__ = []

    display_module_ipython = ModuleType("IPython.display")
    display_module_ipython.HTML = FakeHTML
    display_module_ipython.display = fake_display

    monkeypatch.setitem(sys.modules, "IPython", ipython_module)
    monkeypatch.setitem(
        sys.modules, "IPython.display", display_module_ipython
    )
    monkeypatch.setattr(display_module, "_is_notebook", lambda: True)

    failed_run = make_run(
        function="load_data",
        other={
            "status": "failed",
            "error_type": "ValueError",
            "error_message": "Invalid dataset path",
        },
    )

    display(Trace(run=failed_run))

    output = captured[0].data

    assert "failed" in output
    assert "ValueError" in output
    assert "Invalid dataset path" in output


def test_display_escapes_trace_html(monkeypatch):
    captured = []

    class FakeHTML:
        def __init__(self, data):
            self.data = data

    def fake_display(value):
        captured.append(value)

    ipython_module = ModuleType("IPython")
    ipython_module.__path__ = []

    display_module_ipython = ModuleType("IPython.display")
    display_module_ipython.HTML = FakeHTML
    display_module_ipython.display = fake_display

    monkeypatch.setitem(sys.modules, "IPython", ipython_module)
    monkeypatch.setitem(
        sys.modules, "IPython.display", display_module_ipython
    )
    monkeypatch.setattr(display_module, "_is_notebook", lambda: True)

    run = make_run(function="<script>alert('x')</script>")
    trace = Trace(run=run)

    display(trace)

    output = captured[0].data

    assert "<script>" not in output
    assert "&lt;script&gt;" in output


# Input validation tests


def test_display_rejects_unsupported_input():
    with pytest.raises(TypeError, match="display\\(\\) supports"):
        display(123)


def test_display_rejects_sequence_with_non_run_items():
    with pytest.raises(TypeError, match="display\\(\\) supports"):
        display([make_run(), "not a run"])


def test_display_rejects_comparison_with_missing_keys():
    comparison = {
        "run_ids": ["run-1"],
        "inputs": {},
        "metrics": {},
    }

    with pytest.raises(TypeError, match="Comparison results must contain"):
        display(comparison)


def test_display_rejects_comparison_with_invalid_types():
    comparison = {
        "run_ids": "run-1",
        "inputs": {},
        "metrics": {},
        "status": ["success"],
    }

    with pytest.raises(TypeError, match="'run_ids' must be a list"):
        display(comparison)


def test_display_rejects_comparison_with_mismatched_lengths():
    comparison = {
        "run_ids": ["run-1", "run-2"],
        "inputs": {"learning_rate": [0.01]},
        "metrics": {},
        "status": ["success", "success"],
    }

    with pytest.raises(ValueError, match="must match"):
        display(comparison)


def test_display_none_in_terminal(capsys, monkeypatch):
    monkeypatch.setattr(display_module, "_is_notebook", lambda: False)

    display(None)

    assert capsys.readouterr().out.strip() == "No runs to display."


# Empty Comparison Display Test

def test_display_empty_comparison_in_terminal(capsys, monkeypatch):
    monkeypatch.setattr(display_module, "_is_notebook", lambda: False)

    comparison = {
        "run_ids": [],
        "inputs": {},
        "metrics": {},
        "status": [],
    }

    display(comparison)

    assert capsys.readouterr().out.strip() == "No runs to compare."


def test_display_empty_comparison_in_jupyter(monkeypatch):
    captured = []

    class FakeHTML:
        def __init__(self, data):
            self.data = data

    def fake_display(value):
        captured.append(value)

    ipython_module = ModuleType("IPython")
    ipython_module.__path__ = []

    display_module_ipython = ModuleType("IPython.display")
    display_module_ipython.HTML = FakeHTML
    display_module_ipython.display = fake_display

    monkeypatch.setitem(sys.modules, "IPython", ipython_module)
    monkeypatch.setitem(
        sys.modules, "IPython.display", display_module_ipython
    )
    monkeypatch.setattr(display_module, "_is_notebook", lambda: True)

    comparison = {
        "run_ids": [],
        "inputs": {},
        "metrics": {},
        "status": [],
    }

    display(comparison)

    assert len(captured) == 1
    assert captured[0].data == "<p>No runs to compare.</p>"



# String preview tests


def test_preview_string_preserves_short_text():
    assert display_module._preview_string("Short text") == "Short text"


def test_preview_string_collapses_whitespace():
    text = "Line one\nLine two\twith   spaces"

    assert display_module._preview_string(text) == (
        "Line one Line two with spaces"
    )


def test_preview_string_truncates_long_text():
    text = "A" * 200

    preview = display_module._preview_string(text)

    assert preview == ("A" * 150) + "..."
    assert len(preview) == 153


def test_preview_string_respects_custom_limit():
    preview = display_module._preview_string("A" * 50, limit=10)

    assert preview == ("A" * 10) + "..."



def test_display_previews_long_strings_in_terminal(capsys, monkeypatch):
    monkeypatch.setattr(display_module, "_is_notebook", lambda: False)

    long_text = "A" * 200
    run = make_run(
        other={
            "prompt": long_text,
            "metadata": {"response": long_text},
        },
    )

    display(run)

    output = capsys.readouterr().out

    assert ("A" * 150) + "..." in output
    assert ("A" * 151) not in output
    assert run.other["prompt"] == long_text
    assert run.other["metadata"]["response"] == long_text


def test_display_stream_info_in_terminal(capsys, monkeypatch):
    monkeypatch.setattr(display_module, "_is_notebook", lambda: False)

    run = Run(
        function="generate_response",
        experiment="baseline",
        inputs={},
        capture_info={
            "stream": {
                "chunk_count": 3,
                "total_bytes": 15,
                "status": "completed",
                "preview": ["Hello", " world", "!"],
            }
        },
    )

    display(run)

    output = capsys.readouterr().out

    assert "Stream:" in output
    assert "chunk_count" in output
    assert "total_bytes" in output
    assert "completed" in output
    assert "Hello" in output
    assert "Capture Information:" not in output



