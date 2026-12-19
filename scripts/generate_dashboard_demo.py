
"""Generate realistic demo runs for the maarg dashboard."""

from __future__ import annotations

import random
import time
from pathlib import Path

from maarg import SQLiteStorage, tag, track

ROOT = Path(__file__).resolve().parents[1]
DEMO_DIR = ROOT / ".maarg" / "dashboard-demo"
DB_PATH = DEMO_DIR / "runs.db"
ARTIFACTS_DIR = DEMO_DIR / "artifacts"

FUNCTIONS = [
    "preprocess_data",
    "train_model",
    "evaluate_model",
    "generate_recommendations",
    "batch_predict",
]

EXPERIMENTS = [
    "baseline",
    "collaborative-filtering",
    "matrix-factorization",
    "hyperparameter-tuning",
]

DATASETS = [
    "movielens-100k",
    "movielens-1m",
    "customer-events",
    "product-interactions",
]

TAG_GROUPS = [
    ("baseline", "cpu"),
    ("candidate", "gpu"),
    ("production", "batch"),
    ("debug", "v2"),
]


def make_tracked_task(function_name, experiment, storage):
    """Create a tracked streaming task."""

    def task(dataset, learning_rate, batch_size, seed, should_fail=False):
        rng = random.Random(seed)

        time.sleep(rng.uniform(0.02, 0.12))
        yield f"Started processing {dataset}"

        if should_fail:
            raise RuntimeError("Simulated model execution failure")

        time.sleep(rng.uniform(0.02, 0.12))
        yield f"Processed batch size {batch_size}"

        return {
            "accuracy": round(rng.uniform(0.72, 0.98), 4),
            "precision": round(rng.uniform(0.70, 0.97), 4),
            "recall": round(rng.uniform(0.68, 0.96), 4),
            "rmse": round(rng.uniform(0.15, 1.2), 4),
            "loss": round(rng.uniform(0.01, 0.8), 4),
        }

    task.__name__ = function_name

    return track(
        task,
        experiment=experiment,
        tags=("dashboard-demo",),
        storage=storage,
        artifacts_dir=ARTIFACTS_DIR,
    )


def main():
    if DB_PATH.exists():
        raise FileExistsError(
            f"Demo database already exists: {DB_PATH}\n"
            "Remove it manually before generating a fresh dataset."
        )

    DEMO_DIR.mkdir(parents=True, exist_ok=True)

    storage = SQLiteStorage(db_path=DB_PATH)

    generated = {
        "completed": 0,
        "closed_early": 0,
        "failed": 0,
    }

    seed = 42

    for experiment_index, experiment in enumerate(EXPERIMENTS):
        for function_index, function_name in enumerate(FUNCTIONS):
            tracked_task = make_tracked_task(
                function_name,
                experiment,
                storage,
            )

            for repeat in range(3):
                seed += 1

                should_fail = repeat == 1 and function_index == 0
                should_close_early = repeat == 1 and function_index == 1

                dataset = DATASETS[
                    (function_index + repeat) % len(DATASETS)
                ]

                tags = TAG_GROUPS[
                    (experiment_index + function_index + repeat)
                    % len(TAG_GROUPS)
                ]

                with tag(*tags):
                    stream = tracked_task(
                        dataset=dataset,
                        learning_rate=round(
                            random.Random(seed).uniform(0.0001, 0.05),
                            5,
                        ),
                        batch_size=32 * (repeat + 1),
                        seed=seed,
                        should_fail=should_fail,
                    )

                    try:
                        if should_close_early:
                            next(stream)
                            stream.close()
                            generated["closed_early"] += 1

                        else:
                            list(stream)

                            if should_fail:
                                generated["failed"] += 1
                            else:
                                generated["completed"] += 1

                    except RuntimeError:
                        generated["failed"] += 1

    print("\nDashboard demo data generated successfully.")
    print(f"Database: {DB_PATH}")
    print(f"Total runs: {sum(generated.values())}")

    for status, count in generated.items():
        print(f"{status}: {count}")


if __name__ == "__main__":
    main()
