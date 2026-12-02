# Contributing

Use Python 3.12 and the locked environment. Read AGENTS.md. Keep analytical producers separate from their validators. New operations must declare actual consumed artifacts and include a contract plus a corruption test. Never consult benchmark truth from the recovery engine. Never introduce generated-code execution or commit private datasets.

Run `python -m pytest`, `python -m scripts.demo`, and `python -m pip check`. Include measured results and update PROJECT_STATUS.md. Add a regression test for each correctness defect. Runtime state belongs in ignored `runtime/` and development scratch in `work/`.
