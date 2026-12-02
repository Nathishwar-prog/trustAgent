# TrustDS-FaultBench methodology

The initial catalog contains ten fault families at seeds 11 and 29 (20 fault cases), plus ten clean datasets at seeds 100–109. Families cover revenue calculation, denominator, chart values, unsupported claims, preprocessing fit scope, evaluation metrics, missing transformed values, row alignment, target inclusion and stale explanation versions. Seed 29 is held out from seed 11, but fault families are shared; this is not a truly unseen-fault evaluation.

Each execution creates a clean reference, injects an immutable faulty version, executes a policy, then evaluates against clean semantics and independent contracts. Ground-truth locations, expected affected/unaffected sets and correct payloads are retained only by the evaluator. Recovery sees current artifacts and executable contracts, never labels. Raw input files are never edited. Leakage cases deliberately corrupt recorded fit/feature provenance; they do not simulate every way a real estimator can leak information.

Five policies share datasets, seeds, tool implementations and fault mutations:

1. Single-role sequential controller, no post-injection recovery.
2. Conventional LangGraph controller, no post-injection recovery.
3. Contract detection with complete workflow restart.
4. Contract detection with affected agent tasks and their descendants regenerated.
5. SCAR with artifact-level affected descendants regenerated.

Single-role and conventional modes are offline deterministic baseline analogues. They are not measurements of a paid LLM baseline. Clean artifacts are validated to establish trustworthy fixtures for all methods. After injection the no-recovery policies expose candidate outputs to the evaluator; the actual application never publishes these as verified. This distinction is recorded in `stale_publication` and the benchmark documentation.

Ablations disable post-injection contracts, granular lineage, claim regeneration or the final independent revalidation pass. Immediate producer checks remain in the no-final-revalidation ablation; it measures only that component and must not be described as removing all validation.

Metrics: completion/correct-result rates, detection precision/recall/F1, location inclusion accuracy, recovery success, proportion of legitimately independent artifacts preserved, unnecessary recomputation fraction, stale candidate publication, current claim correctness, abstention/human intervention, measured wall-clock and recovery times, execution counts and offline token count. Task completion means all planned outputs exist; it is separate from correctness. Abstention means the policy withholds candidate publication, including unverified outputs from the no-final-revalidation ablation. Undefined precision is null, not a perfect score. Localization counts whether the true location is among detected outputs; it is not exact-root ranking accuracy.

Latency intervals use a two-sided Student t interval across heterogeneous fault runs, so they are descriptive and not proof of population performance. Ten clean controls provide only a small false-positive check. There is no real LLM token/cost experiment. Hardware load, warm-up, JSON/SQLite overhead, and small data sizes affect latency.

Run `python -m benchmarks.experiment_runner --ablations`. Inspect raw JSON/CSV before citing summary averages. Negative ablation results and unchanged effects are retained.
