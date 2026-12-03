
import sys
from types import ModuleType

import pytest

import maarg._display as display_module
from maarg import Run, display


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



