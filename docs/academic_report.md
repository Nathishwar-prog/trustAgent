# Academic project report

## Abstract

TrustDS AI implements an explainable, self-healing analytical workflow using executable statistical contracts and versioned evidence. SCAR localizes contract failures to analytical artifacts, conservatively follows downstream dependencies and regenerates affected outputs before revalidating claims. A local Python application integrates statistical analysis, supervised learning, sampled SHAP explanations, API/UI access and a synthetic fault benchmark. Results are restricted to executed experiments; broader novelty and real-world reliability remain open questions.

## Introduction and problem statement

Agentic data science combines planning with tools, but a successful execution can still produce an incorrect calculation or stale report. A faulty revenue transformation may contaminate its visualization while leaving a customer count unchanged. Full restart is safe only if the original defect is actually repaired, and may waste unaffected work. TrustDS makes correctness conditions and dependencies explicit.

## Existing and proposed systems

Orchestration frameworks manage execution and checkpoints; data validation libraries establish schema properties; attribution tools explain model predictions. The proposed system integrates these components with domain-specific contract checks, an immutable artifact registry and a selective recovery scheduler. The repository survey is in `literature_survey.md`; no published system is represented by an unverified performance number.

## Requirements and modules

Python 3.12, local disk and a modern browser support the tested deployment. Modules cover planning, ingestion, profiling, statistics, supervised learning, visualization, model explanation, independent verification, recovery and reporting. The backend stores persistent status while the UI polls local jobs. The implementation prioritizes a bounded offline demonstration over unrestricted model autonomy.

## Mathematical formulation

For G=(V,E), contracts C(v), and failed artifact set F, define A=F∪descendants(F). Recompute A in topological order, or all V under unknown dependency scope. An output is publishable only when every mandatory applicable contract passes and every evidence reference points to a current valid version. The desired tradeoff is analytical correctness with reduced recomputation cost, not unproved global optimality.

## Experimental design

The catalog has 20 faults and 10 controls across recorded synthetic seeds. Five controller/recovery policies and four component ablations execute the same tools. Ground truth is isolated in the evaluator. Raw outputs and descriptive latency intervals are exported. See `evaluation_methodology.md` and the actual `experiments/faultbench` results.

## Use cases and data flow

```mermaid
flowchart LR
 User((Analyst)) --> Upload[Upload dataset]
 User --> Configure[Configure analysis]
 User --> Inspect[Inspect evidence]
 User --> Demo[Inject controlled fault]
 User --> Export[Export verified report]
 Evaluator((Research evaluator)) --> Bench[Run reproducible comparisons]
```

```mermaid
flowchart LR
 File[CSV or XLSX] --> Ingest[Validate and preserve original]
 Ingest --> Store[(Dataset files and SQLite)]
 Store --> Tools[Approved analytical computations]
 Tools --> Evidence[(Versioned artifacts and lineage)]
 Evidence --> Checks[Independent checks]
 Checks --> Recovery[Selective recovery]
 Recovery --> Evidence
 Checks --> Report[Current verified claims]
 Report --> Download[Markdown HTML JSON CSV]
```

## Limitations, future work and conclusion

The prototype demonstrates executable artifact-level recovery and auditable preservation on controlled faults. Publication-quality conclusions require larger independent fault families, real datasets, multiple live providers, repeated experimental conditions and stronger resource isolation. The complete implementation limitations are maintained in `limitations.md`. The contribution is a reproducible experimental system; experimental conclusions must be drawn from the exported measurements, not the project title.
