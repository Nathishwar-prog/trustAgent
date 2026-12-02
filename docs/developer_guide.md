# Developer guide

Use the locked Python 3.12 environment. `Application` is the integration boundary for datasets, runs, recovery and reports. `Registry` owns transactional writes. Producers are defined in `build_operations`; their input references become immutable evidence edges. Numerical algorithms live in `data_science`; validation logic lives in `contracts`.

To add a tool: implement a deterministic function, validate its parameters with Pydantic, declare a producer with actual dependencies, add mandatory independent contracts, add clean/mutation tests and extend the benchmark evaluator without exposing truth to SCAR. No generated Python or shell is accepted.

To add a provider: return a validated `Plan` and retain the exact approved operation sequence. Respect request budget, timeout, rate-limit/retry behavior, metadata minimization and sanitized errors. Mock external responses in tests.

Artifact names identify logical outputs within a run. Each `register` inserts a new UUID/version and supersedes the previous version in one transaction. Old payloads remain unchanged. A separate validation state can change. Every consumer stores exact parent IDs and versions. Never edit dependency rows to retrofit provenance.

Structured audit records include timestamps, run IDs (database foreign key), artifact/operation/agent fields as relevant, expected/observed evidence and recovery status. User-facing errors avoid tracebacks and provider credentials. Uploaded data itself may be sensitive; protect the runtime directory and do not commit it.

The backend is intentionally a single-process, single-worker local service. Do not start multiple Uvicorn workers against the same runtime without adding cross-process job locking. Task cancellation is cooperative. There is no arbitrary-code sandbox.

Testing: `python -m pytest`; demo: `python -m scripts.demo`; benchmarks: `python -m benchmarks.experiment_runner --ablations`. CI repeats installation, tests and demo on Python 3.12. Frozen versions are resolved from the tested environment; update them deliberately and rerun checks.
