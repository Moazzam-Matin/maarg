
"""Export utilities for maarg results."""

from __future__ import annotations

import csv
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from maarg._models import Run


def export_json(
    runs: Run | Sequence[Run],
    path: str | Path,
) -> None:
    """
    Export one or more runs to a JSON file.

    A single Run is exported as a JSON object.
    A sequence of Runs is exported as a JSON array.

    Args:
        runs: A single Run or a sequence of Run objects.
        path: Destination file path.

    Raises:
        TypeError: If runs contains unsupported objects.
        ValueError: If the sequence is empty.
    """
    if isinstance(runs, Run):
        run_list = [runs]
        single_run = True
    elif isinstance(runs, Sequence) and not isinstance(runs, (str, bytes)):
        run_list = list(runs)
        single_run = False

        if not run_list:
            raise ValueError("Cannot export an empty sequence of runs.")

        if not all(isinstance(run, Run) for run in run_list):
            raise TypeError("All items in runs must be Run objects.")
    else:
        raise TypeError(
            "runs must be a Run object or a sequence of Run objects."
        )

    data: list[dict[str, Any]] = [
        {
            **run.to_dict(),
            "tags": tuple(run.tags),
        }
        for run in run_list
    ]

    data_to_export: dict[str, Any] | list[dict[str, Any]]
    data_to_export = data[0] if single_run else data

    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    with destination.open("w", encoding="utf-8") as file:
        json.dump(
            data_to_export,
            file,
            indent=4,
            ensure_ascii=False,
        )
        file.write("\n")


def export_csv(
    runs: Run | Sequence[Run],
    path: str | Path,
) -> None:
    """
    Export one or more runs to a CSV file.

    Each run is written as one row. Nested fields are serialized
    as JSON strings.

    Args:
        runs: A single Run or a sequence of Run objects.
        path: Destination file path.

    Raises:
        TypeError: If runs contains unsupported objects.
        ValueError: If the sequence is empty.
    """
    if isinstance(runs, Run):
        run_list: list[Run] = [runs]
    elif isinstance(runs, Sequence) and not isinstance(runs, (str, bytes)):
        if not runs:
            raise ValueError("Cannot export an empty sequence of runs.")

        run_list = []
        for run in runs:
            if not isinstance(run, Run):
                raise TypeError("All items in runs must be Run objects.")
            run_list.append(run)
    else:
        raise TypeError(
            "runs must be a Run object or a sequence of Run objects."
        )

    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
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

    with destination.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for run in run_list:
            row = run.to_dict()

            for field in (
                "inputs",
                "metrics",
                "artifacts",
                "other",
                "tags",
                "capture_info",
            ):
                row[field] = json.dumps(
                    row[field],
                    ensure_ascii=False,
                )

            writer.writerow(row)
