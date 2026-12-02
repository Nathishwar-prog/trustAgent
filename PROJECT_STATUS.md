# Project status

The core local research workflow is implemented. The original specification is preserved in `docs/PROJECT_SPECIFICATION.md`; acceptance traceability is in `docs/requirements_traceability.md`. The complete aspirational specification is **not** represented as production-complete.

| Area | Delivered status |
| --- | --- |
| Foundation | Configured Python 3.12, pinned dependencies, safe uploads, SQLite and immutable originals |
| Data science | Profiling, explicit hypothesis tests, exploratory charts, classification/regression with training-only selection |
| Agentic execution | Nine logical roles, validated offline plans, optional compatible provider, LangGraph and explicit resume |
| Trust | Versioned artifacts, DAG, current-version evidence checks and registered deterministic contracts |
| SCAR | Bounded selective repairs, conservative invalidation, provenance regeneration, preservation assertions |
| Explainability | Sampled SHAP and recorded execution/recovery evidence |
| Application | Background API jobs, eleven Streamlit workspaces, gated exports |
| Evaluation | 20 fault cases + 10 controls, five policies and four ablations; actual exports retained |
| QA | Executed tests, end-to-end demo, API and Streamlit smoke checks; see engineering report |
| Documentation | Setup, API, user/developer guides, academic report, diagrams and primary-source reference survey |

## Completion update — 2026-12-02

Implemented since the initial prototype:
- Independent descriptive, classification/regression metric and supported hypothesis-test calculations.
- Configurable dataset contracts for types, bounds, categories, nullability and uniqueness.
- Schema-grounded natural-language task proposals and constrained provider plan ordering.
- Explicit filtering/numeric conversion, grouped aggregation and versioned processed dataset exports.
- Real fitted-pipeline leakage evidence and faults that actually refit a model on held-out rows.
- Spawned workers with hard deadlines/cancellation, Linux resource limits, persistent leases and bounded orphan recovery.
- Versioned database migrations and backup command.
- Optional bearer authentication, production configuration checks, Docker/Compose packaging and Linux/Windows CI.

Verification: the expanded full suite passed **139 tests** and the isolated-worker end-to-end demo passed before the final grouped-planning addition. The final full rerun, refreshed benchmark and revised container build are running at publication time; their results are not claimed here. Earlier container builds succeeded, but container execution ran out of workspace disk. Only this task's images/build caches were removed; the build layout was simplified before retrying.

Remaining verification/scope: live-provider experiments need credentials and an explicit request budget; Windows and final container execution require successful CI/checks; shared-token authentication is not multi-user authorization. Synthetic FaultBench results do not establish universal performance or research novelty. The original engineering report and benchmark results describe the initial version, not the new implementation.

No paid API calls or public application deployment were performed. See `docs/limitations.md` for remaining limits.
