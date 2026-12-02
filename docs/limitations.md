# Known limits and remaining scope

This delivery implements the core end-to-end research prototype. It does not fulfill every production or broad research aspiration in the original specification.

- Offline planning is deterministic and uses explicit task/target settings. Optional compatible providers validate an approved plan; unrestricted natural-language tool planning and live LLM baseline experiments remain unverified.
- The contract catalog covers the built-in operations, not every listed statistical/data-quality rule. User-defined category/range contracts, arbitrary filtering/joins, complete independent derivations of every hypothesis test and semantic causal-claim understanding remain future work.
- Controlled leakage injections alter recorded fit/feature provenance. They do not establish detection of hidden leakage inside an arbitrary external estimator.
- Leakage detection covers recorded train/test rows, group/time separation, training fit/selection scope, direct target inclusion and user-configured forbidden features. It cannot discover every semantic post-outcome proxy or prove study-design assumptions.
- Descriptive imputation fills numeric missing values using the whole descriptive dataset. Supervised preprocessing is separate and fitted only on training folds/rows. Neither duplicates nor outliers are deleted automatically.
- Confidence bounds and test assumptions are disclosed, not established by an LLM. ANOVA and paired tests require appropriate study design from the user.
- Recovery conservatively regenerates all descendants. Unknown scopes trigger full recovery. It does not optimize arbitrary alternative repair plans, invent type reparsing rules or automatically change the user objective.
- The first FaultBench has 20 faults and 10 controls, two fault seeds and shared fault families. It is a small synthetic benchmark, not evidence of universal novelty, global optimality or superiority to published systems.
- Cancellation and execution budgets are checked at operation boundaries. A currently running sklearn/native numerical operation is not forcibly interrupted. Upload/row/column, encoded-feature and ML-row caps bound common workloads, but there is no OS-level CPU/memory isolation.
- Local single-user service only; no authentication, authorization, encryption-at-rest or multi-tenant isolation. Start on loopback. Do not deploy publicly without a security layer. The database and model directory must remain trusted.
- Model files use joblib only for application-generated hash-checked artifacts. There is no model import endpoint. A file hash is integrity protection, not a signature against an attacker who controls both DB and storage.
- SQLite stores analytical payloads as JSON; original datasets and fitted models are files. This is suitable for bounded demonstration data, not large-scale analytics. Database migration tooling is not yet provided.
- Resume is explicit reconstruction from validated artifacts plus revalidation; automatic crash-exact continuation is not guaranteed.
- SHAP explanations use at most 20 training background rows and 5 test samples and at most 200 encoded features. Their global summary is a small-sample view, not causal attribution.
- Windows commands are documented but not executed here. Docker is omitted because no container validation was performed. Python 3.12/Linux is the verified runtime. Live external providers were tested with mocks, not real credentials.

Next priorities are independently implemented secondary-metric and hypothesis-test validators, richer dataset contracts, process-isolated hard deadlines, true held-out fault families and repeated live-provider evaluation, then authenticated deployment and migration tooling.
