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

Remaining scope includes live-provider experiments, broader configurable contracts, full independent validation of secondary metrics and all hypothesis calculations, hard process-level execution deadlines, authenticated public deployment, larger held-out fault families, database migrations, and Windows validation. Docker is intentionally not presented as working because no container validation was performed.

See `docs/engineering_report.md` for final command results and `docs/limitations.md` for precise constraints. No paid API calls or public application deployment were performed. GitHub source publication was explicitly requested by the user.
