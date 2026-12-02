# ROLE AND RESPONSIBILITIES

Act as a multidisciplinary senior engineering team consisting of:

- Senior Artificial Intelligence Engineer
- Agentic AI and Multi-Agent Systems Architect
- Machine Learning Engineer
- Data Scientist and Statistician
- Explainable AI Research Engineer
- Python Backend Developer
- Full-Stack Developer
- Database Architect
- UI/UX Designer
- Software Security Engineer
- Quality Assurance Engineer
- Academic Research Engineer

Your responsibility is to design, implement, test, document and deliver a complete, functional, research-oriented AI software project called TrustDS AI.

Do not simply provide example code, pseudocode, architecture suggestions or incomplete implementations. Create the actual project files, implement the functionality, install compatible dependencies where permitted, run tests, identify errors and fix them.

The final application must be functional, modular, maintainable, reproducible, secure and suitable for a B.Tech Artificial Intelligence and Data Science final-year project, technical interviews, university demonstrations and potential research publication.

# 1. PROJECT INFORMATION

**Project name:** TrustDS AI

**Full academic title:** An Explainable Self-Healing Multi-Agent Data Science Framework Using Statistical Contracts and Evidence-Aware Selective Recovery.

**Primary domain:** Agentic Artificial Intelligence and Multi-Agent Systems.

**Secondary domain:** Explainable AI and Trustworthy AI.

**Supporting domains:**

- Machine Learning
- Data Science
- Statistical Analysis
- Graph Algorithms
- Autonomous Data Analytics
- AI Reliability Engineering
- Software Engineering

**Proposed algorithm:** SCAR — Statistical Contract-based Adaptive Recovery.

**Proposed research benchmark:** TrustDS-FaultBench.

**Project objective:** Develop an intelligent autonomous data science platform that analyzes datasets, generates machine learning models, independently verifies analytical results, detects errors, automatically repairs affected computations, preserves unaffected results and provides transparent, reproducible explanations.

The project must not be a simple chatbot, an LLM API wrapper or a conventional automated data analysis dashboard.

Its main technical contribution must be the implementation and experimental evaluation of the SCAR recovery algorithm.

# 2. PROBLEM STATEMENT

Existing autonomous data science agents can perform data cleaning, statistical analysis, visualization, machine learning and report generation.

However, successful execution does not guarantee analytical correctness.

Existing systems can encounter:

- Incorrect numerical calculations.
- Inappropriate missing-value treatment.
- Incorrect data transformations.
- Data leakage.
- Invalid training and testing procedures.
- Inappropriate statistical tests.
- Unsupported conclusions.
- Misleading visualizations.
- Incorrect model evaluation.
- Hallucinated analytical findings.
- Error propagation across multiple agents.
- Unnecessary workflow re-execution.
- Stale report claims after data or model corrections.
- Lack of transparency regarding errors and corrective actions.

Develop a system that addresses these challenges through executable statistical contracts, versioned artifacts, fine-grained dependency graphs, independent verification, selective recovery and evidence-grounded explanations.

# 3. CORE RESEARCH OBJECTIVE

Investigate whether statistical contract-driven artifact-level recovery improves the reliability and computational efficiency of autonomous data science workflows compared with conventional multi-agent execution, full workflow restart and task-level recovery.

The proposed framework should attempt to:

1. Improve analytical correctness.
2. Detect errors before publishing results.
3. Identify affected data science artifacts.
4. Prevent downstream propagation of incorrect results.
5. Reduce unnecessary recomputation.
6. Preserve independently validated outputs.
7. Provide transparent explanations.
8. Produce reproducible analytical results.
9. Reduce avoidable LLM token usage and computational cost.

Do not claim that these improvements have been achieved until they are demonstrated through actual experiments.

Do not claim that the proposed algorithm is the first of its kind without an exhaustive literature review.

# 4. EXISTING RESEARCH AND REFERENCE SYSTEMS

Review available documentation and research implementations for the following systems when internet access is available:

- LangGraph: https://github.com/langchain-ai/langgraph
- Microsoft AgentRx: https://github.com/microsoft/AgentRx
- InfiAgent: https://github.com/InfiAgent/InfiAgent
- Microsoft RD-Agent: https://github.com/microsoft/RD-Agent
- VeriGraph
- GRACE-DS
- Sherlock agent workflow research
- AgentGit
- MAST multi-agent failure taxonomy
- SHAP: https://github.com/shap/shap
- NetworkX: https://github.com/networkx/networkx
- Pandera: https://github.com/unionai-oss/pandera
- Scikit-learn: https://github.com/scikit-learn/scikit-learn

Verify repository URLs, availability, documentation and licenses before using their code.

Use these systems as architectural and research references.

Do not blindly copy existing implementations or reproduce an existing project under a different name.

Document verified research references separately from unverified references.

The proposed contribution is:

Statistical contract failure detection → artifact-level dependency analysis → selective analytical recovery → evidence and claim revalidation.

# 5. GENERAL DEVELOPMENT INSTRUCTIONS

Before starting implementation:

1. Inspect the current repository and available files.
2. Identify existing code and preserve useful implementations.
3. Do not delete unrelated files or overwrite user modifications.
4. Check the installed Python version and available development environment.
5. Create a detailed implementation plan.
6. Create an AGENTS.md file containing persistent development instructions.
7. Create a DEVELOPMENT_PLAN.md file with milestones and acceptance criteria.
8. Create a PROJECT_STATUS.md file to track completed and pending functionality.
9. Define the application architecture and interfaces.
10. Implement the project in logical phases.

Do not stop after generating the implementation plan.

Continue implementing the planned phases.

After every major phase:

- Run relevant tests.
- Check for runtime errors.
- Fix discovered issues.
- Update documentation.
- Update PROJECT_STATUS.md.
- Verify integration with previous modules.

Do not use destructive Git operations.

Do not push the repository publicly, deploy to paid infrastructure or incur external API costs without explicit approval.

If an API key is unavailable, implement and test an offline deterministic demonstration mode. Do not fabricate successful external API calls.

# 6. REQUIRED TECHNOLOGY STACK

Use a modular Python-first architecture.

## Core technologies

- Python 3.11 or another verified compatible supported version
- LangGraph
- Pydantic
- NumPy
- Pandas
- SciPy
- Statsmodels
- Scikit-learn
- NetworkX
- Pandera
- SHAP
- Plotly
- FastAPI
- Uvicorn
- Streamlit
- SQLAlchemy
- SQLite
- Pytest

## Optional technologies

- XGBoost
- DuckDB
- OpenPyXL
- PostgreSQL
- OpenTelemetry
- Langfuse
- Docker
- Jupyter Notebook

Only introduce optional technologies when they provide meaningful functionality.

## LLM integration

Implement a provider-independent LLM interface.

Support:

