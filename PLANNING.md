
<p align="center">
  <img src="https://raw.githubusercontent.com/Moazzam-Matin/maarg/main/docs/assets/maarg_icon.svg" alt="maarg logo" width="120">
</p>

# Project Planning

- **Last Updated:** December 15, 2026
- **Current Version:** 0.5.1
- **Next Planned Release:** 0.6.0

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

### v0.6.0 — Planned

**Theme:** General-Purpose Tracking, Extensibility, and Local UI Introduction

**Primary objectives:**

- First-class optional execution tags.
- Introduction of maarg's first optional local UI.
- Initial run browsing, inspection, trace visualization, and comparison.

**Additional candidates:**

- Public custom serializer registration API.
- Step-wise and imperative logging.
- Capture hooks and callbacks.
- Storage backend improvements.

**Status:** Planned — final scope subject to refinement.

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

### Planned Architecture Extensions (v0.6.0)

The following capabilities and candidates are being considered for v0.6.0. They are not yet implemented.

#### **First-Class Execution Tags**

- Add optional, user-defined tags to individual runs.
- Store tags independently from structural parent-child relationships.
- Support filtering and displaying runs by tags.
- Tags must remain optional; existing tracking workflows must work unchanged.

#### **Optional Local UI**

- Introduce maarg's first local interface for browsing and inspecting recorded executions.
- Reuse existing tracking, storage, querying, and trace-reconstruction foundations.
- Provide run inspection, trace hierarchy, tag visibility, and basic run comparison.
- Keep the UI optional and avoid introducing UI dependencies into maarg's core tracking functionality.

#### **Extensibility**

- Evaluate a public custom serializer registration API.
- Explore step-wise and imperative logging for intermediate execution data.
- Evaluate optional capture hooks and callbacks.

These extensions must preserve maarg's zero-boilerplate design. Basic tracking through `@track` must not require additional setup, configuration, or instrumentation.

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

## 8. v0.6.0 Roadmap — General-Purpose Tracking, Extensibility, and Local UI

