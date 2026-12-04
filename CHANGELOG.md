# Changelog

All notable changes to maarg are documented here.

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