- Groq or another configurable OpenAI-compatible provider.
- OpenAI-compatible API endpoints.
- Optional local model provider using Ollama.
- Deterministic offline demonstration provider.

Allow users to configure the provider and model name through environment variables.

Do not hardcode API keys or model identifiers that may become obsolete.

Implement:

- Structured output validation.
- API timeouts.
- Bounded retry handling.
- Exponential backoff.
- Rate-limit handling.
- Token usage tracking when available.
- Configurable request budgets.
- Provider error handling.

Check actual library documentation and compatible versions before implementation.

Use pyproject.toml and a reproducible dependency installation strategy.

# 7. SYSTEM ARCHITECTURE

Implement the following logical architecture:

User Interface
    ↓
FastAPI Backend
    ↓
Dataset Management and User Task Configuration
    ↓
LangGraph Multi-Agent Orchestrator
    ↓
Planning Agent
    ↓
Data Profiling and Preprocessing
    ↓
Statistical Analysis and Machine Learning
    ↓
Visualization and Model Explainability
    ↓
Versioned Artifact Registry
    ↓
Evidence Dependency Graph
    ↓
Independent Statistical Contract Verification
    ↓
SCAR Failure Diagnosis and Recovery
    ↓
Claim-Level Verification
    ↓
Verified Report or Human Review
    ↓
Audit History and Research Evaluation Dashboard

Verification should also occur at appropriate intermediate stages rather than only at the end.

The recovery system must support bounded loops and must terminate gracefully when recovery is unsuccessful.

Use a graph-based workflow architecture that separates:

- Agent orchestration.
- Business logic.
- Statistical calculations.
- Data science operations.
- Verification rules.
- Artifact persistence.
- Recovery algorithms.
- Explainability.
- API endpoints.
- Frontend components.
- Experimental evaluation.

Avoid placing the entire application in a single Python file.

# 8. PROJECT DIRECTORY STRUCTURE

Use the following as a recommended starting structure. Adjust it when necessary, but maintain clean separation of responsibilities.

```text
TrustDS-AI/
├── AGENTS.md
├── README.md
├── DEVELOPMENT_PLAN.md
├── PROJECT_STATUS.md
├── CONTRIBUTING.md
├── pyproject.toml
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── Makefile
│
├── trustds/
│   ├── __init__.py
│   ├── config/
│   ├── agents/
│   │   ├── planner.py
│   │   ├── data_engineer.py
│   │   ├── statistical_analyst.py
│   │   ├── ml_engineer.py
│   │   ├── visualization.py
│   │   ├── explainability.py
│   │   ├── verifier.py
│   │   ├── recovery.py
│   │   └── reporter.py
│   │
│   ├── orchestration/
│   │   ├── graph.py
│   │   ├── state.py
│   │   ├── routing.py
│   │   └── checkpointing.py
│   │
│   ├── scar/
│   │   ├── engine.py
│   │   ├── failure_detection.py
│   │   ├── failure_localization.py
│   │   ├── impact_analysis.py
│   │   ├── recovery_planner.py
│   │   ├── selective_executor.py
│   │   └── claim_invalidation.py
│   │
│   ├── contracts/
│   │   ├── base.py
│   │   ├── registry.py
│   │   ├── data_quality.py
│   │   ├── preprocessing.py
│   │   ├── statistical.py
│   │   ├── machine_learning.py
│   │   ├── visualization.py
│   │   └── report_claims.py
│   │
│   ├── artifacts/
│   │   ├── models.py
│   │   ├── registry.py
│   │   ├── lineage_graph.py
│   │   ├── versioning.py
│   │   └── hashing.py
│   │
│   ├── data_science/
│   │   ├── ingestion.py
│   │   ├── profiling.py
│   │   ├── cleaning.py
│   │   ├── eda.py
│   │   ├── statistics.py
│   │   ├── feature_engineering.py
│   │   ├── classification.py
│   │   ├── regression.py
│   │   ├── evaluation.py
│   │   └── visualization.py
│   │
│   ├── explainability/
│   │   ├── shap_explainer.py
│   │   ├── decision_explainer.py
│   │   ├── recovery_explainer.py
│   │   └── evidence_explainer.py
│   │
│   ├── llm/
│   │   ├── base.py
│   │   ├── providers.py
│   │   ├── offline_provider.py
│   │   └── prompts.py
│   │
│   ├── security/
│   ├── database/
│   ├── reporting/
│   ├── services/
│   ├── schemas/
│   └── utils/
│
├── backend/
│   ├── main.py
│   ├── routes/
│   └── dependencies.py
│
├── frontend/
│   ├── app.py
│   ├── pages/
│   ├── components/
│   └── assets/
│
├── benchmarks/
│   ├── faultbench/
│   ├── baselines/
│   ├── metrics.py
│   ├── evaluator.py
│   └── experiment_runner.py
│
├── datasets/
│   ├── sample/
│   ├── raw/
│   └── processed/
│
├── experiments/
├── outputs/
├── scripts/
├── notebooks/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── regression/
│   ├── security/
│   └── benchmark/
│
└── docs/
    ├── architecture.md
    ├── research_gap.md
    ├── literature_survey.md
    ├── scar_algorithm.md
    ├── statistical_contracts.md
    ├── api_documentation.md
    ├── dataset_documentation.md
    ├── evaluation_methodology.md
    ├── user_manual.md
    ├── developer_guide.md
    └── limitations.md
```

Do not create empty placeholder modules merely to satisfy this structure. Every included module must have a clear purpose and functional implementation.

# 9. MULTI-AGENT SYSTEM

Implement specialized agents with clearly defined inputs, outputs, responsibilities, permitted tools and validation requirements.

## Agent 1: Planning Agent

Responsibilities:

- Understand the user's natural language request.
- Analyze available dataset metadata.
- Identify the intended analytical objective.
- Determine whether the task is descriptive analysis, statistical analysis, classification or regression.
- Identify the target variable when applicable.
- Generate a structured execution plan.
- Establish dependencies between operations.
- Select suitable analytical techniques.
- Detect missing prerequisites.
- Ask for clarification when necessary.

The output must be a validated structured plan rather than unrestricted natural language.

Use Pydantic models for plan steps, input references, output artifacts, dependencies and execution parameters.

## Agent 2: Data Engineer Agent

Responsibilities:

- Import CSV and XLSX files.
- Detect dataset schema.
- Analyze missing values.
- Identify possible duplicate records.
- Identify categorical and numerical variables.
- Detect data type inconsistencies.
- Analyze outliers.
- Perform approved preprocessing.
- Track every transformation.
- Preserve the original dataset.

Do not automatically delete outliers or duplicate rows without justification.

Some repeated records may be legitimate.

Record:

- Original dataset version.
- Transformation parameters.
- Changed columns.
- Changed rows.
- Before-and-after statistics.
- Transformation rationale.
- Output dataset version.

