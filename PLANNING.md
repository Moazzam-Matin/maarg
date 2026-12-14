
<p align="center">
  <img src="https://raw.githubusercontent.com/Moazzam-Matin/maarg/main/docs/assets/maarg_icon.svg" alt="maarg logo" width="120">
</p>

# Project Planning

**Last Updated:** December 15, 2026
**Current Version:** 0.5.1
**Next Planned Release:** To be determined

---

## 1. Project Vision

maarg aims to make experiment tracking simple, lightweight, and accessible to Python developers.

The original goal was to provide experiment tracking without requiring developers to introduce complex infrastructure or add significant instrumentation to their code.

As the project evolves, maarg is expanding towards AI observability and regression testing while preserving its original philosophy:

- Lightweight and Python-native.
- Local-first by default.
- Framework-independent.
- Minimal instrumentation.
- Failure-safe tracking.
- Useful insights without unnecessary infrastructure.

The long-term goal is to help developers understand, inspect, compare, evaluate, and test the behaviour of their AI applications.

## 2. Current Project Status

![Current Release](https://img.shields.io/badge/current%20release-v0.5.1-brightgreen)

maarg provides lightweight experiment tracking and AI application execution capture through a Python-native API.

Current capabilities include:

- Function-level tracking through `@track`.
- Tracking of synchronous and asynchronous functions.
- Automatic parent-child execution tracking for nested functions.
- Parent-child relationships preserved through `parent_run_id`.
- Reconstruction of nested execution hierarchies through `get_trace()`.
- SQLite-based local storage with schema migration support.
- SQLite Write-Ahead Logging (WAL) and connection timeouts for improved reliability.
- Run retrieval and filtering.
- Best-run selection and top-N utilities.
- Run comparison.
- Result presentation through `display()`.
- Hierarchical trace visualization.
- Terminal and Jupyter-friendly representations.
- JSON and CSV exports.
- Structured output capture.
- Internal custom serialization infrastructure.
- Synchronous and asynchronous generator tracking.
- Streaming metadata capture, including chunk counts, total bytes yielded, and bounded previews.
- Preservation of partial stream metadata when execution fails or a generator closes early.
- Capture diagnostics explaining why certain inputs or outputs were omitted.
- Failure-safe tracking and configurable capture behaviour.

The package has an established test suite, GitHub Actions CI workflow, and automated release publishing.

**Core tagline:** Track Experiments with Zero Boilerplate.

The original experiment-tracking functionality remains the foundation of the project. The execution-capture capabilities introduced in v0.5.0 and expanded in v0.5.1 extend that foundation towards AI observability and regression testing.

## 3. Release History

| Version | Major focus | Status |
| --- | --- | --- |
| v0.3.0 | Core experiment tracking and tracking utilities | Released |
| v0.4.0 | Structured output capture and tracking improvements | Released |
| v0.4.1 | Reliability improvements and regression tests | Released |
| v0.4.2 | Documentation and release automation improvements | Released |
| v0.4.3 | Result presentation and data export | Released |
| v0.5.0 | AI execution capture, asynchronous tracking, and parent-child execution tracking | Released |
| v0.5.1 | Nested trace inspection, streaming and async generator tracking, and capture diagnostics | Released |
| v0.6.0 | General-purpose tracking, extensibility, and local UI introduction | Planned |

**Next planned release:** To be determined.

All previously released functionality should remain supported unless a deliberate compatibility decision is made.

## 4. Architecture

### Current architecture

maarg currently uses the following architectural foundations:

1. **Storage backend interface — Done**
   - SQLite is the current storage implementation.
   - Storage responsibilities are separated from the public tracking API.

2. **Serializer registry — Done**
   - Internal serialization infrastructure is available.
   - A public custom serializer registration API remains a possible future extension.

3. **Execution capture and parent-child tracking — Implemented**
   - Synchronous and asynchronous function tracking.
   - Automatic parent-child relationships for nested executions.
   - Parent execution identifiers stored through `parent_run_id`.
   - SQLite schema migration for existing databases.
   - Reconstruction of execution hierarchies through `get_trace()`.

4. **Generator and streaming capture — Implemented**
   - Synchronous and asynchronous generator tracking.
   - Streaming metadata capture, including chunk counts, yielded bytes, and bounded previews.
   - Preservation of partial metadata when streams fail or close early.
   - Support for generator lifecycle operations.

5. **Capture hooks and callbacks — Not implemented**
   - Potential extension points for more flexible tracking.
   - No release commitment has been made for this capability.

### Future architectural direction

The architecture will continue to evolve to support AI application execution capture while preserving maarg's lightweight, local-first approach.

The execution model should support:

- Standalone executions.
- Parent and child executions.
- A parent execution representing a larger AI application invocation.
- Child executions representing individual operations within that invocation.
- Optional parent-child relationships.
- Automatic nesting where appropriate.
- Explicit developer control over execution relationships.
- Synchronous and asynchronous functions.
- Nested synchronous and asynchronous execution.
- Concurrent execution without accidental context mixing.

The design must preserve the existing standalone tracking experience.

The objective is to make it possible to understand an AI application's execution as a whole while retaining the ability to inspect individual operations.

Implementation details will be decided incrementally during development rather than prematurely fixing the internal architecture.

## 5. v0.4.3 — Result Presentation and Data Export

![Released](https://img.shields.io/badge/Status-Released-brightgreen?style=flat-square)

v0.4.3 improved how developers inspect and share experiment-tracking results.

### Result presentation

- `display()` supports individual `Run` objects.
- `display()` supports lists of runs.
- `display()` supports comparison dictionaries.
- Terminal-friendly `Run.__repr__`.
- Jupyter HTML representation through `_repr_html_`.
- HTML escaping for safe presentation.
- Optional IPython integration.

### Data export

- `export_json()` for JSON export.
- `export_csv()` for CSV export.

### Release validation

- Test suite passed: 144 tests.
- Ruff checks passed.
- Mypy checks passed.
- Package build completed.
- Twine validation passed.
- GitHub release published.
- PyPI publication workflow completed successfully.

These capabilities form part of the foundation for inspecting AI executions in future releases.

## 6. v0.5.0 — AI Execution Capture

![Released](https://img.shields.io/badge/Status-Released-brightgreen?style=flat-square)

**Release date:** December 8, 2026

**Theme:** AI Observability Foundation.

**Product direction:** A lightweight, Python-native toolkit for developing and testing reliable AI applications.

### Release objective

Establish the execution-capture foundation needed to understand how AI applications behave.

The release focused on extending maarg's existing function-level tracking to support asynchronous execution and nested application workflows, while preserving its lightweight and framework-independent design.

### Delivered capabilities

- Tracking of synchronous and asynchronous functions through `@track`.
- Capture of execution results, exceptions, and duration.
- Automatic parent-child execution tracking for nested synchronous and asynchronous functions.
- Storage of parent-child relationships through `parent_run_id`.
- SQLite schema migration to support existing databases.
- Improved database reliability through Write-Ahead Logging (WAL) and connection timeouts.
- Increased default scalar capture size to 32 KiB.
- Improved capture safety, including cycle detection and safer serialization and representation failures.
- Regression tests covering asynchronous tracking, nested executions, database reliability, and capture behaviour.

### Release outcome

v0.5.0 established the foundation for capturing AI application executions and representing their nested execution relationships.

The release did not complete the broader AI observability and regression-testing workflow. Further improvements to execution inspection, output handling, evaluation, and regression testing remain part of the project's future development.

### Original development direction

The broader product direction remains:

| Stage | Objective |
| --- | --- |
| Capture | Record application executions and their relationships. |
| Inspect | Understand individual executions and nested traces. |
| Compare | Identify differences between executions. |
| Evaluate | Record and compare evaluation results. |
| Test | Detect meaningful regressions in application behaviour. |

v0.5.0 delivered the initial capture foundation. Subsequent releases will build upon it incrementally.

## 7. v0.5.1 — AI Observability Improvements

![Released](https://img.shields.io/badge/Status-Released-brightgreen?style=flat-square)

**Theme:** Execution Inspection and Capture Improvements.

v0.5.1 built upon the execution-capture foundation introduced in v0.5.0.

### Delivered capabilities

- **Trace inspection:** Introduced `get_trace()` to reconstruct nested execution hierarchies.
- **Execution presentation:** Improved `display()` with hierarchical trace visualization and clearer execution details.
- **Capture diagnostics:** Added `capture_info` to explain omitted inputs and outputs.
- **Streaming support:** Added synchronous and asynchronous generator tracking.
- **Partial stream capture:** Preserved stream metadata when generators fail or close early.
- **Testing and documentation:** Expanded regression tests and documented the new capabilities.

The release maintained maarg's lightweight, framework-independent approach and backward compatibility with existing tracking workflows.

## 8. v0.6.0 Roadmap — General-Purpose Tracking and Extensibility

**Theme:** General-purpose improvements previously planned before the AI direction pivot.

The earlier roadmap contained several improvements to maarg's general-purpose experiment-tracking capabilities.

These features are not being abandoned. They have been retained in the v0.6.0 roadmap alongside the project's continued development towards AI observability.

The exact scope and priorities will be refined based on lessons from v0.5.1, practical development needs, and user feedback.

### A. Public Custom Serializer API

Expose the existing serializer registration infrastructure through a public API.

Potential objectives:

- Public `register_serializer()` function.
- Export the function through the package's public interface.
- Allow developers to register custom serializers.
- Support complex artifacts that are not adequately represented by the default serialization behaviour.
- Preserve optional usage and lightweight defaults.

The design should avoid automatically serializing large objects or introducing unnecessary overhead.

### B. Step-wise and Imperative Logging

Explore a dedicated API for logging values during a function's execution.

Potential use cases:

- Logging metrics across training epochs.
- Recording intermediate experiment results.
- Capturing values generated during long-running operations.
- Supporting workflows that do not fit naturally into a single function-level capture.

The API and storage implications require further design.

### C. Free-form Execution Tags

Introduce first-class support for tags associated with runs.

Potential objectives:

- Add a `Run.tags` field.
- Allow developers to attach free-form labels to runs.
- Support filtering by tags.
- Support grouping or organizing runs using tags.

Tags should be a first-class concept rather than being hidden inside an arbitrary metadata field.

### D. Capture Hooks and Callbacks

Introduce optional hooks and callbacks for developers who need more control over tracking behaviour.

Potential objectives:

- Provide extension points around capture operations.
- Allow custom behaviour at appropriate stages of tracking.
- Preserve the simplicity of the default tracking experience.
- Avoid forcing callback configuration on ordinary users.

### E. Optional Local Dashboard

Continue exploring a local dashboard for inspecting and working with experiment data.

An existing branch, `feature/ui-foundation`, has been opened for Dashboard integration.

The dashboard should:

- Remain optional.
- Work with maarg's local-first philosophy.
- Avoid making the core package dependent on UI libraries.
- Reuse the existing tracking and storage foundations.
- Provide a useful interface for inspecting and comparing runs.

The dashboard should not distract from the core Python workflow or introduce unnecessary infrastructure.

### F. XML Export

Explore XML as an additional export format.

The implementation should follow the existing export design and remain consistent with maarg's lightweight approach.

### G. Storage Backend Improvements

Evaluate whether additional storage backend options are justified.

Potential objectives:

- Review the current storage abstraction.
- Identify practical use cases for alternative backends.
- Improve extensibility without introducing unnecessary complexity.
- Preserve SQLite as the straightforward local default unless there is a clear reason to change it.

### Ongoing responsibilities

The following are continuous quality responsibilities rather than standalone release features:

- Serialization reliability.
- Test coverage and test quality.
- Documentation maintenance.
- Backward compatibility.
- Performance and reliability improvements.

### v0.6.0 scope

v0.6.0 retains the general-purpose tracking and extensibility improvements identified before the AI direction pivot.

The exact implementation order, priorities, and release scope will be determined when planning the release, based on practical requirements, development experience, and the value of each feature.

## 9. Non-goals

The following boundaries guide maarg's development and help prevent unnecessary expansion of the project's scope.

### Production infrastructure

The immediate development direction focuses on local AI application development, inspection, and testing.

The following are not current objectives:

- Hosted observability platform.
- Distributed server infrastructure.
- Production monitoring platform.
- Authentication and governance systems.
- Model registry.

Production AI observability remains a possible future direction rather than an immediate development objective.

### Full AI platform

maarg aims to provide lightweight execution tracking, inspection, and regression-testing capabilities. It is not intended to become a complete AI development platform.

The project does not aim to:

- Replace dedicated AI evaluation platforms.
- Build a complete AI evaluation ecosystem.
- Provide built-in integrations for every AI framework.
- Become a full AI orchestration platform.

maarg should complement existing AI development tools rather than reproduce their entire functionality.

### Unnecessary complexity

The project should preserve its lightweight, Python-native, and local-first philosophy.

The following should be avoided unless there is a demonstrated need:

- Heavyweight background tracking.
- Mandatory external infrastructure.
- Complex plugin architecture without demonstrated demand.
- Making the core package dependent on a dashboard or UI framework.
- Unnecessary dependencies or instrumentation requirements.

### Existing ecosystem replacement

maarg is not intended to replace:

- Airflow.
- Optuna.
- Ray.
- Dedicated Python testing frameworks.
- Dedicated model-serving or orchestration platforms.

maarg should complement existing Python tools rather than attempt to reproduce their entire functionality.

These boundaries may be reconsidered as the project matures, but expansion should be driven by demonstrated user needs and aligned with maarg's core philosophy.

## 10. Project Decisions

The following decisions guide the project's direction and development.

| Decision | Rationale |
| --- | --- |
| Pivot maarg towards AI Observability and Regression Testing | Establish a clear product direction while building on its experiment-tracking foundation. |
| Preserve existing tracking functionality | Build on the work delivered in v0.1–v0.5.1 rather than replacing it. |
| Support standalone and parent-child executions | Allow both simple function tracking and larger AI application execution capture. |
| Prefer automatic nesting with explicit developer control | Minimize instrumentation while preserving developer freedom. |
| Support synchronous and asynchronous execution | Accommodate common Python application patterns. |
| Keep maarg framework-independent | Avoid locking the core package to a particular AI framework. |
| Keep the core lightweight and local-first | Preserve the original product philosophy. |
| Prioritize execution inspection and trace visibility | Make captured executions and their failures easier to understand and debug. |
| Preserve the existing `get_runs()` behaviour | Keep trace-tree inspection additive rather than changing the flat run-retrieval contract. |
| Support streaming and async-generator tracking | Capture streaming execution lifecycle, partial outputs, and failures. |
| Make capture limitations visible | Help developers understand when inputs or outputs are omitted or incompletely captured. |
| Defer CLI development | Revisit when there is demonstrated demand. |
| Give step-wise logging a dedicated design | Avoid introducing an API without understanding its use cases and storage implications. |
| Defer the public custom serializer API | Preserve the existing internal infrastructure while evaluating the need for public extensibility. |
| Keep the dashboard optional | Preserve independence between the core package and UI functionality. |
| Continue exploring the local dashboard | Build on the existing `feature/ui-foundation` work while retaining the local-first philosophy. |
| Defer XML export | Keep development focused on capabilities with clearer immediate value. |
| Retain the general-purpose tracking and extensibility roadmap for v0.6.0 | Preserve previously identified improvements without committing to v0.6.0 as the immediate next release. |
| Evaluate future features incrementally | Let implementation experience and user needs determine priorities and release scope. |

These decisions may be refined as implementation reveals practical requirements. Changes should be recorded here rather than treating early assumptions as permanent technical constraints.

## 11. Release Checklist

### Pre-release

- [ ] Confirm release scope.
- [ ] Update version number.
- [ ] Update changelog.
- [ ] Update documentation.
- [ ] Review public API changes.
- [ ] Check backward compatibility.
- [ ] Review dependencies.

### Quality checks

- [ ] Run the complete test suite.
- [ ] Review test coverage.
- [ ] Run Ruff checks.
- [ ] Run Mypy checks.
- [ ] Verify supported Python versions.
- [ ] Check for unintended regressions.

### Build validation

- [ ] Remove existing `build/` and `dist/` directories.
- [ ] Build the package using `python -m build`.
- [ ] Validate distributions using `twine check dist/*`.
- [ ] Verify the generated wheel and source distribution.

### GitHub release

- [ ] Merge the release changes.
- [ ] Create the version tag.
- [ ] Publish the GitHub release.
- [ ] Verify release assets and notes.
- [ ] Verify release automation.

### PyPI publication

- [ ] Verify the publishing workflow.
- [ ] Publish through the configured trusted publishing workflow.
- [ ] Verify the package version on PyPI.
- [ ] Check publication provenance and attestations where available.
- [ ] Test installation from PyPI in a clean environment.

### Post-release

- [ ] Verify the installed package.
- [ ] Review GitHub Actions results.
- [ ] Review PyPI release information.
- [ ] Perform a post-release health check.
- [ ] Record any issues for the next development cycle.

## 12. Project Identity

**Name:** maarg

**Meaning:** मार्ग — Hindi for path or route.

**Category:** AI Observability and Regression Testing.

**Positioning:** A lightweight, Python-native toolkit for developing and testing reliable AI applications.

**Product promise:** Understand what happened. Compare what changed. Catch regressions before deployment.

**Core tagline:** Track Experiments with Zero Boilerplate.

**Package name:** `maarg`

**License:** Apache-2.0

**Language:** Python

**Current storage:** SQLite

**GitHub repository:** [![GitHub Repo](https://img.shields.io/badge/GitHub-Repository-181717?logo=github)](https://github.com/Moazzam-Matin/maarg)

**PyPI package:** [![PyPI Version](https://img.shields.io/pypi/v/maarg)](https://pypi.org/project/maarg/)

---

- **Last Updated:** December 15, 2026
- **Current release:** v0.5.1
- **Next planned release:** Not Determined
- **Retained roadmap:** v0.6.0 — General-Purpose Tracking, Extensibility, and Local UI Introduction
