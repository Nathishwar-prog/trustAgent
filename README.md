# TrustDS AI

**Analyze. Verify. Recover. Explain.**

An Explainable Self-Healing Multi-Agent Data Science Framework Using Statistical Contracts and Evidence-Aware Selective Recovery.

TrustDS AI is a local research application for tabular analysis. Its SCAR engine detects contract failures, follows artifact dependencies, repairs affected outputs, preserves independently valid branches, and revalidates report evidence. Deterministic tools and offline plans make the university demonstration reproducible without an API key.

## What works

- CSV/XLSX ingestion, immutable originals, profiling, explicit statistical tests and Plotly exploration.
- Classification and regression, dummy baselines, training-only cross-validation, group/time-aware splitting, and sampled SHAP explanations.
- Nine logical agent roles coordinated by LangGraph with SQLite checkpoints.
- Versioned evidence, independent numerical contracts, bounded SCAR recovery and publication gates.
- FastAPI background jobs and an eleven-workspace Streamlit interface.
- Controlled fault demonstrations, 20 injected cases plus 10 controls, five execution policies and four ablations.
- Markdown, HTML, JSON and CSV reports; measured benchmark exports.

This is a research prototype, not an unrestricted autonomous analyst. Natural-language task proposals resolve into explicit typed settings. Read [limitations](docs/limitations.md) and [project status](PROJECT_STATUS.md) before making academic claims.

## Completion update

Added configurable domain contracts, independent metric/test validators, natural-language task proposals, filtering/grouping, processed exports, isolated workers, crash recovery, database migrations, optional bearer authentication and Docker/Compose packaging. See [current verification and remaining limits](PROJECT_STATUS.md).

## Architecture

```mermaid
flowchart TD
 UI[Streamlit] --> API[FastAPI local job service]
 API --> PLAN[Typed plan and LangGraph]
 PLAN --> TOOLS[Approved analytical tools]
 TOOLS --> REG[Versioned SQLite artifact registry]
 REG --> VERIFY[Independent contracts]
 VERIFY -->|failed| SCAR[SCAR impact analysis and repair]
 SCAR --> TOOLS
 VERIFY -->|current valid evidence| REPORT[Verified claims and reports]
 REG --> GRAPH[NetworkX evidence DAG]
 GRAPH --> SCAR
```

## Install

Verified environment: Linux, Python **3.12.14**. The exact resolved dependency versions are in `requirements.lock.txt`. Python 3.12 is required by the tested current scikit-learn stack.

```bash
git clone https://github.com/Sugainasyedali/phase.git
cd phase
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock.txt
python -m pip install --no-deps -e .
cp .env.example .env
python -m scripts.init_db
```

Windows PowerShell equivalent (commands supplied; Windows execution has not been tested):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock.txt
python -m pip install --no-deps -e .
Copy-Item .env.example .env
python -m scripts.init_db
```

## Run

In one terminal:

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8008
```

In a second terminal, with the same virtual environment:

```bash
python -m streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501
```

Open `http://127.0.0.1:8501`. API documentation: `http://127.0.0.1:8008/docs`.

1. Import `datasets/sample/retail.csv` in **Datasets**.
2. In **Analysis workspace**, select regression, target `sales`, features `quantity`, `unit_price`, `region`.
3. Start analysis and refresh. Inspect verification, ML and SHAP results.
4. In **Recovery**, inject a revenue fault. Refresh to see affected and preserved artifacts.
5. Export the verified report after recovery completes.

Default access is loopback only. There is no multi-user authentication; do not expose this service directly on a public interface.

## Offline demo and tests

```bash
python -m scripts.demo
python -m pytest
python -m pip check
# With the backend running, optionally check all UI workspaces:
python -m scripts.ui_smoke
python -m benchmarks.experiment_runner --quick
python -m benchmarks.experiment_runner --ablations
```

The demo verifies selective recovery and writes `runtime/demo/demo-report.md`. Benchmark outputs are written to `experiments/faultbench/` and registered for the Research page. The full matrix includes 270 case/policy evaluations; it can take several minutes.

## Configuration

`.env.example` documents storage, upload, execution, recovery and request budgets. `LLM_PROVIDER=offline` is the default. For a compatible service set `LLM_PROVIDER=compatible` (or `openai`, `groq`, `ollama`), `LLM_BASE_URL` to the OpenAI-compatible API root, `LLM_MODEL`, and optionally `LLM_API_KEY`. Ollama uses its compatible `/v1` endpoint. Models are user-configured, never hardcoded.

External mode sends the user objective and approved plan metadata to that service. It does not send dataset rows. The provider can describe the plan but cannot introduce arbitrary operations. Credentials stay server-side. Provider behavior is tested with mocked responses; live paid calls have not been made.

## Repository map

| Location | Responsibility |
| --- | --- |
| `trustds/data_science` | Ingestion, statistics, supervised pipelines |
| `trustds/orchestration` | Typed LangGraph workflow and approved operation producers |
| `trustds/contracts` | Independent validation |
| `trustds/artifacts` | SQLite registry, versions and evidence DAG |
| `trustds/scar` | Diagnosis, impact analysis, selective recovery |
| `trustds/llm` | Offline and compatible provider interfaces |
| `trustds/services` | Application lifecycle and verified exports |
| `backend`, `frontend` | API and Streamlit client |
| `benchmarks`, `experiments` | Fault injection, evaluator and actual measurements |
| `tests`, `docs` | Verification and engineering/academic documentation |

## Research contribution and limits

SCAR operates on a trusted artifact DAG rather than retrying the entire LangGraph workflow. Its contribution here is an implemented, testable recovery policy coupled to current-version claim evidence. The measured synthetic benchmark is evidence for these specific fault cases only. It does not establish first-of-kind novelty, superiority to published systems, or real-world LLM reliability.

See [SCAR](docs/scar_algorithm.md), [evaluation methodology](docs/evaluation_methodology.md), [literature survey](docs/literature_survey.md), [engineering report](docs/engineering_report.md), and [user manual](docs/user_manual.md).
