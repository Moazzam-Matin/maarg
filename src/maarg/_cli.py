"""Command-line interface for maarg."""

from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    """Run the maarg command-line interface."""

    parser = argparse.ArgumentParser(
        prog="maarg",
        description="maarg execution tracking and observability.",
    )

    subparsers = parser.add_subparsers(dest="command")

    ui_parser = subparsers.add_parser(
        "ui",
        help="Launch the local maarg dashboard.",
    )
    ui_parser.add_argument(
        "--db",
        type=Path,
        default=Path(".maarg") / "runs.db",
        help="Path to the maarg SQLite database.",
    )
    ui_parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host address to bind the dashboard to.",
    )
    ui_parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to run the dashboard on.",
    )

    args = parser.parse_args()

    if args.command == "ui":
        _run_ui(args)
    else:
        parser.print_help()


def _run_ui(args: argparse.Namespace) -> None:
    """Launch the dashboard."""

    try:
        import uvicorn

        from maarg.ui.app import create_app
    except ImportError as exc:
        raise SystemExit(
            "The dashboard dependencies are missing. "
            'Install them with: pip install "maarg[ui]"'
        ) from exc

    db_path = args.db.expanduser().resolve()

    if not db_path.is_file():
        raise SystemExit(f"Database not found: {db_path}")

    app = create_app(db_path)

    print(f"Starting maarg dashboard at http://{args.host}:{args.port}")
    print(f"Database: {db_path}")

    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