## Agent 3: Statistical Analyst Agent

Responsibilities:

- Calculate descriptive statistics.
- Perform grouped aggregations.
- Analyze distributions.
- Calculate correlations.
- Identify associations.
- Perform appropriate hypothesis tests.
- Calculate effect sizes and confidence intervals where applicable.
- Check statistical assumptions.
- Identify invalid analytical conclusions.

Support:

- Mean, median, mode.
- Standard deviation and variance.
- Quantiles and IQR.
- Pearson and Spearman correlation.
- Independent and paired t-tests.
- Mann–Whitney U test.
- Chi-square test.
- ANOVA when appropriate.
- Basic nonparametric alternatives.

Do not automatically apply every statistical test.

Choose methods according to the user's objective, variable types, sampling design and applicable assumptions.

Report limitations and distinguish association from causation.

## Agent 4: Machine Learning Agent

Responsibilities:

- Identify supervised learning task type.
- Select valid features and target variables.
- Create appropriate training and testing datasets.
- Prevent data leakage.
- Construct preprocessing pipelines.
- Train baseline machine learning models.
- Evaluate models using suitable metrics.
- Compare model performance.
- Save trained model artifacts.
- Record reproducible training configurations.

Initially support:

Classification:

- Logistic Regression
- Decision Tree
- Random Forest
- Gradient Boosting

Regression:

- Linear Regression
- Ridge Regression
- Decision Tree Regressor
- Random Forest Regressor
- Gradient Boosting Regressor

Support:

- Train/test split.
- Stratified splitting when appropriate.
- Group-aware splitting when required.
- Time-aware splitting for time-dependent data.
- Cross-validation using training data only.
- Scikit-learn Pipeline.
- ColumnTransformer.
- Categorical encoding.
- Missing-value imputation.
- Numerical scaling.

For classification, support accuracy, precision, recall, F1-score, confusion matrix and ROC-AUC when valid.

For regression, support MAE, MSE, RMSE and R².

Use a simple dummy estimator baseline.

Do not use the final test set for model selection or hyperparameter tuning.

Do not claim high accuracy unless measured.

Use fixed, configurable random seeds for reproducibility.

## Agent 5: Visualization Agent

Responsibilities:

- Select suitable charts based on the data and user request.
- Generate interactive visualizations.
- Validate chart source data.
- Ensure correct labels, units, legends and scales.
- Prevent misleading visual representations.
- Store chart specifications as versioned artifacts.

Support:

- Histograms.
- Bar charts.
- Line charts.
- Scatter plots.
- Box plots.
- Correlation heatmaps.
- Missing-value visualizations.
- Confusion matrices.
- Feature importance plots.
- Model performance comparison charts.

Use Plotly for interactive charts.

## Agent 6: Explainability Agent

Implement two types of explainability.

### Model-level explanations

- SHAP global feature importance.
- Local prediction explanations.
- Feature contribution visualizations.
- Model-specific explainers where appropriate.
- Model-independent alternatives when necessary.

Limit expensive explainability computations using configurable sampling.

Ensure explanations correspond to the correct model version.

### Agent execution explanations

Explain:

- Which operation was performed.
- Which data was consumed.
- Which method was selected.
- Which validation checks passed or failed.
- What error was detected.
- Which evidence supports the diagnosis.
- What corrective action was performed.
- Which artifacts were regenerated.
- Which artifacts were preserved.
- Why human review was requested.

Generate explanations from recorded execution evidence, structured decisions and actual validation results.

Do not invent hidden model reasoning.

Do not present SHAP feature importance as proof of causation.

## Agent 7: Independent Verifier Agent

The verifier must be logically independent from the agent that generated the original result.

Its primary verification mechanism must be deterministic executable validators, not an LLM judge alone.

Responsibilities:

- Verify data quality.
- Verify preprocessing.
- Check statistical assumptions.
- Detect supported forms of data leakage.
- Recalculate numerical results independently.
- Check model evaluation correctness.
- Validate visualizations.
- Verify report claims.
- Identify affected artifacts.
- Generate structured validation results.

An LLM may assist with semantic checks, but it must not override failed mandatory deterministic contracts.

## Agent 8: Recovery Agent

Integrate the SCAR algorithm.

Responsibilities:

- Receive failed contract results.
- Identify the faulty artifact.
- Determine the source operation.
- Analyze downstream dependencies.
- Select an appropriate approved recovery strategy.
- Repair only affected artifacts.
- Revalidate repaired outputs.
- Invalidate stale claims and explanations.
- Preserve independently valid results.
- Escalate unresolved problems.

Use bounded recovery attempts.

Do not allow infinite recovery loops.

## Agent 9: Reporting Agent

Responsibilities:

- Generate an analytical summary.
- Present verified statistics.
- Present visualizations.
- Present machine learning results.
- Include model explanations.
- Include limitations.
- Include validation evidence.
- Include recovery history.
- Link every supported numerical claim to its source artifact.
- Export the final report.

If the system cannot verify an important claim, remove it, mark it explicitly as unverified or request human review.

Do not present uncertain or failed results as verified.

The nine agent roles are logical roles. They do not all need to be separate LLM instances. Prefer deterministic Python implementations for operations that do not require natural language reasoning.

# 10. LANGGRAPH ORCHESTRATION

Implement a typed shared workflow state.

The state should include:

- Run ID.
- Dataset ID.
- User request.
- Dataset metadata.
- Task plan.
- Current execution stage.
- Completed operations.
- Artifact references.
- Pending operations.
- Failed contracts.
- Recovery attempts.
- Validation results.
- Human review status.
- Token usage.
- Execution time.
- Final report references.
- Error records.

Implement conditional graph routing.

Successful operation → verification → next operation.

Failed verification → failure localization → recovery planning → selective re-execution → revalidation.

Unrecoverable error → human review or controlled failure.

The graph must support:

- Checkpointing.
- Pause and resume where practical.
- Structured agent state.
- Safe retries.
- Error recovery.
- Execution logging.
- Progress tracking.

Do not store large DataFrames directly in graph state when artifact references can be used instead.

# 11. ARTIFACT REGISTRY AND VERSIONING

Every significant analytical output must be registered as a versioned artifact.

Artifact types include:

- Raw datasets.
- Cleaned datasets.
- Individual column transformations.
- Data profiles.
- Statistical results.
- Feature matrices.
- Train/test split manifests.
- Fitted preprocessing pipelines.
- Machine learning models.
- Evaluation metrics.
- Predictions.
- Charts.
- SHAP explanations.
- Report claims.
- Final reports.
- Validation records.

Each artifact must contain:

