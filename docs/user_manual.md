# User manual

Start the backend and Streamlit commands in README. Keep both running in separate terminals.

**Datasets:** upload CSV or XLSX under the configured size limit. Preview rows and column missingness. Original version 1 remains immutable; run artifacts track transformations. Use the download control to export the stored dataset.

**Analysis workspace:** enter the objective and select descriptive, statistical, classification or regression. Offline mode follows these selections. A supervised task requires a target. Choose only legitimate predictors; list post-outcome features as forbidden. Group/time splits require their corresponding column. Statistical tasks require an explicit method and columns. Start returns a run ID. Refresh to see the current status. Cancellation takes effect at the next operation boundary.

**Explore data:** inspect raw distributions, correlations, counts and missingness. These exploratory views are clearly separate from verified report artifacts.

**Machine learning:** inspect training CV model comparisons, split rows, pipeline provenance and held-out metrics. The best CV score selects the model before final test evaluation. Download metrics as JSON.

**Verification:** review historical contracts, artifact IDs, expected/observed values and statuses. A historical FAIL remains visible even after repair succeeds.

**Recovery:** choose a controlled fault appropriate to the run. Revenue/chart/claim examples require the retail column names; model faults require a supervised run. The system creates a new faulty artifact version and repairs it. Inspect affected and preserved names, version replacements and measured latency.

**Dependency graph:** view all historical versions and select current artifacts for payload/provenance details. Green nodes have valid state; other states retain their labels in hover text.

**Explainability:** inspect sampled global/local SHAP and execution/recovery audit evidence. Feature contributions describe a model, not causes.

**Verified report:** exports are enabled only after complete current evidence passes. Markdown, HTML, JSON and CSV include current claim references. Review annotations do not override failed contracts.

**Research:** run the benchmark command to populate actual results. Download experiment JSON and inspect raw CSV files in `experiments/faultbench`.

If a run requests human review, check its error and failed contracts. Correct the configuration or source data for ambiguity; use resume after transient interruption. The application will not guess a missing target or publish incomplete evidence.
