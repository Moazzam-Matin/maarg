import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from maarg.storage._sqlite import SQLiteStorage
from maarg.ui.app import create_app
from maarg.ui.storage import ReadOnlySQLiteStorage


@pytest.fixture
def database(tmp_path):
    db_path = tmp_path / "runs.db"
    SQLiteStorage(db_path)
    return db_path


def test_create_app_returns_fastapi_instance(database):
    app = create_app(database)

    assert isinstance(app, FastAPI)


def test_create_app_attaches_read_only_storage(database):
    app = create_app(database)

    assert isinstance(app.state.storage, ReadOnlySQLiteStorage)


def test_create_app_stores_database_path(database):
    app = create_app(database)

    assert app.state.db_path == database.resolve()


def test_create_app_rejects_missing_database(tmp_path):
    db_path = tmp_path / "missing.db"

    with pytest.raises(FileNotFoundError):
        create_app(db_path)

    assert not db_path.exists()


def test_health_endpoint_reports_healthy_database(database):
    app = create_app(database)
    client = TestClient(app)

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "available",
    }


def test_health_endpoint_does_not_expose_database_path(database):
    app = create_app(database)
    client = TestClient(app)

    response = client.get("/api/health")

    assert str(database) not in response.text


def test_runs_endpoint_is_registered_in_app(tmp_path):
    from fastapi.testclient import TestClient

    from maarg._models import Run
    from maarg.storage._sqlite import SQLiteStorage

    db_path = tmp_path / "test.db"
    storage = SQLiteStorage(db_path)

    storage.save(
        Run(
            function="train_model",
            experiment="baseline",
            inputs={"learning_rate": 0.01},
        )
    )

    app = create_app(db_path)

    with TestClient(app) as client:
        response = client.get("/api/runs")

    assert response.status_code == 200
    assert len(response.json()["runs"]) == 1
    assert response.json()["runs"][0]["function"] == "train_model"