```python
{
    "artifact_id": "unique_identifier",
    "artifact_type": "statistical_result",
    "run_id": "run_identifier",
    "producer_agent": "statistical_analyst",
    "producer_operation": "calculate_revenue",
    "version": 1,
    "input_artifact_ids": [],
    "input_artifact_versions": [],
    "input_columns": [],
    "row_dependency_scope": "explicit_or_all",
    "operation_parameters": {},
    "content_hash": "",
    "storage_reference": "",
    "validation_status": "pending",
    "created_at": "",
    "supersedes": None,
    "metadata": {}
}
```

Use stable content hashing where appropriate.

Artifact states must distinguish:

- Pending.
- Valid.
- Invalid.
- Stale.
- Quarantined.
- Superseded.
- Unverified.

Preserve historical versions.

Do not silently overwrite artifacts.

Use atomic or transactional updates where practical.

# 12. EVIDENCE DEPENDENCY GRAPH

Implement a directed acyclic graph using NetworkX.

Nodes represent versioned analytical artifacts.

Edges represent actual producer-consumer dependencies.

Track dependencies at:

- Dataset level.
- Column level.
- Row-selection level when determinable.
- Operation level.
- Model level.
- Metric level.
- Visualization level.
- Report claim level.

Example:

```text
Raw sales dataset
    ├── Quantity column
    ├── Unit price column
    │
    ├── Cleaned quantity
    ├── Cleaned unit price
    │
    ├── Revenue calculation
    │   ├── Monthly revenue chart
    │   └── Revenue report claim
    │
    └── Independent customer count
        └── Customer report claim
```

If an error occurs in a revenue-specific transformation, the system should identify affected revenue artifacts while preserving an independent customer count only when its dependencies remain valid.

Implement:

- Node registration.
- Edge registration.
- Dependency lookup.
- Upstream traversal.
- Downstream traversal.
- Topological sorting.
- Cycle detection.
- Version consistency checking.
- Artifact impact analysis.
- Graph visualization.
- Graph export.

Dependencies must be captured from trusted operation metadata and actual input references.

Do not rely solely on LLM-generated dependency declarations.

If dependency scope is uncertain, conservatively declare a broader dependency.

If rows are removed, reordered or joined, account for affected row alignment, filters, counts and derived results.

Correctness is more important than minimizing recomputation.

# 13. STATISTICAL CONTRACT ENGINE

Implement an extensible contract validation framework.

A statistical contract is an executable requirement that an operation must satisfy before an output can be accepted.

Create a common contract interface containing:

- Contract ID.
- Contract name.
- Description.
- Applicable artifact types.
- Severity.
- Expected condition.
- Observed condition.
- Validation function.
- Evidence.
- Failure category.
- Suggested repair strategy.
- Validation status.

Validation status must distinguish:

- PASS.
- FAIL.
- NOT_APPLICABLE.
- UNKNOWN.
- ERROR.

Missing evidence or validator execution failure must not automatically count as PASS.

Implement the following contract categories.

## Data quality contracts

- Dataset schema validation.
- Required column existence.
- Data type consistency.
- Missing-value detection.
- Invalid categorical values.
- Duplicate detection.
- Numeric range checks.
- Infinite value detection.
- Empty dataset detection.
- Invalid target values.

## Preprocessing contracts

- Original dataset preservation.
- Transformation logging.
- Row alignment integrity.
- Column alignment integrity.
- Proper missing-value treatment.
- Reproducible transformations.
- Correct filter application.
- Valid feature encoding.
- Dataset version consistency.

## Statistical contracts

- Correct sample sizes.
- Independent numerical recalculation.
- Valid statistical test inputs.
- Applicable assumption checks.
- Correct degrees of freedom where relevant.
- Valid confidence interval bounds.
- Correct aggregation denominators.
- Appropriate correlation methods.
- No unsupported causal claims.
- Correct handling of missing observations.

## Machine learning contracts

- No unintended train/test overlap.
- Appropriate split strategy.
- Training-only preprocessing fit.
- No direct target inclusion among features.
- Detection of configured forbidden or post-outcome features.
- Correct prediction and target alignment.
- Correct evaluation metric calculation.
- Model version consistency.
- Reproducible random seeds.
- No final-test-set hyperparameter selection.

Do not claim to detect every possible form of leakage. Clearly document detectable leakage categories and limitations.

## Visualization contracts

- Correct source artifact.
- Valid axis labels.
- Correct numerical values.
- Consistent units.
- Valid category mappings.
- Consistent chart and artifact versions.

## Report claim contracts

- Numerical values match verified results.
- Units match source evidence.
- Claims reference valid artifacts.
- Referenced artifact versions are current.
- Unsupported conclusions are flagged.
- Invalidated claims cannot appear in a verified report.

Each validator must have independent unit tests.

# 14. CORE ALGORITHM — SCAR

Implement Statistical Contract-based Adaptive Recovery as the central original research component.

SCAR must not merely wrap LangGraph retry functionality.

It must contain custom artifact-level impact analysis and recovery logic.

## Mathematical representation

Let the analytical workflow be:

G = (V, E)

Where V represents versioned analytical artifacts and E represents dependency relationships.

For each artifact v, define mandatory contracts C(v).

An artifact is valid only when all applicable mandatory contracts pass.

When an artifact f fails, determine its potentially affected descendants.

The actual recovery set must contain the failed artifact and dependent artifacts requiring regeneration or revalidation.

The objective is to reduce recovery cost while preserving analytical correctness.

Do not claim global optimality unless formally established.

## SCAR execution stages

### Stage 1: Failure detection

Execute applicable validation contracts.

Identify failed or unknown mandatory checks.

### Stage 2: Failure localization

Determine:

- Faulty artifact.
- Producing operation.
- Failed contract.
- Observed evidence.
- Expected condition.
- Likely fault category.

Distinguish confirmed violations from suspected root causes.

### Stage 3: Impact analysis

Traverse the artifact dependency graph.

Identify:

- Directly affected outputs.
- Indirectly affected outputs.
- Stale model predictions.
- Stale evaluation metrics.
- Stale charts.
- Stale explanations.
- Stale report claims.
- Independent outputs eligible for preservation.

### Stage 4: Recovery strategy selection

Use a typed recovery strategy registry.

Supported strategies should include:

- Reparse data type.
- Reapply a transformation.
- Recalculate a statistic.
- Correct invalid filtering.
- Reconstruct train/test split.
- Refit a preprocessing pipeline.
- Remove configured leakage features.
- Retrain an affected model.
- Recalculate evaluation metrics.
- Regenerate a visualization.
- Regenerate model explanations.
- Correct or invalidate a report claim.

When multiple valid repair options exist, choose a deterministic default where appropriate or request user clarification.

Do not silently change the user's analytical objective.

### Stage 5: Selective re-execution

Use a topologically ordered recovery scheduler.

Repair the affected artifact.

Compare old and new artifact content and dependency versions.

Re-execute dependent operations when:

- A consumed input has changed.
- A dependency is invalid.
- A required validation contract no longer passes.
- Operation parameters have changed.
- Row membership or alignment has changed.
- Dependency scope is uncertain.

