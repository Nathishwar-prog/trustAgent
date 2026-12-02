# Statistical contract coverage

Every output checks its canonical SHA-256 payload hash and current valid dependency references. Validation results use PASS, FAIL, NOT_APPLICABLE, UNKNOWN and ERROR; the latter two never establish validity. Original uploaded files also have a stored byte hash.

| Family | Implemented checks |
| --- | --- |
| Data | Canonical raw preservation, finite/nonempty data, independent row/missing counts; safe ingestion shape/schema checks |
| Preprocessing | Independently calculated median fills, row alignment, changed-row logs |
| Statistics | Sample denominator, independent mean and total, ordered confidence bounds, revenue product, distinct customer count; hypothesis method and result bounds |
| ML | Exhaustive disjoint splits, group/time boundaries, target/forbidden feature exclusion, seed, fit and selection training scope, prediction alignment and model ID, independent primary metric |
| Visualization | Evidence ID/value/unit, chart series and label |
| Explainability | Current model ID and sampled SHAP additive reconstruction |
| Claims | Evidence value, unit, exact current version, controlled statement format, no causal flag |
| Report | Exact set of current valid claims; publication requires all planned artifacts |

Validators live separately from producers. For example revenue production uses NumPy multiplication, while validation uses Python products and `math.fsum`; primary regression metric uses explicit NumPy squared errors rather than sklearn's metric function.

Scope is intentionally explicit: hypothesis p-values are not all independently derived symbolically; confidence interval checks do not prove sampling assumptions; provenance checks do not establish that a malicious external estimator complied with recorded training rows. Only trusted built-in tools are supported. Arbitrary categorical domain/range schemas, arbitrary filters/joins and unrestricted natural-language semantic claim validation are not implemented. Tests mutate each registered output family to demonstrate detection.
