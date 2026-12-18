"""Health endpoint for the maarg dashboard."""

import sqlite3

from fastapi import APIRouter, Request

router = APIRouter()


@router.get("/health")
def health_check(request: Request) -> dict[str, str]:
    """Return application and database availability."""

    storage = request.app.state.storage

    try:
        storage.check_health()
    except sqlite3.Error:
        return {
            "status": "unhealthy",
            "database": "unavailable",
        }

    return {
        "status": "healthy",
        "database": "available",
    }
