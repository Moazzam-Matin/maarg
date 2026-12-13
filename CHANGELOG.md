# Changelog

All notable changes to maarg are documented here.

## [0.5.1] — Unreleased

### Added

- Added `get_trace()` to reconstruct and inspect parent-child execution hierarchies, including failed runs.
- Added support for tracking synchronous generators and asynchronous generators with `@track`.
- Added streaming execution metadata, including chunk count, total bytes, bounded previews, execution duration, and completion status.
- Added capture information to identify inputs and outputs omitted because they exceed capture limits or cannot be safely captured.

### Improved

- Improved `display()` with hierarchical trace presentation in terminal and Jupyter environments.
- Added execution status and streaming information to run and trace displays.
- Improved oversized input and output handling by recording omission reasons instead of silently discarding values.
- Preserved partial streaming metadata when generators fail or are explicitly closed early.

### Documentation and Testing

- Added documentation and practical examples for trace inspection, streaming, and asynchronous generators.
- Added regression tests for trace reconstruction, execution presentation, oversized value handling, and streaming behaviour.

## [0.5.0] — 2026-12-08

### Added

- Added support for tracking asynchronous functions with `@track`, including execution results, exceptions, and duration.
- Added automatic parent-child execution tracking for nested synchronous and asynchronous functions.
- Added `parent_run_id` to execution records to preserve parent-child relationships in storage.
- Added SQLite schema migration to support existing databases with parent-child tracking.

### Changed

- Enabled SQLite Write-Ahead Logging (WAL) and connection timeouts to improve database reliability under concurrent access.
- Resolved relative database paths to absolute paths and automatically created missing parent directories.
- Increased the default maximum scalar capture size from 1,000 bytes to 32 KiB to accommodate prompt-sized strings and larger outputs.
- Changed string-size checks to use UTF-8 byte length rather than Python object size.

### Improved

- Added cycle detection to prevent recursive collections from breaking output capture.
- Made representation and custom serializer failures safer, preventing capture errors from unnecessarily interrupting application execution.
- Improved capture failure handling to preserve application results and exceptions according to `strict` mode.
- Added regression tests for asynchronous tracking, parent-child execution, SQLite reliability, capture safety, and prompt-sized strings.

## [0.4.3] — 2026-12-05

### Added

- Added `display()` for presenting individual runs, collections of runs, and comparison results.
- Added compact terminal representations and rich HTML representations for Jupyter environments.
- Added `export_json()` to export individual runs and multiple runs while preserving nested data structures.
- Added `export_csv()` to export individual runs and multiple runs, with nested fields serialized as JSON strings.
- Added regression tests and documentation for result presentation and data export.

## [0.4.2] — 2026-11-14

### Changed

- Added a direct Changelog link to the project metadata.
- Added branded Changelog and Discussions buttons to the README.
- Updated the button design to match the maarg logo gradient.
- Added GitHub Actions automation to update the Changelog button with the latest release version.

## [0.4.1] — 2026-11-13

### Fixed

- Handle dictionary outputs with non-string keys safely, preventing key changes during SQLite JSON serialization.

### Added

- Regression tests for non-string dictionary keys.
- SQLite round-trip test to verify structured dictionary outputs retain their values.

### Changed

- Centered the logo and main headings in the Code of Conduct and Security Policy documents.

## [0.4.0] — 2026-11-11

### Added

- Structured dictionary output capture in `run.metrics`, preserving
  JSON-compatible nested dictionaries and lists.
- Support for preserving numeric values, booleans, strings, and `None`
  within structured dictionary outputs.

### Changed

- `top_n()` and `best_run()` continue to rank scalar numeric metrics.
- Boolean values are excluded from numeric metric ranking.
- Updated output capture documentation and regression tests.

## [0.3.1] — 2026-10-04

### Changed

- Updated project metadata and release documentation for the 0.3.1 release.
- Migrated the project license from MIT to Apache License 2.0.
- Updated project documentation, branding, and planning materials.
- Refined package metadata and PyPI-facing project information.

## [0.3.0] — 2026-10-03

### Added

- Failure-safe tracking with `strict` mode for successful runs.
- `MaargTrackingError` and `MaargTrackingWarning` for tracking failures.
- Artifact filename sanitization to prevent path-traversal-style filenames.
- SQLite indexes on `function`, `experiment`, and `timestamp`.
- Extensible serializer registry for custom artifact/result types.

### Changed

- Failure tracking now preserves the original user exception even if
  persistence fails.
- Matplotlib figure capture now uses the serializer registry.

## [0.2.0.post1]

Previous release.
