# API

Run the backend on `127.0.0.1:8008`. Interactive OpenAPI documentation is at `/docs` and schema at `/openapi.json`. Pydantic schemas define accepted analytical settings. No authentication is provided; keep access local.

| Method | Endpoint | Behavior |
| --- | --- | --- |
| GET | `/health` | Service status and provider mode |
| POST | `/api/datasets/upload` | Multipart CSV/XLSX, returns dataset_id (201) |
| GET | `/api/datasets` | List immutable original datasets |
| GET | `/api/datasets/{id}` | Metadata and first 30 rows |
| GET | `/api/datasets/{id}/profile` | Profiling result |
| GET | `/api/datasets/{id}/versions` | Original version history |
| GET | `/api/datasets/{id}/download` | CSV data |
| POST | `/api/analysis` | Validated Task, queued run_id (202) |
| GET | `/api/runs` | Persistent run list |
| GET | `/api/runs/{id}` or `/status` | Stage, status, plan, errors |
| GET | `/api/runs/{id}/artifacts?history=true` | Versioned outputs |
| GET | `/api/runs/{id}/graph?history=true` | Node-link dependency JSON |
| GET | `/api/runs/{id}/contracts` or `/failures` | Historical check evidence |
| GET | `/api/runs/{id}/recoveries` or `/explanations` | Recovery and action evidence |
| POST | `/api/runs/{id}/recover` | Queue independent validation/repair |
| POST | `/api/runs/{id}/resume` | Explicit interrupted-run resume |
| POST | `/api/runs/{id}/cancel` | Cooperative cancellation |
| POST | `/api/runs/{id}/review` | Record a note, no validation override |
| GET | `/api/runs/{id}/report` or `/export` | `format=json,markdown,html,csv`; requires verified evidence |
| POST | `/api/demo/inject-fault` | Controlled fault type/run_id/recover flag |
| GET | `/api/benchmarks/results` | Measured registered experiments |

Example analysis body:

```json
{"dataset_id":"RETURNED_ID","task_type":"regression","target":"sales","features":["quantity","unit_price","region"],"request":"Predict sales and verify revenue","split":"random","seed":42}
```

Errors use `detail`: 404 for missing resources, 422 for invalid data/configuration, 409 for conflicting run actions, 429 for a full local queue, and sanitized 500 for unexpected failures. A 202 acknowledges scheduling, not analytical success. Poll until verified or human_review. Publication performs another evidence check.
