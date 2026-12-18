"""Tests for the maarg dashboard runs API."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from maarg._models import Run
from maarg.storage._sqlite import SQLiteStorage
from maarg.ui.api.runs import router
from maarg.ui.storage import ReadOnlySQLiteStorage


@pytest.fixture
def client(tmp_path):
    db_path = tmp_path / "test.db"

    writable_storage = SQLiteStorage(db_path)

    writable_storage.save(
        Run(
            function="train_model",
            experiment="baseline",
            inputs={"learning_rate": 0.01},
            metrics={"accuracy": 0.95},
            duration_sec=1.25,
            tags=("training", "baseline"),
            run_id="run-train-001",
        )
    )

    writable_storage.save(
        Run(
            function="evaluate_model",
            experiment="baseline",
            inputs={},
            other={"status": "failed"},
            duration_sec=0.5,
            run_id="run-evaluate-001",
        )
    )

    app = FastAPI()
    app.state.storage = ReadOnlySQLiteStorage(db_path)
    app.include_router(router, prefix="/api")

    return TestClient(app)


def test_list_runs_returns_paginated_response(client):
    response = client.get("/api/runs")

    assert response.status_code == 200

    data = response.json()

    assert len(data["runs"]) == 2
    assert data["limit"] == 50
    assert data["offset"] == 0
    assert data["has_more"] is False


def test_list_runs_returns_expected_summary_fields(client):
    response = client.get("/api/runs")

    runs = response.json()["runs"]
    run = next(item for item in runs if item["function"] == "train_model")

    assert run["function"] == "train_model"
    assert run["experiment"] == "baseline"
    assert run["status"] == "success"
    assert run["duration_sec"] == 1.25
    assert run["parent_run_id"] is None
    assert run["tags"] == ["training", "baseline"]


def test_list_runs_preserves_failed_status(client):
    response = client.get("/api/runs")

    runs = response.json()["runs"]
    run = next(item for item in runs if item["function"] == "evaluate_model")

    assert run["status"] == "failed"


def test_list_runs_respects_limit_and_offset(client):
    first_page = client.get("/api/runs?limit=1&offset=0").json()
    second_page = client.get("/api/runs?limit=1&offset=1").json()

    assert len(first_page["runs"]) == 1
    assert first_page["has_more"] is True

    assert len(second_page["runs"]) == 1
    assert second_page["has_more"] is False

    assert first_page["runs"][0]["run_id"] != second_page["runs"][0]["run_id"]


@pytest.mark.parametrize(
    "params",
    [
        {"limit": 0},
        {"limit": 101},
        {"offset": -1},
    ],
)
def test_list_runs_rejects_invalid_pagination(client, params):
    response = client.get("/api/runs", params=params)

    assert response.status_code == 422


def test_list_runs_filters_by_function(client):
    response = client.get(
        "/api/runs",
        params={"function": "train_model"},
    )

    assert response.status_code == 200

    runs = response.json()["runs"]
    assert len(runs) == 1
    assert runs[0]["function"] == "train_model"


def test_list_runs_filters_by_experiment(client):
    response = client.get(
        "/api/runs",
        params={"experiment": "baseline"},
    )

    assert response.status_code == 200
    assert len(response.json()["runs"]) == 2


@pytest.mark.parametrize(
    ("status", "expected_function"),
    [
        ("success", "train_model"),
        ("failed", "evaluate_model"),
    ],
)
def test_list_runs_filters_by_status(client, status, expected_function):
    response = client.get(
        "/api/runs",
        params={"status": status},
    )

    assert response.status_code == 200

    runs = response.json()["runs"]
    assert len(runs) == 1
    assert runs[0]["function"] == expected_function
    assert runs[0]["status"] == status


def test_list_runs_filters_by_repeated_tags(client):
    response = client.get(
        "/api/runs",
        params=[
            ("tags", "training"),
            ("tags", "baseline"),
        ],
    )

    assert response.status_code == 200

    runs = response.json()["runs"]
    assert len(runs) == 1
    assert runs[0]["function"] == "train_model"


def test_list_runs_combines_filters(client):
    response = client.get(
        "/api/runs",
        params={
            "function": "train_model",
            "experiment": "baseline",
            "status": "success",
        },
    )

    assert response.status_code == 200

    runs = response.json()["runs"]
    assert len(runs) == 1
    assert runs[0]["function"] == "train_model"


def test_list_runs_rejects_invalid_status(client):
    response = client.get(
        "/api/runs",
        params={"status": "pending"},
    )

    assert response.status_code == 422


def test_get_run_returns_complete_details(client):
    response = client.get("/api/runs/run-train-001")

    assert response.status_code == 200

    run = response.json()

    assert run["run_id"] == "run-train-001"
    assert run["function"] == "train_model"
    assert run["experiment"] == "baseline"
    assert run["status"] == "success"
    assert run["duration_sec"] == 1.25
    assert run["inputs"] == {"learning_rate": 0.01}
    assert run["metrics"] == {"accuracy": 0.95}
    assert run["tags"] == ["training", "baseline"]
    assert run["artifacts"] == []
    assert run["other"] == {}


def test_get_run_returns_failed_run(client):
    response = client.get("/api/runs/run-evaluate-001")

    assert response.status_code == 200

    run = response.json()

    assert run["function"] == "evaluate_model"
    assert run["status"] == "failed"


def test_get_run_returns_404_for_unknown_id(client):
    response = client.get("/api/runs/unknown-run")

    assert response.status_code == 404
    assert response.json()["detail"] == "Run not found."
