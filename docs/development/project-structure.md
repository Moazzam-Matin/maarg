# Project Structure

`maarg` follows a `src`-based Python package layout. Its codebase separates execution tracking, input and output capture, run management, querying, presentation, exporting, and storage.

## Repository Layout

```text
maarg/
├── .github/
│   └── workflows/          # CI and documentation deployment
│
├── docs/
│   ├── api-reference/      # Public API documentation
│   ├── assets/             # Documentation images and styles
│   ├── examples/           # Practical usage examples
│   ├── getting-started/    # Installation and quickstart
│   ├── user-guide/         # Feature guides
│   └── development/        # Contribution and development docs
│
├── src/
│   └── maarg/
│       ├── __init__.py
│       ├── _capture.py
│       ├── _convenience.py
│       ├── _display.py
│       ├── _export.py
│       ├── _exceptions.py
│       ├── _models.py
│       ├── _query.py
│       ├── _tracking.py
│       └── storage/
│           ├── __init__.py
│           ├── _base.py
│           └── _sqlite.py
│
├── tests/
│   ├── test_capture.py
│   ├── test_convenience.py
│   ├── test_display.py
│   ├── test_export.py
│   ├── test_models.py
│   ├── test_query.py
│   ├── test_storage.py
│   └── test_tracking.py
│
├── .gitignore
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
├── mkdocs.yml
├── pyproject.toml
└── requirements.txt
```

## Core Package

The implementation lives in `src/maarg/`.

| Module | Responsibility |
| --- | --- |
| `__init__.py` | Public package API and exports |
| `_tracking.py` | `@track` decorator and execution lifecycle |
| `_capture.py` | Input filtering, output classification, and artifact serialization |
| `_models.py` | Run data model |
| `_exceptions.py` | Tracking exceptions and warnings |
| `_query.py` | Run filtering, comparison, and ranking |
| `_convenience.py` | Convenience functions for retrieving and ranking runs |
| `_display.py` | Terminal and notebook result presentation |
| `_export.py` | JSON and CSV export |

### Storage

The `storage/` package separates persistence from tracking logic.

- `_base.py` defines the `StorageBackend` interface.
- `_sqlite.py` implements the built-in SQLite storage backend.
- `__init__.py` exposes the storage package interface.

This separation allows alternative storage backends to be implemented without changing the tracking API.

## Tests

The `tests/` directory contains the automated test suite.

Tests are organized around the package's main responsibilities:

- Tracking and execution lifecycle
- Input and output capture
- Run models
- Querying and convenience APIs
- Storage backends
- Result presentation
- Data export

## Development Configuration

- `pyproject.toml` defines package metadata, dependencies, build configuration, and development tooling.
- `requirements.txt` provides development dependencies.
- `.github/workflows/` contains automated GitHub Actions workflows.
- `mkdocs.yml` configures the documentation website.

This organization keeps the package modular, testable, and lightweight while making individual responsibilities easier to maintain.
