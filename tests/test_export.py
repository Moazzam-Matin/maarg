
import csv
import json

import pytest

from maarg import Run
from maarg._export import export_csv, export_json


@pytest.fixture
def sample_run():
    return Run(
        function="train_model",
        experiment="baseline",
        inputs={
            "learning_rate": 0.01,
            "epochs": 10,
            "config": {"optimizer": "adam"},
        },
        metrics={
            "accuracy": 0.95,
            "loss": 0.12,
            "details": [1, 2, 3],
            "enabled": True,
            "optional": None,
        },
        artifacts=[{"name": "model.pkl", "path": "artifacts/model.pkl"}],
        other={"status": "success"},
        capture_info={
            "omitted_inputs": {
                "prompt": "exceeds_max_scalar_bytes"
            }
        },
        duration_sec=2.5,
    )


def test_export_single_run(tmp_path, sample_run):
    path = tmp_path / "results.json"

    export_json(sample_run, path)

    data = json.loads(path.read_text(encoding="utf-8"))

    assert isinstance(data, dict)
    expected = sample_run.to_dict()
    expected["tags"] = list(sample_run.tags)
    assert data == expected


def test_export_multiple_runs(tmp_path, sample_run):
    path = tmp_path / "results.json"
    runs = [sample_run, Run(function="evaluate", experiment="test", inputs={})]

    export_json(runs, path)

    data = json.loads(path.read_text(encoding="utf-8"))

    assert isinstance(data, list)
    assert len(data) == 2
    expected = sample_run.to_dict()
    expected["tags"] = list(sample_run.tags)
    assert data[0] == expected


def test_export_single_item_list_as_array(tmp_path, sample_run):
    path = tmp_path / "results.json"

    export_json([sample_run], path)

    data = json.loads(path.read_text(encoding="utf-8"))

    assert isinstance(data, list)
    assert len(data) == 1


def test_export_preserves_nested_values(tmp_path, sample_run):
    path = tmp_path / "results.json"

    export_json(sample_run, path)

    data = json.loads(path.read_text(encoding="utf-8"))

    assert data["inputs"]["config"] == {"optimizer": "adam"}
    assert data["metrics"]["details"] == [1, 2, 3]
    assert data["metrics"]["enabled"] is True
    assert data["metrics"]["optional"] is None


def test_export_creates_parent_directories(tmp_path, sample_run):
    path = tmp_path / "nested" / "directory" / "results.json"

    export_json(sample_run, path)

    assert path.exists()


def test_export_supports_string_path(tmp_path, sample_run):
    path = str(tmp_path / "results.json")

    export_json(sample_run, path)

    assert (tmp_path / "results.json").exists()


def test_export_rejects_empty_sequence(tmp_path):
    with pytest.raises(ValueError, match="empty sequence"):
        export_json([], tmp_path / "results.json")


@pytest.mark.parametrize(
    "invalid_runs",
    [
        None,
        123,
        "invalid",
        b"invalid",
        [Run(function="train", experiment="test", inputs={}), "invalid"],
    ],
)
def test_export_rejects_invalid_input(tmp_path, invalid_runs):
    with pytest.raises(TypeError):
        export_json(invalid_runs, tmp_path / "results.json")


def test_export_does_not_modify_original_run(tmp_path, sample_run):
    original = sample_run.to_dict()

    export_json(sample_run, tmp_path / "results.json")

    assert sample_run.to_dict() == original


def test_export_writes_valid_utf8_json(tmp_path):
    run = Run(
        function="train_model",
        experiment="日本語実験",
        inputs={"description": "模型训练"},
    )
    path = tmp_path / "results.json"

    export_json(run, path)

    content = path.read_text(encoding="utf-8")

    assert "日本語実験" in content
    assert "模型训练" in content
    assert json.loads(content)["experiment"] == "日本語実験"


def test_export_adds_trailing_newline(tmp_path, sample_run):
    path = tmp_path / "results.json"

    export_json(sample_run, path)

    assert path.read_bytes().endswith(b"\n")

# csv tests

def test_export_csv_single_run(tmp_path, sample_run):
    path = tmp_path / "results.csv"

    export_csv(sample_run, path)

    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    assert len(rows) == 1
    assert rows[0]["function"] == sample_run.function
    assert rows[0]["experiment"] == sample_run.experiment
    assert rows[0]["run_id"] == sample_run.run_id


def test_export_csv_multiple_runs(tmp_path, sample_run):
    path = tmp_path / "results.csv"
    second_run = Run(
        function="evaluate",
        experiment="test",
        inputs={},
    )

    export_csv([sample_run, second_run], path)

    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 2
    assert rows[0]["function"] == sample_run.function
    assert rows[1]["function"] == second_run.function


def test_export_csv_preserves_nested_values(tmp_path, sample_run):
    path = tmp_path / "results.csv"

    export_csv(sample_run, path)

    with path.open(encoding="utf-8", newline="") as file:
        row = next(csv.DictReader(file))

    assert json.loads(row["inputs"]) == sample_run.inputs
    assert json.loads(row["metrics"]) == sample_run.metrics
    assert json.loads(row["artifacts"]) == sample_run.artifacts
    assert json.loads(row["other"]) == sample_run.other
    assert json.loads(row["capture_info"]) == sample_run.capture_info


def test_export_csv_creates_parent_directories(tmp_path, sample_run):
    path = tmp_path / "nested" / "directory" / "results.csv"

    export_csv(sample_run, path)

    assert path.exists()


def test_export_csv_supports_string_path(tmp_path, sample_run):
    path = str(tmp_path / "results.csv")

    export_csv(sample_run, path)

    assert (tmp_path / "results.csv").exists()


def test_export_csv_rejects_empty_sequence(tmp_path):
    with pytest.raises(ValueError, match="empty sequence"):
        export_csv([], tmp_path / "results.csv")


@pytest.mark.parametrize(
    "invalid_runs",
    [
        None,
        123,
        "invalid",
        b"invalid",
        [Run(function="train", experiment="test", inputs={}), "invalid"],
    ],
)
def test_export_csv_rejects_invalid_input(tmp_path, invalid_runs):
    with pytest.raises(TypeError):
        export_csv(invalid_runs, tmp_path / "results.csv")


def test_export_csv_writes_header(tmp_path, sample_run):
    path = tmp_path / "results.csv"

    export_csv(sample_run, path)

    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        header = next(reader)

    assert header == [
        "function",
        "experiment",
        "inputs",
        "metrics",
        "artifacts",
        "other",
        "duration_sec",
        "run_id",
        "timestamp",
        "parent_run_id",
        "tags",
        "capture_info",
    ]


def test_export_csv_writes_valid_utf8(tmp_path):
    run = Run(
        function="模型训练",
        experiment="日本語実験",
        inputs={"description": "模型训练"},
    )
    path = tmp_path / "results.csv"

    export_csv(run, path)

    content = path.read_text(encoding="utf-8")

    assert "模型训练" in content
    assert "日本語実験" in content