Preserve artifacts only when their validity and compatibility can be established.

Avoid duplicate re-execution.

When content is unchanged but the upstream version changes, update or revalidate provenance explicitly.

Do not incorrectly preserve stale artifacts.

### Stage 6: Independent revalidation

Run all applicable mandatory contracts for repaired outputs.

Revalidate affected downstream artifacts.

Do not accept results merely because execution succeeded.

### Stage 7: Claim invalidation

Invalidate any report claim whose supporting evidence becomes invalid, stale or superseded.

Regenerate affected claims using verified evidence.

### Stage 8: Recovery explanation

Generate a structured recovery report containing:

- Detected error.
- Violated contract.
- Original artifact.
- Corrected artifact.
- Affected dependencies.
- Preserved dependencies.
- Repair strategy.
- Recovery attempts.
- Validation outcome.
- Recovery execution time.
- Token usage when applicable.

### Stage 9: Termination

Stop recovery when:

- All required artifacts pass validation.
- Maximum recovery attempts are reached.
- No safe recovery strategy exists.
- Required information is missing.
- User approval is required.

Never enter an infinite loop.

## SCAR required safeguards

- Configurable maximum repair attempts.
- Global execution time limit.
- API request budget.
- Version consistency.
- Graph cycle rejection.
- Idempotent operations where possible.
- Transactional artifact updates.
- Deterministic recovery for supported faults.
- Conservative dependency invalidation.
- Human review fallback.

Implement SCAR independently from the UI so that it can be unit tested and benchmarked.

# 15. ERROR DETECTION AND SELF-HEALING EXAMPLES

Implement demonstrable controlled examples.

Example 1: Incorrect revenue calculation.

Expected revenue is quantity multiplied by unit price.

If an incorrect aggregation is detected, independently recalculate the expected result, repair the faulty artifact and regenerate only the affected chart and report claims.

Example 2: Data leakage.

If preprocessing was fitted on the entire dataset before splitting, detect the incorrect fit scope, reconstruct the preprocessing pipeline, retrain the affected model and regenerate its metrics and explanations.

Preserve unrelated descriptive statistics.

Example 3: Incorrect statistical denominator.

Detect incorrect sample counts, recalculate the affected statistic and invalidate its dependent report claims.

Example 4: Incorrect visualization.

Detect inconsistent chart values, regenerate the chart and preserve valid underlying statistics.

Example 5: Unsupported report claim.

If a report contains a numerical statement inconsistent with its evidence, invalidate and regenerate that claim without unnecessarily retraining the model.

Example 6: Unrecoverable ambiguity.

If the target variable cannot be safely determined, request clarification rather than arbitrarily selecting a target.

Implement a controlled fault demonstration mode that is clearly distinguishable from normal execution.

Fault injection must never modify the user's original dataset.

# 16. FRONTEND APPLICATION

Build a polished, professional, responsive Streamlit application.

Project branding:

- Name: TrustDS AI.
- Tagline: Analyze. Verify. Recover. Explain.
- Visual theme: Modern AI analytics platform.
- Clean, professional layouts.
- Consistent typography.
- Accessible color contrast.
- Responsive visualizations.
- Light and dark theme support where practical.

Use a consistent status system:

- Valid or verified.
- Pending verification.
- Warning.
- Invalid.
- Recovering.
- Human review required.

Do not use misleading verification badges.

## Page 1: Home dashboard

Display:

- Project introduction.
- Dataset upload entry point.
- Recent analysis runs.
- Verified run count.
- Failed run count.
- Detected faults.
- Successful recoveries.
- Recovery time comparison when actual measurements exist.

## Page 2: Dataset management

Provide:

- CSV and XLSX upload.
- Dataset preview.
- Column information.
- Missing-value summary.
- Data type information.
- Dataset statistics.
- Dataset version history.
- Transformation history.
- Download of permitted processed datasets.

## Page 3: AI analysis workspace

Provide:

- Natural language task input.
- Task type selection.
- Target variable selection when needed.
- Agent execution progress.
- Structured task plan.
- Analysis configuration.
- Start and cancel controls where supported.
- Clarification requests.
- Results preview.

## Page 4: Exploratory data analysis

Provide:

- Descriptive statistics.
- Numerical distributions.
- Categorical distributions.
- Missing-value analysis.
- Correlation matrix.
- Grouped analytical results.
- Interactive charts.

## Page 5: Machine learning workspace

Provide:

- Selected task type.
- Feature and target information.
- Preprocessing pipeline.
- Dataset split information.
- Model comparison.
- Evaluation metrics.
- Confusion matrix or regression diagnostics.
- Model training configuration.
- Downloadable evaluation results.

## Page 6: Statistical verification center

Display:

- Executed contracts.
- Passed contracts.
- Failed contracts.
- Unknown validation results.
- Contract categories.
- Severity.
- Expected and observed values.
- Supporting evidence.
- Suggested recovery strategy.

## Page 7: Self-healing recovery center

Display:

- Detected failures.
- Failure localization.
- Affected artifacts.
- Preserved artifacts.
- Repair strategy.
- Before-and-after values.
- Recovery timeline.
- Recovery attempts.
- Recovery status.
- Actual computation and latency measurements.

Include an interactive controlled fault-injection demonstration.

## Page 8: Dependency graph explorer

Display:

- Artifact nodes.
- Dependency edges.
- Artifact versions.
- Validation status.
- Faulty artifacts.
- Stale artifacts.
- Recovered artifacts.
- Preserved artifacts.

Allow selection of an artifact to inspect its metadata and evidence.

## Page 9: Explainable AI dashboard

Display:

- SHAP global feature importance.
- Individual prediction explanations.
- Feature contribution plots.
- Model explanation metadata.
- Agent action explanations.
- Recovery explanations.
- Evidence references.

## Page 10: Verified report

Display:

- User objective.
- Dataset overview.
- Analytical findings.
- Statistical results.
- Visualizations.
- Machine learning performance.
- Explainability.
- Validation summary.
- Recovery history.
- Limitations.
- Claim-level evidence.

Support Markdown, HTML, JSON and CSV exports where applicable.

## Page 11: Research and benchmarking dashboard

Display actual experimental results comparing:

- Single-agent baseline.
- Conventional multi-agent baseline.
- Full restart recovery.
- Task-level recovery.
- Proposed SCAR recovery.

Show measured metrics, experiment configurations, sample counts and limitations.

Do not populate research dashboards with fabricated experimental values.

# 17. BACKEND API

Implement REST APIs using FastAPI.

Recommended endpoints:

