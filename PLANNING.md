
<p align="center">
  <img src="https://raw.githubusercontent.com/Moazzam-Matin/maarg/main/docs/assets/maarg_icon.svg" alt="maarg logo" width="120">
</p>

# maarg — Project Planning

**Last Updated:** December 9, 2026  
**Current Version:** 0.5.0  
**Next Planned Release:** 0.5.1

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

|--**Current release: v0.5.0**--|

maarg provides lightweight experiment tracking and AI application execution capture through a Python-native API.

Current capabilities include:

- Function-level tracking through `@track`.
- Tracking of synchronous and asynchronous functions.
- Automatic parent-child execution tracking for nested functions.
- Parent-child relationships preserved through `parent_run_id`.
- SQLite-based local storage with schema migration support.
- SQLite Write-Ahead Logging (WAL) and connection timeouts for improved reliability.
- Run retrieval and filtering.
- Best-run selection and top-N utilities.
- Run comparison.
- Result presentation through `display()`.
- Terminal and Jupyter-friendly representations.
- JSON and CSV exports.
- Structured output capture.
- Internal custom serialization infrastructure.
- Failure-safe tracking and configurable capture behaviour.

The package has an established test suite, GitHub Actions CI workflow, and automated release publishing.

**Core tagline:** Track Experiments with Zero Boilerplate.

The original experiment-tracking functionality remains the foundation of the project. The execution-capture capabilities introduced in v0.5.0 extend that foundation towards AI observability and regression testing.

## 3. Release History

| Version | Major focus | Status |
| --- | --- | --- |
| v0.3.0 | Core experiment tracking and tracking utilities | Released |
| v0.4.0 | Structured output capture and tracking improvements | Released |
| v0.4.1 | Reliability improvements and regression tests | Released |
| v0.4.2 | Documentation and release automation improvements | Released |
| v0.4.3 | Result presentation and data export | Released |
| v0.5.0 | AI execution capture, asynchronous tracking, and parent-child execution tracking | Released |
| v0.6.0 | General-purpose tracking and extensibility improvements | Planned |

**Next planned release:** v0.5.1 — AI Observability Improvements

All previously released functionality should remain supported unless a deliberate compatibility decision is made.

## 4. Architecture

### Current architecture

maarg currently uses the following architectural foundations:

1. **Storage backend interface — Done**
   - SQLite is the current storage implementation.
   - Storage responsibilities are separated from the public tracking API.

2. **Serializer registry — Done**
   - Internal serialization infrastructure is available.
   - A public custom serializer registration API remains planned.

3. **Execution capture and parent-child tracking — Implemented**
   - Synchronous and asynchronous function tracking.
   - Automatic parent-child relationships for nested executions.
   - Parent execution identifiers stored through `parent_run_id`.
   - SQLite schema migration for existing databases.

4. **Capture hooks and callbacks — Not implemented**
   - Potential extension points for more flexible tracking.
   - Planned as a general-purpose improvement for v0.6.0 unless a specific capability is required earlier.

### Future architectural direction

The architecture will evolve to support AI application execution capture.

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

## 7. v0.5.1 Roadmap — AI Observability Improvements

