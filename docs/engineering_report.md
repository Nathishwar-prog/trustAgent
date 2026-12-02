# Final engineering report

## Delivered implementation

TrustDS AI is a functional local research prototype implementing the core acceptance workflow. It includes safe tabular ingestion, profiling, explicit statistical tests, supervised model comparison, sampled SHAP, nine logical agent roles, LangGraph orchestration, persistent artifacts and evidence lineage, independent contracts, SCAR recovery, FastAPI background jobs, eleven Streamlit workspaces and gated report exports.

The complete aspirational specification is not claimed as finished. Precise remaining scope is listed in PROJECT_STATUS.md, requirements_traceability.md and limitations.md. In particular, live-provider experiments, hard process-level execution deadlines, comprehensive configurable domain contracts and authenticated public deployment remain future work.

## Important decisions

- Deterministic allowlisted tools execute analytics; optional LLMs cannot generate executable code or change the approved plan.
- The verifier is separate from producers. Failed, unknown and error mandatory checks block publication.
- Each output records immutable payload versions and actual parent IDs. Recovery conservatively rebuilds descendants and current claim provenance, even if repaired content is unchanged.
- Original files are byte-hashed. Uploaded paths never become storage paths. Trusted model files are internally generated and hash-checked; external deserialization is not exposed.
- Training-only cross-validation selects models. Final test data is reserved for evaluation. Group and time strategies preserve their split boundaries.
- Local single-worker execution keeps the prototype understandable. Budgets and cancellation are cooperative at operation boundaries; no OS-level sandbox is claimed.

## Executed verification

Verified on Linux with Python 3.12.14 and the pinned dependency snapshot.

| Command/check | Actual result |
| --- | --- |
| `python -m pip install -e .` | Dependencies installed; editable package built |
| `python -m pip install --no-deps -e .` | Final metadata rebuilt successfully |
| `python -m pip check` | No broken requirements |
| `python -m pytest` | 86 passed in 110.82 seconds at the full-suite checkpoint |
| Added hypothesis contract check | 1 passed in 3.77 seconds |
| Added completion/abstention metric regression | 1 passed in 5.67 seconds |
| Distinct implemented tests executed | 88 passing tests in total |
| Focused final API/safeguards/HTTP-limit checks | 11 passed in 12.34 seconds (included in the total above) |
| `python -m scripts.demo --root runtime/final-demo` | Passed revenue repair, current claims and independent-artifact preservation assertions |
| Streamlit AppTest against live FastAPI | All 11 workspaces rendered without application exceptions |
| Python compileall | Passed for application, backend, frontend, benchmark and scripts |
| `python -m benchmarks.experiment_runner --ablations` | 270 measured case/policy executions completed |

The tests cover uploads, parsing, statistical functions, split rules, classification/regression, registered contract corruption, versioning, multiple faults, cycle rejection, unknown scope, bounded recovery, stale claim/explanation handling, provider retries/budgets, credential-safe errors, persistence, API exports, cancellation and integrity safeguards. UI checking used Streamlit's runtime test harness, not a manual visual review in every browser/viewport. GitHub CI is supplied; this report does not assert a remote CI result before GitHub runs it.

## Demonstration measurement

The final retail regression demo trained a model and generated SHAP, then repaired a revenue fault. SCAR regenerated 4 artifacts while preserving the model and customer-count branch; full restart regenerated 36. Measured recovery times were 1.810 seconds and 4.459 seconds respectively. This is one synthetic run, not a population-level speedup claim.

## Full benchmark results

| Policy | Correct / 30 | Recovery success / 20 faults | Mean repair operations | Mean repair seconds |
| --- | ---: | ---: | ---: | ---: |
| full_restart | 30 | 20 | 31.80 | 2.978 |
| multi_agent | 10 | 0 | 0.00 | 0.000 |
| scar | 30 | 20 | 4.70 | 1.624 |
| single_agent | 10 | 0 | 0.00 | 0.000 |
| task_level | 30 | 20 | 18.40 | 2.393 |

These values come from the executed 30-case matrix for each policy. Full raw records, confidence intervals, ablations and configurations are retained under `experiments/faultbench/`. Policies share deterministic tools, seeds and injected faults. The no-recovery controllers intentionally have no post-injection repair; they are offline analogues, not live LLM baselines.

A metric audit corrected completion to mean output existence and counted withheld publication as abstention. Original raw records are preserved in `raw_pre_metric_audit.json`; corrected records are in `raw.json`. `scripts/audit_benchmark_export.py` documents the transformation. No analytical outcome, operation count or measured latency was altered. The current evaluator directly uses the corrected definitions.

Synthetic faults and two fault seeds do not establish real-world performance, formal novelty, global optimality or superiority to published research systems. Leakage examples test recorded provenance violations. The no-final-revalidation ablation retains immediate per-output checks and therefore cannot be interpreted as removing all validation.

## Installation and startup

Follow README for Python 3.12 virtual-environment creation and locked installation. Initialize with `python -m scripts.init_db`. Start the backend with `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8008` and the frontend with `python -m streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501`. Run the demo using `python -m scripts.demo`.

External dependencies are recorded in pyproject.toml and requirements.lock.txt. Default mode needs no API key. No paid API calls or public application deployment were performed. Windows instructions are provided but untested; Docker deployment is not claimed.

## Recommended next work

Expand independent numerical validation beyond primary metrics and bound checks; add richer user-specified domain contracts; introduce process-isolated hard deadlines; evaluate truly held-out faults and appropriately licensed public datasets; then add multi-user authentication and schema migrations. Live-provider comparative experiments require a configured provider and explicit cost budget.