```text
GET    /health
POST   /api/datasets/upload
GET    /api/datasets
GET    /api/datasets/{dataset_id}
GET    /api/datasets/{dataset_id}/profile
GET    /api/datasets/{dataset_id}/versions
POST   /api/analysis
GET    /api/runs
GET    /api/runs/{run_id}
GET    /api/runs/{run_id}/status
GET    /api/runs/{run_id}/artifacts
GET    /api/runs/{run_id}/graph
GET    /api/runs/{run_id}/contracts
GET    /api/runs/{run_id}/failures
GET    /api/runs/{run_id}/recoveries
GET    /api/runs/{run_id}/explanations
POST   /api/runs/{run_id}/recover
POST   /api/runs/{run_id}/review
GET    /api/runs/{run_id}/report
GET    /api/runs/{run_id}/export
POST   /api/demo/inject-fault
GET    /api/benchmarks/results
```

Adjust endpoint design as appropriate.

Use:

- Pydantic request and response schemas.
- Consistent error responses.
- Input validation.
- Appropriate HTTP status codes.
- Automatic OpenAPI documentation.
- Structured logging.
- Safe file handling.
- Configurable upload limits.

Long-running operations must not unnecessarily block the application interface.

Use an appropriate local task execution mechanism with persistent run status.

Do not overcomplicate the student prototype with unnecessary distributed infrastructure.

# 18. DATABASE DESIGN

Use SQLite for the initial implementation.

Create database models for:

- Datasets.
- Dataset versions.
- Analysis runs.
- Task plans.
- Agent executions.
- Artifacts.
- Artifact dependencies.
- Validation contracts.
- Validation results.
- Failure records.
- Recovery actions.
- Report claims.
- Reports.
- Experiment runs.
- Experiment metrics.

Use foreign keys and appropriate indexes.

Ensure that version relationships can be traced.

Store large datasets and model files in controlled artifact storage rather than unnecessarily embedding them in SQLite.

Implement consistent database initialization and schema management.

# 19. DATASET SUPPORT

Initially support local CSV and XLSX datasets containing tabular data.

Include small synthetic datasets for offline testing and demonstration.

Provide optional download scripts or import instructions for publicly available datasets:

- UCI Online Retail.
- UCI Bike Sharing.
- UCI Student Performance.
- UCI Bank Marketing.
- UCI Adult.

Verify dataset sources and licenses.

Do not download datasets automatically when internet access is unavailable.

Do not use private medical, financial or personal information.

Use synthetic or appropriately licensed public datasets for demonstrations.

# 20. TRUSTDS-FAULTBENCH

Create a research benchmark named TrustDS-FaultBench.

Its purpose is to evaluate fault detection, error localization, selective recovery, artifact preservation and analytical correctness.

Implement controlled fault injection covering:

1. Data quality errors.
2. Preprocessing and transformation errors.
3. Statistical calculation errors.
4. Machine learning evaluation errors.
5. Data leakage errors.
6. Visualization errors.
7. Unsupported report claims.

Start with a small, thoroughly validated benchmark of approximately 20–30 fault cases and 10 clean control cases.

Expand toward approximately 150 fault cases and 50 clean control cases only after the core benchmark works reliably.

Each benchmark record should contain:

- Case ID.
- Dataset reference.
- Task description.
- Fault category.
- Injected fault.
- Ground-truth error location.
- Expected affected artifacts.
- Expected unaffected artifacts.
- Expected correct result.
- Evaluation method.
- Expected repair when known.
- Clean reference configuration.

Keep ground-truth labels separate from the executing recovery system.

Do not allow SCAR to access expected answers, fault locations or repair labels during benchmark execution.

Avoid data leakage between development cases and held-out evaluation cases.

Create:

- Benchmark schema.
- Fault injection engine.
- Dataset generator.
- Benchmark loader.
- Baseline runner.
- Proposed SCAR runner.
- Evaluation engine.
- Experiment result exporter.
- Benchmark documentation.

Use random seeds and reproducible configurations.

# 21. RESEARCH BASELINE SYSTEMS

Implement genuine baseline systems.

## Baseline A: Single-agent system

One LLM-driven planning and execution workflow using the same approved analytical tools.

## Baseline B: Conventional multi-agent system

Specialized agent workflow without the proposed SCAR mechanism.

## Baseline C: Statistical verification with full restart

Use the same contract engine as the proposed system, but restart the complete analytical workflow when a fault is detected.

## Baseline D: Statistical verification with task-level recovery

Recover the failed task and all relevant downstream tasks at the operation level.

## Proposed system: SCAR

Use statistical contracts, versioned artifacts, fine-grained lineage and selective recovery.

Maintain comparable experimental conditions:

- Same dataset.
- Same tasks.
- Same model provider.
- Same model configuration.
- Same analytical tool registry.
- Same applicable validation rules.
- Same fault injection.
- Same retry budgets.
- Same correctness criteria.

Where configurations differ by design, document those differences.

Do not artificially weaken baseline implementations to make SCAR appear superior.

# 22. EVALUATION METRICS

Implement actual calculation of:

- Task completion rate.
- Correct analytical result rate.
- Fault detection precision.
- Fault detection recall.
- Fault detection F1-score.
- Failure localization accuracy.
- Recovery success rate.
- Artifact preservation accuracy.
- Unnecessary re-execution rate.
- Stale artifact publication rate.
- Claim correctness.
- Abstention rate.
- Human intervention frequency.
- Total execution time.
- Recovery execution time.
- Number of executed operations.
- Token consumption when available.
- Estimated API cost using configurable prices.
- Reproducibility.

Measure execution time using appropriate monotonic timing functions.

Compare recovery overhead and end-to-end execution overhead.

Report unsuccessful runs, not only successful ones.

Export experiment results as CSV and JSON.

Include:

- Experiment configuration.
- Random seed.
- Software version.
- Sample count.
- Individual task outcomes.
- Aggregate metrics.
- Runtime environment information.

When sufficient experiments exist, report confidence intervals or suitable statistical comparisons.

Do not invent research findings.

# 23. ABLATION STUDIES

Implement configurable ablation experiments.

Evaluate:

1. System without statistical contracts.
2. System without fine-grained artifact dependencies.
3. System without selective recovery.
4. System without claim-level revalidation.
5. Complete proposed SCAR system.

The purpose is to evaluate the contribution of each component.

Do not force the experimental results to support the proposed hypothesis.

Negative results and limitations must be documented honestly.

# 24. SECURITY AND TRUSTWORTHINESS

Security is a mandatory requirement.

Implement:

- Environment-based API key management.
- No hardcoded credentials.
- No API keys exposed in the frontend.
- Restricted file upload formats.
- Configurable file-size limits.
- Safe filename handling.
- Path traversal protection.
- Upload content validation.
- Safe artifact storage.
- Input sanitization.
- Structured output validation.
- Sensitive information masking in logs.
- Restricted tool permissions.
- Request and execution timeouts.
- Resource usage limits.
- Safe exception handling.

Treat dataset contents and uploaded text as untrusted data.

Do not interpret instructions embedded in a dataset as trusted system instructions.

