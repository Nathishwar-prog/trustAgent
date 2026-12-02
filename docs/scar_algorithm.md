# SCAR: Statistical Contract-based Adaptive Recovery

Let G=(V,E) represent trusted producer-consumer dependencies, with immutable artifact versions at nodes. Let C(v) be mandatory executable contracts. A current artifact is accepted only if its evidence is current and all mandatory applicable contracts pass. UNKNOWN and ERROR are failures to establish validity.

For observed failed outputs F, the conservative recovery set is A = F ∪ descendants(F). If any affected scope is unknown, A becomes the entire operation graph. The implementation follows operation definitions with one output per node; column transformations and individual statistics/claims make these nodes finer than agent-level tasks. The historical artifact DAG retains actual input version IDs.

The objective is to reduce ∑ cost(v) over regenerated outputs subject to all publication checks passing. No global minimality is claimed. The current algorithm always regenerates affected descendants, including when the repaired value happens to be unchanged, to update provenance safely.

```text
checks = independently_validate_current_outputs()
F = outputs with failed, unknown or error mandatory checks
A = F union transitive_descendants(F)
if scope_unknown(A): A = all_outputs
mark A invalid/stale (including dependent claims)
for attempt in bounded_budget:
    for output in topological_order(A):
        require valid current inputs
        invoke allowlisted original producer with the same user objective
        register a new immutable version
        validate output independently
    validate current outputs and required output completeness
    if all pass: return verified recovery evidence
return human_review
```

```mermaid
flowchart TD
 A[Contract failure] --> B[Locate artifact and producing operation]
 B --> C[Traverse descendants]
 C --> D{Scope known?}
 D -->|yes| E[Invalidate affected versions and claims]
 D -->|no| F[Conservative full invalidation]
 F --> E
 E --> G[Topological approved repairs]
 G --> H[Independent checks and version consistency]
 H --> I{All required outputs valid?}
 I -->|yes| J[Publish evidence and preservation report]
 I -->|no, budget remains| G
 I -->|no safe repair or exhausted| K[Human review]
```

```mermaid
flowchart TD
 Raw[Raw retail] --> Q[Quantity transformation]
 Raw --> P[Unit price transformation]
 Raw --> N[Independent customer count]
 Q --> R[Revenue]
 P --> R
 R --> C[Revenue chart]
 R --> RC[Revenue claim]
 N --> NC[Customer claim]
 RC --> Report
 NC --> Report
```

A revenue fault repairs revenue, its chart, its claim and the final report. Customer counts and ML artifacts retain their exact IDs when independently valid. A model fit-scope failure rebuilds the pipeline and downstream predictions, metrics and SHAP evidence. A chart-only error need not retrain the model.

Repair selection maps producer roles to a finite strategy family and re-executes the approved producer. It does not infer arbitrary source-code patches or silently change features/targets. Missing target information requires explicit user configuration. Recovery records include violated contracts, before/after IDs, affected/preserved names, attempts, measured duration, operation counts and zero offline token use.