![Status: Planned](https://img.shields.io/badge/status-planned-blue)

**Theme:** General-purpose tracking, developer extensibility, and the introduction of maarg's first local UI.

### Release objective

v0.6.0 aims to extend maarg's general-purpose tracking capabilities while introducing an optional local interface for inspecting and working with recorded executions.

The release will build on the existing tracking, storage, querying, and trace-reconstruction foundations.

The development must preserve maarg's core philosophy:

- Lightweight and Python-native.
- Local-first by default.
- Framework-independent.
- Minimal instrumentation.
- Backward compatibility wherever practical.
- Optional functionality without unnecessary dependencies.

### Zero-Boilerplate Design Constraint

Zero boilerplate remains a core, non-negotiable principle of maarg.

Every new capability introduced in v0.6.0 must be optional and must not add setup or instrumentation requirements to existing basic tracking workflows.

In practice:

- Basic tracking must continue to work by simply applying `@track` to a function.
- Advanced capabilities must not require users to configure infrastructure, schemas, or additional services just to use basic tracking.
- Optional features must integrate with the existing tracking and storage foundations wherever practical.
- If a feature introduces unnecessary complexity or compromises the zero-boilerplate experience, its API must be redesigned or the feature deferred.

### A. First-Class Execution Tags

Introduce explicit, user-defined tags as a first-class property of individual runs.

**Objectives:**

- Add a dedicated `Run.tags` field.
- Allow developers to attach multiple descriptive tags to executions.
- Support tags such as `baseline`, `production`, `ablation`, `retry`, and `fallback`.
- Support filtering and organizing runs by tags.
- Display tags in execution and trace representations.
- Make tags available to the local dashboard.

**Design principles:**

- Tags belong to individual executions.
- Tags are supplied explicitly by developers.
- Tags are separate from structural execution relationships such as `parent_run_id`.
- maarg must not attempt to automatically infer retries, fallbacks, or other execution semantics.
- Existing tracking calls should continue working without requiring tags.

Structured relationships such as `retry_of` or `fallback_of` are deferred until practical use cases demonstrate that tags alone are insufficient.

### B. Optional Local UI

Introduce maarg's first local dashboard for inspecting recorded executions.

The dashboard should reuse the existing tracking and storage foundations rather than introduce a separate tracking mechanism.

**Initial objectives:**

- Browse recorded runs and experiments.
- Inspect individual run details.
- View inputs, outputs, metrics, artifacts, and capture diagnostics.
- Inspect parent-child execution hierarchies.
- View execution tags.
- Compare selected runs.

**Architectural requirements:**

- The dashboard must remain optional.
- The core package must not depend on UI libraries.
- Existing Python APIs must remain usable independently of the dashboard.
- SQLite remains the default local storage backend.
- The dashboard should operate locally without requiring hosted infrastructure.
- Existing work on `feature/ui-foundation` should be evaluated and reused where appropriate.

The initial UI should prioritize useful inspection workflows over advanced analytics, charts, and unnecessary interface complexity.

### C. Public Custom Serializer API

Evaluate exposing the existing internal serializer registration infrastructure through a public API.

**Potential objectives:**

- Introduce a public `register_serializer()` function.
- Export it through the package's public interface.
- Allow developers to register serializers for custom Python objects.
- Support artifacts that cannot be adequately represented by default serialization.

The implementation must preserve optional usage and avoid automatically serializing large or complex objects.

This capability remains a candidate until its API and practical requirements are established.

### D. Step-Wise and Imperative Logging

Explore a dedicated API for recording values during a function's execution.

**Potential use cases:**

- Logging metrics across training epochs.
- Recording intermediate experiment results.
- Capturing values generated during long-running operations.
- Supporting workflows that do not fit naturally into function-level capture.

The API, storage implications, and interaction with existing tracking behaviour require further design.

This capability remains a candidate for v0.6.0.

### E. Capture Hooks and Callbacks

Evaluate optional hooks and callbacks for developers who need greater control over tracking behaviour.

Potential objectives:

- Provide extension points around capture operations.
- Allow custom behaviour at appropriate tracking stages.
- Preserve the simplicity of the default tracking experience.
- Avoid requiring callback configuration from ordinary users.

This capability remains a candidate pending a clear use case and API design.

### F. Storage Backend Improvements

Evaluate whether additional storage backend options are justified.

Potential objectives:

- Review the current storage abstraction.
- Identify practical use cases for alternative backends.
- Improve extensibility without introducing unnecessary complexity.
- Preserve SQLite as the straightforward local default unless there is a clear reason to change it.

### Deferred Work

- **XML Export**

XML export remains a possible future enhancement but is not a priority for v0.6.0.

### Ongoing Responsibilities

The following are continuous quality responsibilities rather than standalone release features:

- Serialization reliability.
- Test coverage and test quality.
- Documentation maintenance.
- Backward compatibility.
- Performance and reliability improvements.
- Supported Python version compatibility.

### v0.6.0 Release Scope

The primary objectives are:

1. First-class execution tags, including storage, filtering, and inspection.
2. Introduction of maarg's first optional local UI.
3. A useful initial dashboard workflow for browsing, inspecting, and comparing runs.

Public custom serializers, step-wise logging, capture hooks, and additional storage capabilities will be evaluated as development progresses. They are not guaranteed release requirements.

The implementation order and final release scope will be determined by practical requirements, architectural findings, testing, and user feedback.

v0.6.0 is a planned milestone, not a commitment to release every feature listed in this roadmap.

## 9. Dashboard Architecture & UI Design

![Status: Planned](https://img.shields.io/badge/status-planned-blue)

The v0.6.0 release introduces a custom local web dashboard to provide visibility into tracked experiments, execution traces, and run comparisons.

The dashboard replaces the initial Gradio implementation with a more customizable and maintainable frontend while preserving maarg's lightweight, local-first philosophy.

### 9.1 Purpose & Design Goals

The dashboard aims to make experiment tracking data easier to explore, understand, and compare.

Design goals:

- Provide an intuitive interface for exploring tracked experiments and runs.
- Separate AI/RAG and traditional ML experiments into dedicated workspaces.
- Make nested execution traces easy to navigate and inspect.
- Support meaningful comparisons between experiment runs.
- Maintain a clean, professional, developer-focused visual design.
- Preserve local-first operation without requiring external services or accounts.
- Keep the dashboard optional and independent of the core tracking functionality.

### 9.2 Technology Stack

| Layer | Technology | Rationale |
| --- | --- | --- |
| Backend | Python | Reuse maarg's existing Python functionality and ecosystem. |
| API / Local Server | FastAPI | Provide a lightweight API layer and local web server that integrates with maarg's tracking, query, trace, and SQLite functionality. |
| Frontend Framework | React | Build reusable, interactive components for experiment navigation, run tables, trace inspection, and comparisons. |
| Frontend Language | TypeScript | Improve type safety and maintainability as the frontend grows. |
| CSS Framework | Bootstrap 5 | Accelerate responsive layout development and provide consistent foundational styling. |
| Custom Styling | CSS | Preserve control over maarg's visual identity and specialized UI components. |

Technology decisions:

- Replace Gradio because its design and implementation limitations restrict the level of customization and interactivity planned for the dashboard.
- Package compiled frontend assets with the Python distribution so users do not need Node.js installed to run the dashboard.
- Keep dashboard dependencies optional. The core maarg installation must remain lightweight and usable without the dashboard.
- Reuse existing maarg APIs and storage functionality rather than duplicating tracking or query logic in the dashboard.

### 9.3 Information Architecture

The dashboard will organize experiments into dedicated workspaces:

**Workspace Classification**:

Each experiment will have an explicit workspace category:

- `ai_rag` — AI applications, LLM workflows, RAG pipelines, and related evaluations.
- `ml` — Traditional machine learning experiments, model training, and evaluation.

Classification rules:

- Workspace membership is determined at the experiment level, not by run tags.
- All runs belonging to an experiment inherit its workspace classification.
- Tags remain independent, free-form metadata used for filtering and searching within workspaces.
- Experiments without a category appear as Uncategorized in the All Experiments view.
- Tags must never automatically determine or change workspace membership.

This separation keeps workspace filtering predictable. For example, an ML experiment may use an LLM, and a RAG pipeline may contain traditional ML components. Their workspace should still reflect the experiment's primary purpose.

The implementation must first examine maarg's existing experiment representation and storage model before introducing any new experiment-level metadata.

- **AI / RAG Experiments:** Explore runs associated with AI applications, RAG pipelines, evaluations, and related workflows.
- **ML Experiments:** Explore runs associated with traditional machine learning experiments, model training, evaluation, and related workflows.
- **All Experiments:** Provide a unified view across experiment categories.

Each workspace will provide its own run summaries, filters, and runs table.

Synchronous and asynchronous executions will appear together. Execution type will be treated as a run characteristic rather than a separate experiment category.

### 9.4 Home Page — Runs & Experiments

The home page will serve as the primary entry point for exploring experiment history.

Planned elements:

- Experiment workspace navigation.
- Database connection and status indicator.
- Summary cards for total, successful, and failed runs.
- Searchable and filterable runs table.
- Filtering by experiment, function, status, and tags.
- Execution type indicators for synchronous and asynchronous runs.
- Parent-child execution relationship indicators.
- Pagination and sorting.

The runs table should be the primary focus of the page rather than decorative dashboard charts.

### 9.5 Trace & Run Inspector

Selecting a run will open a detailed inspection view.

**Execution Trace**:

- Expandable nested execution tree.
- Parent-child relationships.
- Per-execution status and duration.
- Execution tags displayed as compact badges.
- Clear visual distinction between successful and failed executions.

**Run Details**:

Organize captured information into logical sections:

- Inputs
- Metrics
- Artifacts
- Other Outputs
- Capture Information

Sections should only appear when relevant information is available.

Artifact rendering should support appropriate visual representations while retaining a safe fallback for unsupported artifact types.

### 9.6 Experiment Comparison

Allow users to select two or more runs for side-by-side comparison.

The comparison view should support:

- Input differences.
- Metric comparisons.
- Execution status.
- Tags.
- Relevant execution metadata.

Differences should be presented in a structured and readable format rather than simply displaying raw serialized data.

### 9.7 Visual Design System

The dashboard should follow a clean, minimal, high-contrast developer-focused aesthetic.

Design considerations:

- Consistent use of maarg branding and logo colors.
- Clear typography and visual hierarchy.
- Compact, readable tables.
- Consistent spacing and component styling.
- Distinct status indicators and tag badges.
- Responsive layouts.
- Light and dark themes.

Bootstrap 5 will provide the foundational styling, while custom CSS will define the dashboard's visual identity and specialized components.

### 9.8 Packaging & Launch

- Provide the dashboard through an optional installation extra: `pip install "maarg[ui]"`.
- Launch the dashboard using `maarg ui`.
- Serve the interface locally by default.
- Bind to `127.0.0.1` by default.
- Use the configured local SQLite database.
- Avoid mandatory external services, cloud accounts, or telemetry.
- Ensure users without dashboard dependencies can continue using maarg's core functionality normally.

### 9.9 Implementation Phases

The dashboard will be developed incrementally:

1. **Foundation:** Establish the FastAPI backend, frontend project structure, optional dependencies, packaging, and local launch command.
2. **Runs & Experiments:** Implement workspace navigation, summary cards, searchable runs tables, and filtering.
3. **Trace & Run Inspector:** Implement nested trace visualization and detailed run inspection.
4. **Experiment Comparison:** Implement selection and side-by-side comparison of multiple runs.
5. **Artifacts & Polish:** Improve artifact rendering, themes, responsive behavior, and overall user experience.

Implementation should prioritize correctness, maintainability, and reuse of existing maarg functionality over introducing unnecessary complexity.

## 10. Non-goals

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

## 11. Project Decisions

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
| Keep step-wise logging as a v0.6.0 candidate | Evaluate its use cases, API design, and storage implications before deciding whether it belongs in the release. |
| Keep the public custom serializer API as a v0.6.0 candidate | Retain the existing internal infrastructure while evaluating the public API's design and practical requirements. |
| Keep the dashboard optional | Preserve independence between the core package and UI functionality. |
| Introduce the first optional local UI in v0.6.0 | Build on the existing `feature/ui-foundation` work, reusing maarg's tracking and storage foundations while keeping the UI optional. |
| Defer XML export | Keep development focused on capabilities with clearer immediate value. |
| Proceed with v0.6.0 as the next planned release | Deliver first-class execution tags and introduce the optional local UI, while allowing candidate features and final scope to be refined during development. |
| Evaluate future features incrementally | Let implementation experience and user needs determine priorities and release scope. |

These decisions may be refined as implementation reveals practical requirements. Changes should be recorded here rather than treating early assumptions as permanent technical constraints.

### v0.6.0 Design Decisions

1. **Zero Boilerplate:** Zero boilerplate remains a non-negotiable principle. New capabilities must not introduce additional setup or instrumentation requirements for basic tracking workflows.

2. **Execution Tags:** Tags are optional, user-defined metadata attached to individual executions. They are distinct from structural parent-child relationships. maarg will not automatically infer retries, fallbacks, or other execution semantics.

3. **Optional Local UI:** The local UI will be an optional interface built on existing tracking, storage, querying, and trace-reconstruction foundations. It must not introduce a separate tracking mechanism or make UI dependencies mandatory for core functionality.

4. **Backward Compatibility:** Existing tracking workflows and public APIs should continue working wherever practical. New capabilities should extend existing functionality rather than unnecessarily replace it.

## 12. Release Checklist

### Pre-release

- Confirm release scope.
- Update version number.
- Update changelog.
- Update documentation.
- Review public API changes.
- Check backward compatibility.
- Review dependencies.

### Quality checks

- Run the complete test suite.
- Review test coverage.
- Run Ruff checks.
- Run Mypy checks.
- Verify supported Python versions.
- Check for unintended regressions.

### Build validation

- Remove existing `build/` and `dist/` directories.
- Build the package using `python -m build`.
- Validate distributions using `twine check dist/*`.
- Verify the generated wheel and source distribution.

### GitHub release

- Merge the release changes.
- Create the version tag.
- Publish the GitHub release.
- Verify release assets and notes.
- Verify release automation.

### PyPI publication

- Verify the publishing workflow.
- Publish through the configured trusted publishing workflow.
- Verify the package version on PyPI.
- Check publication provenance and attestations where available.
- Test installation from PyPI in a clean environment.

### Post-release

- Verify the installed package.
- Review GitHub Actions results.
- Review PyPI release information.
- Perform a post-release health check.
- Record any issues for the next development cycle.

### v0.6.0 Release Considerations

- [ ] Verify that basic `@track` usage remains zero-boilerplate.
- [ ] Verify backward compatibility with existing tracking workflows.
- [ ] Test execution tags across in-memory and persistent storage.
- [ ] Verify that the local UI is optional and does not add mandatory core dependencies.
- [ ] Verify that the UI uses existing maarg tracking and storage foundations.
- [ ] Document new APIs and optional features.
- [ ] Run the full test suite and quality checks.
- [ ] Build and validate the distribution package.
- [ ] Finalize the release scope and assign a release date.

## 13. Project Identity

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
- **Next planned Release:** 0.6.0