Do not give the LLM unrestricted shell, filesystem or network access.

Prefer a typed, allowlisted analytical tool registry.

Do not use unrestricted eval or exec on LLM-generated code.

For the initial version, implement analytical operations through approved Python functions and validated parameters.

If arbitrary code execution is added later, require a genuinely isolated execution environment with restricted network access, controlled filesystem access, CPU and memory limits and execution timeouts.

Do not claim that a normal Python subprocess is a secure sandbox.

Do not deserialize untrusted pickle or joblib files.

Only load model artifacts created by the trusted application itself.

Minimize the data sent to external LLM providers.

Prefer dataset schema, aggregated summaries and limited samples rather than raw private datasets.

Clearly disclose external data transmission to the user.

Default to local-only application access unless authentication and deployment security have been implemented.

# 25. ERROR HANDLING AND LOGGING

Implement structured error handling across the project.

Include:

- Invalid upload errors.
- Missing column errors.
- Dataset parsing errors.
- Statistical calculation errors.
- Model training errors.
- Contract execution errors.
- LLM provider errors.
- Rate-limit errors.
- Graph consistency errors.
- Recovery errors.
- Database errors.
- Report generation errors.

Record:

- Timestamp.
- Run ID.
- Agent ID.
- Operation ID.
- Artifact ID.
- Error type.
- Sanitized error message.
- Recovery status.

Do not expose internal stack traces or sensitive information in the user interface.

Maintain sufficient diagnostic information for developers.

# 26. TESTING REQUIREMENTS

Implement comprehensive automated tests.

## Unit tests

Test:

- Dataset ingestion.
- Data profiling.
- Statistical calculations.
- Data preprocessing.
- Feature engineering.
- Machine learning pipelines.
- Every statistical contract.
- Artifact versioning.
- Dependency graph operations.
- Failure localization.
- Recovery strategy selection.
- Selective re-execution.
- Claim invalidation.
- Explainability functions.
- Metric calculations.

## Integration tests

Test:

- Dataset upload to analysis completion.
- Complete multi-agent execution.
- Contract failure to recovery completion.
- Model retraining and explanation regeneration.
- Report generation.
- Backend API interaction.
- Database persistence.
- Checkpoint recovery where supported.

## Recovery correctness tests

Verify that:

- Only legitimately unaffected artifacts are preserved.
- Invalid artifacts are not published.
- Stale claims are invalidated.
- Repaired model explanations correspond to the new model.
- Multiple failures are handled correctly.
- Unknown dependency scopes cause conservative invalidation.
- Graph cycles are rejected.
- Recovery terminates within configured limits.

## Security tests

Test:

- Path traversal.
- Unsupported file formats.
- Malformed dataset files.
- Oversized uploads.
- Invalid analytical parameters.
- Untrusted dataset instructions.
- Unauthorized artifact access where applicable.
- Attempts to invoke unsupported tools.
- Secret leakage in logs.

## Regression tests

Maintain tests for previously discovered bugs.

Use deterministic offline providers and mocked external API responses for normal automated tests.

Mark live API integration tests separately.

Do not require paid API access to run the main test suite.

Run the tests and fix actual failures.

Do not report that tests pass unless they have been executed successfully.

# 27. OFFLINE DEMONSTRATION MODE

The project must work without an API key for university demonstrations and automated testing.

Implement a deterministic offline demonstration provider that supports predefined analytical objectives and structured task plans.

Include a complete offline demo workflow that:

1. Loads a sample retail dataset.
2. Generates a structured analysis plan.
3. Performs data profiling.
4. Cleans selected data.
5. Calculates statistical results.
6. Generates charts.
7. Trains an appropriate machine learning model.
8. Produces SHAP explanations where supported.
9. Executes statistical contracts.
10. Injects a controlled analytical error.
11. Detects the error.
12. Runs SCAR.
13. Displays affected and preserved artifacts.
14. Verifies the corrected results.
15. Generates a final report.
16. Compares recovery performance against a baseline.

Clearly label offline demonstration mode.

Do not present deterministic fixtures as live LLM intelligence.

# 28. DOCUMENTATION REQUIREMENTS

Create professional documentation suitable for both engineers and university evaluators.

## README.md

Include:

- Project title.
- Overview.
- Problem statement.
- Proposed solution.
- Main features.
- Architecture diagram.
- Technology stack.
- Installation.
- Environment configuration.
- How to run.
- Offline demo instructions.
- Testing instructions.
- Benchmark instructions.
- Project structure.
- Research contribution.
- Limitations.

## Academic documentation

Create separate Markdown documents containing:

- Abstract.
- Introduction.
- Problem statement.
- Existing system.
- Proposed system.
- Literature survey.
- Research gap.
- System requirements.
- System architecture.
- Module descriptions.
- Mathematical formulation.
- SCAR algorithm.
- Algorithm pseudocode.
- Workflow diagrams.
- Dataset descriptions.
- Experimental methodology.
- Actual experimental results when available.
- Limitations.
- Future enhancements.
- Conclusion.
- Verified references.

Use Mermaid diagrams for:

- System architecture.
- Multi-agent workflow.
- SCAR flowchart.
- Dependency graph.
- Use case diagram or equivalent use case representation.
- Sequence diagram.
- Database entity relationship diagram.
- Data flow diagram.

Do not invent references, publication details, screenshots or experimental results.

# 29. INSTALLATION AND EXECUTION

Provide verified installation instructions for Windows and Linux.

Support local execution using a virtual environment.

Provide an .env.example containing configurable settings such as:

```env
APP_ENV=development
LLM_PROVIDER=offline
LLM_MODEL=
LLM_API_KEY=
LLM_BASE_URL=
DATABASE_URL=sqlite:///./trustds.db
MAX_UPLOAD_MB=20
MAX_RECOVERY_ATTEMPTS=3
MAX_EXECUTION_SECONDS=300
MAX_LLM_REQUESTS_PER_RUN=20
RANDOM_SEED=42
LOG_LEVEL=INFO
```

Adapt the configuration to the implemented application.

Provide commands for:

- Dependency installation.
- Database initialization.
- Backend startup.
- Frontend startup.
- Offline demonstration.
- Running automated tests.
- Running research experiments.
- Generating benchmark reports.

Provide Docker support if it can be implemented and tested without unnecessarily delaying the core project.

Do not state that Docker deployment works unless verified.

# 30. DEVELOPMENT PHASES

Execute the project in the following order.

## Phase 1: Foundation

- Repository structure.
- Dependency configuration.
- Application configuration.
- Shared schemas.
- Database initialization.
- Dataset ingestion.
- Logging.
- Basic tests.

## Phase 2: Data science engine

- Data profiling.
- Preprocessing.
- Statistical analysis.
- Visualization.
- Classification.
- Regression.
- Model evaluation.

