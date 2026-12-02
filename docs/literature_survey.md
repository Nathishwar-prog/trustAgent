# Reference survey and provenance

Repository metadata, README excerpts and license endpoints were checked on 2026-12-02. Machine-readable results are in `reference-verification.json`. No research system's implementation code was copied into TrustDS.

| Verified reference | Observed scope | License checked | Relevance |
| --- | --- | --- | --- |
| [LangGraph](https://github.com/langchain-ai/langgraph) | Stateful orchestration and durable execution | MIT | Installed orchestration dependency; recovery policy remains custom |
| [Microsoft AgentRx](https://github.com/microsoft/AgentRx) | Execution trajectory constraints, failure localization and evidence logs | MIT | Diagnostic reference; not used as a measured baseline |
| [InfiAgent](https://github.com/InfiAgent/InfiAgent) | Agent framework and data analysis benchmark | Apache-2.0 code; README separately identifies CC BY-NC 4.0 data | Benchmark design reference; no data copied |
| [Microsoft RD-Agent](https://github.com/microsoft/RD-Agent) | Automated data/model research and development | MIT | Workflow reference; no performance comparison claimed |
| [SHAP](https://github.com/shap/shap) | Local model attribution | MIT | Installed sampled explainability |
| [NetworkX](https://github.com/networkx/networkx) | Graph analysis | BSD-3-Clause in LICENSE.txt (API classifier returned NOASSERTION) | Installed DAG implementation |
| [Pandera](https://github.com/unionai-oss/pandera) | Dataset validation | MIT | Installed ingestion schema checks |
| [Scikit-learn](https://github.com/scikit-learn/scikit-learn) | ML pipelines, splitting and evaluation | BSD-3-Clause | Installed supervised engine |

The AgentRx README links `https://arxiv.org/abs/2602.02475`; InfiAgent links `https://arxiv.org/abs/2401.05507`. These links were observed in repository documentation, but full paper contents and claims were not independently assessed here. No additional bibliographic details are invented.

## Additional primary-source references

Primary pages were reviewed on 2026-12-02:

- [VeriGraph: Towards Verifiable Data-Analytic Agents](https://arxiv.org/abs/2606.16603) describes an evidence DAG connecting computations and natural-language claims. Its traceability and grounding focus is closely relevant; TrustDS must not claim evidence graphs themselves as novel.
- [GRACE-DS](https://aclanthology.org/2026.emnlp-industry.244/) describes guarded tabular-agent evaluation with hidden executable validators and isolated evaluator labels. This supports keeping benchmark truth separate from the recovery system. Its published experiments are not reproduced here.
- [Sherlock](https://www.microsoft.com/en-us/research/publication/sherlock-reliable-and-efficient-workflow-execution/) studies selective verifier placement, speculative downstream execution and rollback after verification failure. TrustDS uses deterministic statistical contracts and conservative recomputation; it does not implement Sherlock's learned verifier-placement strategy.
- [AgentGit](https://xiaoweiz.github.io/publication/agentgit/) describes commit/revert/branch mechanisms on LangGraph workflows. TrustDS versions analytical artifacts and evidence; it does not reproduce AgentGit's trajectory exploration experiments.
- [MAST](https://multi-agent-systems-failure-taxonomy.github.io/MAST/) provides a failure taxonomy and annotated multi-agent traces. FaultBench's small analytical fault families are not a replacement for that taxonomy or dataset.

Code licenses for these additional systems have not all been checked; none of their implementation code or data is reused. Their primary descriptions are verified references, while performance reproducibility and comparative effectiveness remain unverified.

This is a bounded architecture/reference survey, not an exhaustive related-work review or novelty proof.
