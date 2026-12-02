# Known limits and remaining verification

The expanded implementation remains a bounded research application. See PROJECT_STATUS.md for the latest verification state; the original engineering report records the initial prototype.

- Natural-language planning is schema-grounded and restricted to approved typed tools. Ambiguous tasks need clarification. Live external-provider experiments have not been performed; mocked provider tests do not establish live quality.
- Independent checks cover built-in statistics and metrics. They cannot infer random sampling, causal validity, appropriate study design, semantic target proxies, or hidden behavior in arbitrary external models.
- Dataset rules, numeric conversions, filters and grouped aggregation are supported. Arbitrary joins and unrestricted generated code are not supported.
- Actual fitted preprocessing is checked against training rows. This is evidence for supported pipelines, not a general proof against all leakage.
- Recovery conservatively regenerates descendants and falls back on unknown dependency scopes. It does not prove globally optimal repair selection.
- Workers enforce wallclock deadlines/cancellation. CPU/address-space limits are Linux-specific; native Windows behavior still needs CI validation. Crash recovery uses validated checkpoints and bounded restarts, not exact replay of arbitrary external side effects.
- Bearer authentication uses one shared token. Multi-user authorization, TLS termination, encryption at rest and tenant isolation require deployment work. Storage and application-generated joblib model files must remain trusted.
- SQLite/JSON payloads and bounded in-memory processing target demonstration-sized datasets. Migrations are forward-only; back up before upgrading.
- SHAP uses small background/explanation samples and is not causal attribution.
- FaultBench uses synthetic, related fault families. Earlier published results apply to the earlier implementation; refreshed results must be independently completed before being quoted.
- Docker packaging and Linux/Windows CI are provided. Current platform/container verification is recorded in PROJECT_STATUS.md; configuration alone is not proof of successful execution.