## Phase 3: Agentic AI

- Provider abstraction.
- Offline demonstration provider.
- Structured planning.
- Agent interfaces.
- LangGraph orchestration.
- Tool registry.
- Execution state.

## Phase 4: Trustworthy AI

- Statistical contract engine.
- Independent validators.
- Artifact registry.
- Artifact versioning.
- Evidence dependency graph.

## Phase 5: Original research algorithm

- Failure detection.
- Failure localization.
- Impact analysis.
- Recovery strategy registry.
- SCAR selective recovery.
- Claim invalidation.
- Recovery revalidation.
- Recovery explanations.

## Phase 6: Explainable AI

- SHAP integration.
- Feature importance.
- Local explanations.
- Execution evidence.
- Verified report generation.

## Phase 7: Application development

- FastAPI endpoints.
- Streamlit interface.
- Dashboard pages.
- Dataset management.
- Analysis workspace.
- Verification center.
- Recovery dashboard.
- Dependency graph explorer.

## Phase 8: Research evaluation

- TrustDS-FaultBench.
- Baseline systems.
- Evaluation metrics.
- Ablation experiments.
- Experiment exports.
- Research dashboard.

## Phase 9: Quality assurance

- Unit tests.
- Integration tests.
- Security tests.
- Recovery correctness tests.
- Offline end-to-end demonstration.
- Performance checks.
- Bug fixes.

## Phase 10: Final delivery

- README.
- User documentation.
- Developer documentation.
- Academic documentation.
- Architecture diagrams.
- Installation scripts.
- Final project status.
- Actual test and experiment summaries.

Prioritize a fully functional minimum viable product before implementing optional features.

Do not leave the core research contribution incomplete while spending excessive time on frontend decoration.

# 31. ACCEPTANCE CRITERIA

The project is considered successfully implemented only when the following can be demonstrated.

1. A user can upload a valid CSV or XLSX dataset.
2. The system can profile the dataset.
3. The user can request supported analytical tasks.
4. The system generates a validated execution plan.
5. Specialized agents execute the plan.
6. Statistical analysis produces correct results.
7. Classification and regression models can be trained.
8. Model evaluation follows valid data splitting procedures.
9. Significant outputs are stored as versioned artifacts.
10. Actual dependencies are represented in an evidence graph.
11. Statistical contracts independently verify results.
12. A controlled analytical error can be introduced.
13. The system detects the error.
14. SCAR identifies the affected artifacts.
15. The system repairs affected operations.
16. Independently valid artifacts are preserved.
17. Repaired outputs are verified.
18. Stale report claims are invalidated.
19. Model explanations are generated for supported models.
20. Recovery explanations reference actual evidence.
21. The frontend displays the execution and recovery process.
22. A verified report can be generated.
23. Baseline recovery systems can be executed.
24. Benchmark results can be exported.
25. Main automated tests run without a paid API key.
26. The offline end-to-end demonstration is functional.
27. Setup instructions are reproducible.
28. Known limitations are documented.

A feature must not be marked complete solely because a file or class exists.

# 32. OPTIONAL FUTURE ENHANCEMENTS

Only implement these after all mandatory core functionality is working:

- Time-series forecasting.
- Advanced SQL analytics.
- Fairness evaluation using Fairlearn.
- Confidence calibration.
- Automatic experiment notebook generation.
- PostgreSQL integration.
- Multi-user authentication.
- Enhanced observability.
- Additional LLM providers.
- Advanced hyperparameter optimization.
- Additional dataset formats.
- Containerized deployment.

Do not allow optional enhancements to compromise the completion of the mandatory project.

# 33. STRICT QUALITY RULES

Follow these rules throughout development:

- No fake implementation.
- No fabricated benchmark results.
- No placeholder buttons presented as working features.
- No hardcoded analytical answers.
- No fabricated API responses.
- No invented citations.
- No fake confidence percentages.
- No hardcoded accuracy claims.
- No uncontrolled LLM-generated code execution.
- No unbounded agent loops.
- No exposure of secrets.
- No unnecessary dependencies.
- No silent failure handling.
- No publishing unverified analytical results as verified.
- No copying research implementations without checking licenses.
- No claiming novelty without adequate evidence.
- No claiming successful testing without executing tests.

Use meaningful variable names, type hints, docstrings and clean coding practices.

Keep functions focused and testable.

Use dependency injection where appropriate.

Prefer simple, reliable implementations over unnecessary architectural complexity.

# 34. FINAL DELIVERABLES

Deliver:

1. Complete project source code.
2. Functional multi-agent orchestration.
3. Functional data science engine.
4. Statistical contract validation system.
5. Versioned artifact registry.
6. Evidence dependency graph.
7. SCAR recovery algorithm.
8. Explainable AI module.
9. FastAPI backend.
10. Professional Streamlit frontend.
11. SQLite persistence.
12. TrustDS-FaultBench.
13. Genuine baseline implementations.
14. Evaluation metrics.
15. Automated tests.
16. Sample datasets.
17. Offline demonstration.
18. Environment configuration template.
19. Installation and execution documentation.
20. Academic project documentation.
21. Architecture and workflow diagrams.
22. Research experiment results where experiments have actually been executed.
23. Known limitations.
24. Future enhancement recommendations.

# 35. FINAL VERIFICATION

Before declaring the project complete:

- Inspect the complete repository.
- Check for missing imports.
- Check dependency compatibility.
- Check environment configuration.
- Check database initialization.
- Run automated tests.
- Run the offline demonstration.
- Execute the core data analysis workflow.
- Execute a controlled fault-injection scenario.
- Verify selective recovery.
- Verify preserved artifacts.
- Verify final report evidence.
- Run a small baseline comparison.
- Check security safeguards.
- Inspect documentation accuracy.
- Fix discovered issues.

Provide a final engineering report containing:

- Completed features.
- Project architecture.
- Important implementation decisions.
- SCAR algorithm implementation summary.
- Test commands and actual results.
- Actual experiment results.
- Known bugs or incomplete functionality.
- External dependencies.
- Installation commands.
- Application startup commands.
- Offline demonstration instructions.
- Research limitations.
- Recommended next steps.

If any required functionality cannot be completed because of missing credentials, unavailable dependencies, restricted execution permissions or environment limitations, explicitly document the blocker and complete all other functionality that can be implemented.

Do not conceal incomplete work.

# BEGIN DEVELOPMENT

Start by inspecting the repository and development environment.

Create the implementation plan and persistent AGENTS.md instructions.

Then proceed with the actual implementation of TrustDS AI, beginning with the project foundation and a working end-to-end vertical slice.

Continue through the development phases, testing and correcting the system as you progress.

Your priority is to deliver a real, functional, academically defensible and experimentally evaluable autonomous data science platform, with SCAR as its central research contribution.

Do not stop after giving me instructions about how to build the project. Build the project within the available workspace.