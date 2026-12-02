# Acceptance traceability

The numbered rows map the specification's 28 end-to-end acceptance criteria to the delivered prototype. Broader feature limits remain in `limitations.md`.

| # | Demonstration | Implementation / verification |
| --- | --- | --- |
| 1 | CSV/XLSX upload | ingestion, upload API; malformed/format/size/path tests |
| 2 | Dataset profiling | ingestion.profile; missing and row-count tests |
| 3 | Supported analytical tasks | Task schema; descriptive/statistical/classification/regression selections |
| 4 | Validated plan | Pydantic Plan/Step; offline and compatible providers |
| 5 | Specialized roles | trusted producers and LangGraph workflow; execution audit |
| 6 | Statistical results | numerical routines and independent mean/total/revenue checks; hypothesis tests |
| 7 | Classification/regression | scikit-learn pipelines; both supervised integration tests |
| 8 | Valid splitting | random/group/time manifests and train-only CV; split tests |
| 9 | Versioned outputs | Registry transactional registration and preserved payload history |
| 10 | Actual dependencies | producer inputs, version IDs and NetworkX DAG; cycle test |
| 11 | Independent checks | contracts engine; corruption tests for registered validator families |
| 12 | Controlled errors | immutable fault injection; raw-file preservation tests |
| 13 | Error detection | fault tests and executed FaultBench matrix |
| 14 | Affected outputs | trusted DAG traversal with conservative unknown scopes |
| 15 | Repair operations | SCAR topological approved producer execution |
| 16 | Preserve valid work | exact artifact-ID preservation assertions |
| 17 | Revalidate repair | final independent pass plus completeness requirement |
| 18 | Stale claims | current evidence/version checks and report gate |
| 19 | Model explanations | sampled SHAP permutation and additive reconstruction test |
| 20 | Evidence explanations | actual checks, affected/preserved sets and before/after IDs |
| 21 | Frontend execution/recovery | eleven Streamlit workspaces; AppTest smoke run |
| 22 | Verified report | four export formats; HTML escaping and stale-report tests |
| 23 | Baseline execution | offline single-role/conventional/full/task/SCAR controllers |
| 24 | Benchmark export | raw and summary JSON/CSV plus Research dashboard |
| 25 | No paid-key tests | deterministic providers and HTTP mocks |
| 26 | Offline demo | retail regression, SHAP, revenue fault, preservation assertions, full-restart comparison |
| 27 | Reproducible setup | pinned dependency snapshot, Python 3.12, Linux installation verified |
| 28 | Known limits | documented scope, platform and research caveats |

Baseline row 23 describes deterministic offline controller comparisons, not executed live LLM experiments. Row 27 does not claim Windows or Docker verification. Row 11 does not imply that all conceivable statistical validity conditions or every aspirational contract in the original brief have been implemented.