![Planned](https://img.shields.io/badge/Status-Planned-blue?style=flat-square)

**Theme:** Execution Inspection and Capture Improvements.

### Release objective

Build upon the execution-capture foundation introduced in v0.5.0.

Make AI application executions easier to inspect, understand, and debug while improving the reliability of captured inputs and outputs.

The release will focus on completing important parts of the execution-inspection experience without introducing unnecessary infrastructure or compromising maarg's lightweight design.

### P0 — Trace Inspection

Make it possible to inspect an entire execution and its nested operations as a hierarchical trace.

Key objectives:

- Introduce `get_trace(run_id)` to retrieve an execution and its descendants.
- Represent parent-child relationships clearly.
- Make nested execution information easy to navigate.
- Preserve the existing flat-list behaviour of `get_runs()`.
- Support inspection of individual executions and complete execution trees.

### P1 — Improved Execution Presentation

Improve `display()` to make AI executions and failed runs easier to understand.

Key objectives:

- Present string outputs captured as `other` values.
- Surface execution status prominently.
- Display error types and relevant error messages.
- Improve the presentation of failed executions.
- Present execution information consistently across terminal and Jupyter environments.

### P2 — Oversized Input and Output Handling

Improve how maarg handles inputs and outputs that exceed the current capture-size limit.

Key objectives:

- Avoid silently losing oversized input and output values.
- Provide a clear indication when captured content is incomplete.
- Explore configurable truncation behaviour.
- Evaluate optional artifact storage for preserving complete values.
- Keep capture overhead and storage usage under control.

The handling policy should be explicit and predictable, with sensible defaults.

### P3 — Streaming and Async-Generator Support

Extend execution capture to accommodate streaming operations and asynchronous generators.

Key objectives:

- Support tracking functions that produce generator-based outputs.
- Support asynchronous generators.
- Define how yielded values and final outputs are captured.
- Preserve execution duration and exception information.
- Handle partially completed executions and failures safely.
- Maintain compatibility with existing synchronous and asynchronous function tracking.

Streaming support should remain framework-independent rather than being tied to a particular LLM provider.

### P4 — Testing and Documentation

Ensure the new capabilities are reliable and straightforward to use.

Key objectives:

- Add regression tests for trace inspection.
- Test execution presentation for successful and failed runs.
- Test oversized input and output handling.
- Test streaming and asynchronous generator behaviour.
- Document the new APIs and capture behaviour.
- Provide practical examples for inspecting nested AI application executions.

### Release scope

The intended development workflow is:

| Stage | Objective |
| --- | --- |
| Capture | Improve reliability and support streaming execution. |
| Inspect | Navigate complete execution traces. |
| Present | Understand outputs, failures, and execution details. |

The release should preserve existing public API behaviour wherever possible and remain backward-compatible with existing tracking workflows.

## 8. v0.6.0 Roadmap — General-Purpose Tracking and Extensibility

**Theme:** General-purpose improvements previously planned before the AI direction pivot.

The earlier v0.5.0 roadmap contained several improvements to maarg's general-purpose experiment-tracking capabilities.

These features are not being abandoned. They are moved into v0.6.0 so that v0.5.0 can remain exclusively focused on AI.

The exact scope and priorities can be refined as v0.5.0 develops.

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

v0.6.0 is intended to recover and develop the general-purpose improvements from the roadmap that existed before the AI pivot.

The exact implementation order will be determined after v0.5.0, based on what we learn while developing the AI capabilities and the practical value of each feature.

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
| Pivot maarg towards AI Observability and Regression Testing | Establish a clear product direction and solve a meaningful AI development problem. |
| Keep v0.5.0 focused on AI execution capture | Establish the execution-capture foundation without mixing in unrelated general-purpose enhancements. |
| Preserve the pre-pivot general-purpose roadmap in v0.6.0 | Retain earlier plans while allowing v0.5.1 to continue the AI development direction. |
| Build for AI development and testing before production observability | Establish a useful core workflow before expanding into production monitoring. |
| Preserve existing tracking functionality | Build on the work delivered in v0.1–v0.4.3 rather than replacing it. |
| Support standalone and parent-child executions | Allow both simple function tracking and larger AI application execution capture. |
| Prefer automatic nesting with explicit developer control | Minimize instrumentation while preserving developer freedom. |
| Support synchronous and asynchronous execution | Accommodate common Python application patterns. |
| Keep maarg framework-independent | Avoid locking the core package to a particular AI framework. |
| Keep the core lightweight and local-first | Preserve the original product philosophy. |
| Make v0.5.1 the next planned release | Continue improving the AI execution-capture and inspection experience introduced in v0.5.0. |
| Prioritize trace inspection and execution presentation | Make captured executions and their failures easier to understand and debug. |
| Prevent silent loss of oversized inputs and outputs | Ensure developers understand when captured data is truncated or stored separately. |
| Treat streaming and async-generator support as a separate design concern | Handle execution lifecycle, partial outputs, and errors without compromising existing tracking behaviour. |
| Preserve the existing `get_runs()` behaviour | Introduce trace-tree inspection additively rather than changing the existing flat run-retrieval contract. |
| Defer CLI development | Revisit when there is demonstrated demand. |
| Give step-wise logging a dedicated design | Avoid introducing an API without understanding its use cases and storage implications. |
| Make free-form tags a first-class field | Provide a clear and queryable way to organize runs. Planned for v0.6.0. |
| Defer the public custom serializer API | Preserve the existing internal infrastructure while prioritizing the AI development direction. Planned for v0.6.0 unless needed earlier. |
| Keep the dashboard optional | Preserve independence between the core package and UI functionality. |
| Continue Dashboard work on `feature/ui-foundation` | Keep the existing integration work available for future development. |
| Defer XML export | Keep the AI development roadmap focused. Planned for v0.6.0. |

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

- **Last Updated:** December 9, 2026
- **Current release:** v0.5.0
- **Next planned release:** v0.5.1 — AI Observability Improvements
- **Following planned release:** v0.6.0 — General-Purpose Tracking and Extensibility Improvements
