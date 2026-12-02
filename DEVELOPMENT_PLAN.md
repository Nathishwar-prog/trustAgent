# Development plan
1. Foundation: typed configuration, SQLite records, safe CSV/XLSX ingestion. Acceptance: invalid uploads rejected; dataset survives restart.
2. Analytics: profiling, statistical tests, Plotly charts, leakage-aware supervised pipelines. Acceptance: independent numerical tests, classification/regression smoke tests.
3. Agents: offline/provider structured plans, allowlisted tools, LangGraph state and checkpoints. Acceptance: runnable offline workflow.
4. Evidence: immutable artifact versions, DAG, deterministic contracts. Acceptance: cycle rejection, failed checks cannot publish.
5. SCAR: diagnose, invalidate descendants, bounded topological repairs, claims revalidation. Acceptance: fault repair preserves independent branches and history.
6. Explainability: sampled SHAP and evidence reports. Acceptance: model-bound explanations, current claim citations.
7. Application: asynchronous FastAPI jobs, Streamlit workspaces and exports. Acceptance: upload-to-report integration and UI smoke tests.
8. Evaluation: fault cases, controls, five execution policies and ablations. Acceptance: measured exports with separate ground truth.
9. QA: security, recovery and regression tests; demo and experiment execution.
10. Delivery: engineering/academic docs, reproducible dependency lock, CI, commit and authorized GitHub push.

## Completion pass

1. Extend independently recomputed contracts to every reported ML metric, descriptive statistic and supported hypothesis test; add configurable dataset domain contracts.
2. Add schema-grounded natural-language task resolution with explicit clarification and provider-backed structured intent; retain an allowlisted execution graph.
3. Isolate API execution in supervised child processes with hard wall-clock termination, cancellation and Linux resource caps; durable job leases and safe startup resume.
4. Add transactional schema migrations and immutable operation completion checkpoints.
5. Inject genuine all-row preprocessing/model fitting for leakage demonstrations; support reproducible provider-configurable baseline experiments without making unauthorized paid calls.
6. Provide and verify Docker packaging and Linux/Windows CI where runners are available; document actual platform outcomes.
7. Expand tests, rerun demo/benchmarks, update scope documentation, and push verified changes to the authorized repository.
