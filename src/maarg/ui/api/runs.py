"""Run listing endpoints for the maarg dashboard."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request

router = APIRouter()
LIMIT_QUERY = Query(default=50, ge=1, le=100)
OFFSET_QUERY = Query(default=0, ge=0)
FUNCTION_QUERY = Query(default=None)
EXPERIMENT_QUERY = Query(default=None)
STATUS_QUERY = Query(
    default=None,
    pattern="^(success|completed|closed_early|failed)$",
)
TAGS_QUERY = Query(default=None)


@router.get("/runs")
def list_runs(
    request: Request,
    limit: int = LIMIT_QUERY,
    offset: int = OFFSET_QUERY,
    function: str | None = FUNCTION_QUERY,
    experiment: str | None = EXPERIMENT_QUERY,
    status: str | None = STATUS_QUERY,
    tags: list[str] | None = TAGS_QUERY,
) -> dict[str, Any]:
    """Return a filtered, paginated list of run summaries."""

    storage = request.app.state.storage

    records = storage.list_page(
        limit=limit + 1,
        offset=offset,
        function=function,
        experiment=experiment,
        status=status,
        tags=tags,
    )

    has_more = len(records) > limit
    records = records[:limit]

    runs = [
        {
            "run_id": run.run_id,
            "function": run.function,
            "experiment": run.experiment,
            "status": run.other.get("status", "success"),
            "duration_sec": run.duration_sec,
            "timestamp": run.timestamp,
            "parent_run_id": run.parent_run_id,
            "tags": list(run.tags),
        }
        for run in records
    ]

    return {
        "runs": runs,
        "limit": limit,
        "offset": offset,
        "has_more": has_more,
    }


@router.get("/runs/{run_id}")
def get_run(
    run_id: str,
    request: Request,
) -> dict[str, Any]:
    """Return the complete details of a run."""

    storage = request.app.state.storage
    run = storage.get_by_id(run_id)

    if run is None:
        raise HTTPException(
            status_code=404,
            detail="Run not found.",
        )

    return {
        "run_id": run.run_id,
        "function": run.function,
        "experiment": run.experiment,
        "status": run.other.get("status", "success"),
        "timestamp": run.timestamp,
        "duration_sec": run.duration_sec,
        "parent_run_id": run.parent_run_id,
        "inputs": run.inputs,
        "metrics": run.metrics,
        "artifacts": run.artifacts,
        "other": run.other,
        "capture_info": run.capture_info,
        "tags": list(run.tags),
    }
