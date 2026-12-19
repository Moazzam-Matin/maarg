import sys
from types import ModuleType
from unittest.mock import Mock

import pytest

from maarg import _cli


def test_main_help(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["maarg", "--help"])

    with pytest.raises(SystemExit) as exc_info:
        _cli.main()

    assert exc_info.value.code == 0
    assert "ui" in capsys.readouterr().out


def test_ui_help(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["maarg", "ui", "--help"])

    with pytest.raises(SystemExit) as exc_info:
        _cli.main()

    assert exc_info.value.code == 0

    output = capsys.readouterr().out
    assert "--db" in output
    assert "--host" in output
    assert "--port" in output


def test_main_without_command_displays_help(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["maarg"])

    _cli.main()

    assert "usage:" in capsys.readouterr().out


def test_missing_database_exits_with_error(monkeypatch, tmp_path):
    missing_db = tmp_path / "missing.db"
    monkeypatch.setattr(
        sys,
        "argv",
        ["maarg", "ui", "--db", str(missing_db)],
    )

    with pytest.raises(SystemExit, match="Database not found"):
        _cli.main()


def test_missing_uvicorn_shows_installation_instructions(monkeypatch, tmp_path):
    db_path = tmp_path / "runs.db"
    db_path.touch()

    monkeypatch.setattr(
        sys,
        "argv",
        ["maarg", "ui", "--db", str(db_path)],
    )

    original_import = __import__

    def import_without_uvicorn(name, *args, **kwargs):
        if name == "uvicorn":
            raise ImportError("uvicorn unavailable")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr("builtins.__import__", import_without_uvicorn)

    with pytest.raises(SystemExit, match="maarg\\[ui\\]"):
        _cli.main()


def test_missing_fastapi_shows_installation_instructions(monkeypatch, tmp_path):
    db_path = tmp_path / "runs.db"
    db_path.touch()

    monkeypatch.setattr(
        sys,
        "argv",
        ["maarg", "ui", "--db", str(db_path)],
    )

    original_import = __import__

    def import_without_fastapi(name, *args, **kwargs):
        if name == "fastapi":
            raise ImportError("fastapi unavailable")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr("builtins.__import__", import_without_fastapi)

    # Force the application module to load again.
    monkeypatch.delitem(sys.modules, "maarg.ui.app", raising=False)

    with pytest.raises(SystemExit, match="maarg\\[ui\\]"):
        _cli.main()


def test_ui_launches_with_custom_arguments(monkeypatch, tmp_path, capsys):
    db_path = tmp_path / "runs.db"
    db_path.touch()

    fake_app = object()
    create_app = Mock(return_value=fake_app)
    uvicorn_run = Mock()

    fake_uvicorn = ModuleType("uvicorn")
    fake_uvicorn.run = uvicorn_run

    monkeypatch.setitem(sys.modules, "uvicorn", fake_uvicorn)
    monkeypatch.setattr("maarg.ui.app.create_app", create_app)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "maarg",
            "ui",
            "--db",
            str(db_path),
            "--host",
            "0.0.0.0",
            "--port",
            "9000",
        ],
    )

    _cli.main()

    create_app.assert_called_once_with(db_path.resolve())
    uvicorn_run.assert_called_once_with(
        fake_app,
        host="0.0.0.0",
        port=9000,
    )

    output = capsys.readouterr().out
    assert "http://0.0.0.0:9000" in output
    assert str(db_path.resolve()) in output


def test_ui_uses_default_host_and_port(monkeypatch, tmp_path):
    db_path = tmp_path / "runs.db"
    db_path.touch()

    fake_app = object()
    create_app = Mock(return_value=fake_app)
    uvicorn_run = Mock()

    fake_uvicorn = ModuleType("uvicorn")
    fake_uvicorn.run = uvicorn_run

    monkeypatch.setitem(sys.modules, "uvicorn", fake_uvicorn)
    monkeypatch.setattr("maarg.ui.app.create_app", create_app)
    monkeypatch.setattr(
        sys,
        "argv",
        ["maarg", "ui", "--db", str(db_path)],
    )

    _cli.main()

    uvicorn_run.assert_called_once_with(
        fake_app,
        host="127.0.0.1",
        port=8000,
    )
