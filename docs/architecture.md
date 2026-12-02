# Architecture and interfaces

The application has nine logical roles: planner, data engineer, statistical analyst, ML engineer, visualization, explainability, verifier, recovery and reporter. Roles are deterministic Python tools except the optional structured planning provider. They are not nine independent LLMs.

`Task` is the validated public configuration. `Step` and `Plan` describe approved operations. `Operation` declares actual input names and column/row scope. Its producer receives only registered input artifacts. `Check` records mandatory verdicts and expected/observed evidence. `WorkflowState` carries references, not DataFrames.

The API admits local jobs to one worker. SQLAlchemy uses SQLite WAL and foreign keys. Generic typed records store datasets, runs and experiments; immutable artifacts and explicit dependency rows store evidence. Audit records store plans, agent executions, checks, reviews and recovery actions. JSON payloads avoid unsafe general deserialization. Large originals and trusted model files live outside the database. Fitted preprocessing and estimator share a model artifact; split, prediction, metrics and explanation artifacts are separate.

```mermaid
flowchart LR
 P[Planning] --> D[Data engineer]
 D --> S[Statistical analyst]
 D --> M[ML engineer]
 S --> V[Visualization]
 M --> X[Explainability]
 S --> C[Verifier]
 M --> C
 V --> C
 X --> C
 C -->|failure| R[Recovery]
 R --> C
 C -->|pass| O[Reporter]
 O --> C2[Claim verification]
```

```mermaid
erDiagram
 RECORDS ||--o{ ARTIFACTS : owns_run
 RECORDS ||--o{ AUDIT : records
 ARTIFACTS ||--o{ DEPENDENCIES : parent
 ARTIFACTS ||--o{ DEPENDENCIES : child
 RECORDS { string id PK string kind string payload }
 ARTIFACTS { string id PK string run_id FK string name int version string status string payload string meta }
 DEPENDENCIES { string parent PK,FK string child PK,FK }
 AUDIT { int id PK string run_id FK string kind string payload }
```

```mermaid
sequenceDiagram
 actor User
 participant UI as Streamlit
 participant API as FastAPI
 participant W as Local worker
 participant V as Contracts
 participant S as SCAR
 User->>UI: Upload and configure
 UI->>API: POST dataset and analysis
 API-->>UI: Run ID (202)
 API->>W: Execute approved plan
 W->>V: Check every output
 V-->>W: Verdicts
 W->>S: Failed evidence
 S->>W: Topological affected operations
 W->>V: Revalidate versions and claims
 UI->>API: Poll status and request report
 API-->>UI: Verified report or blocked publication
```

LangGraph persists state in `checkpoints.db`. Explicit resume reconstructs trusted operations and reuses validated artifacts, then revalidates all evidence. It is an application-level restart/resume, not a promise of transparent exactly-once crash recovery. A worker restart changes active runs to human review.
