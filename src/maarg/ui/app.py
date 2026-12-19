"""FastAPI application factory for the maarg dashboard."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from maarg.ui.api.health import router as health_router
from maarg.ui.api.runs import router as runs_router
from maarg.ui.storage import ReadOnlySQLiteStorage


def create_app(db_path: str | Path) -> FastAPI:
    """Create the maarg dashboard application."""

    storage = ReadOnlySQLiteStorage(db_path)

    app = FastAPI(
        title="maarg Dashboard",
        description="Local, read-only execution tracking dashboard.",
        version="0.1.0",
    )

    app.state.storage = storage
    app.state.db_path = storage.db_path

    app.include_router(health_router, prefix="/api")
    app.include_router(runs_router, prefix="/api")

    frontend_dist = Path(__file__).parent / "frontend" / "dist"

    if frontend_dist.is_dir():
        app.mount(
            "/",
            StaticFiles(directory=frontend_dist, html=True),
            name="frontend",
        )

    return app
