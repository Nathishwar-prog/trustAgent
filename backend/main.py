"""Local-only API. Run behind authentication before exposing remotely."""

import io
import json
from contextlib import asynccontextmanager
from typing import Literal
import pandas as pd
import networkx as nx
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, Response
from trustds.services.application import Application
from trustds.schemas import Task, FaultRequest, ReviewRequest
from benchmarks.faults import inject
from trustds.security import UploadLimitMiddleware, TokenAuthMiddleware
from trustds.llm.planning import PlanningRequest, resolve


def create_app(service=None):
    app_service = service or Application()

    @asynccontextmanager
    async def lifespan(api):
        yield
        app_service.pool.shutdown(wait=False, cancel_futures=True)

    api = FastAPI(title="TrustDS AI", version="0.1.0", lifespan=lifespan)
    api.state.service = app_service
    api.add_middleware(TokenAuthMiddleware, token=app_service.settings.api_auth_token)
    api.add_middleware(
        UploadLimitMiddleware,
        max_bytes=(app_service.settings.max_upload_mb + 1) * 1024**2,
    )

    @api.exception_handler(KeyError)
    async def missing(_, exc):
        return JSONResponse(status_code=404, content={"detail": "Resource not found"})

    @api.exception_handler(ValueError)
    async def invalid(_, exc):
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @api.exception_handler(Exception)
    async def internal(_, exc):
        return JSONResponse(
            status_code=500,
            content={"detail": "Operation failed; consult local diagnostics"},
        )

    @api.get("/health")
    def health():
        return {"status": "ok", "mode": app_service.settings.llm_provider}

    @api.post("/api/datasets/upload", status_code=201)
    async def upload(file: UploadFile = File(...)):
        content = await file.read(app_service.settings.max_upload_mb * 1024**2 + 1)
        key = app_service.upload(content, file.filename)
        return {"dataset_id": key}

    @api.get("/api/datasets")
    def datasets():
        return app_service.registry.list("dataset")

    @api.get("/api/datasets/{key}")
    def dataset(key: str):
        record = app_service.registry.get(key, "dataset")
        record["preview"] = json.loads(
            app_service.dataframe(key).head(30).to_json(orient="records")
        )
        return record

    @api.get("/api/datasets/{key}/profile")
    def profile(key: str):
        return app_service.registry.get(key, "dataset")["profile"]

    @api.get("/api/datasets/{key}/versions")
    def versions(key: str):
        original = app_service.registry.get(key, "dataset")
        versions = [{"kind": "original", **original}]
        for run in app_service.registry.list("run"):
            if run["task"]["dataset_id"] == key:
                versions.extend(
                    {
                        "kind": a["name"],
                        "run_id": run["id"],
                        "artifact_id": a["artifact_id"],
                        "version": a["version"],
                        "status": a["validation_status"],
                    }
                    for a in app_service.registry.artifacts(run["id"])
                    if a["name"] in ("prepared", "cleaned")
                )
        return versions

    @api.get("/api/datasets/{key}/download")
    def download(key: str):
        return Response(
            app_service.dataframe(key).to_csv(index=False),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=dataset.csv"},
        )

    @api.post("/api/planning")
    def planning(body: PlanningRequest):
        return resolve(
            body, app_service.dataframe(body.dataset_id), app_service.settings
        )

    @api.post("/api/analysis", status_code=202)
    def analyze(task: Task):
        if (
            sum(
                r["status"] in ("queued", "running", "recovering")
                for r in app_service.registry.list("run")
            )
            >= 4
        ):
            raise HTTPException(429, "Local job queue is full")
        return {"run_id": app_service.create_run(task, background=True)}

    @api.get("/api/runs")
    def runs():
        return app_service.registry.list("run")

    @api.get("/api/runs/{key}")
    @api.get("/api/runs/{key}/status")
    def run(key: str):
        return app_service.registry.get(key, "run")

    @api.get("/api/runs/{key}/artifacts")
    def artifacts(key: str, history: bool = False):
        app_service.registry.get(key, "run")
        return app_service.registry.artifacts(key, current=not history)

    @api.get("/api/runs/{key}/graph")
    def graph(key: str, history: bool = False):
        app_service.registry.get(key, "run")
        return nx.node_link_data(
            app_service.registry.graph(key, current=not history), edges="edges"
        )

    @api.get("/api/runs/{key}/processed-dataset")
    def processed_dataset(key: str):
        app_service.report(key, "json")
        from trustds.data_science.ingestion import from_payload

        artifact = app_service.registry.latest(key)["cleaned"]
        return Response(
            from_payload(artifact["payload"]).to_csv(index=False),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=processed.csv"},
        )

    @api.get("/api/runs/{key}/contracts")
    def contracts(key: str):
        app_service.registry.get(key, "run")
        return app_service.registry.logs(key, "contract")

    @api.get("/api/runs/{key}/failures")
    def failures(key: str):
        return [
            c for c in contracts(key) if c["status"] not in ("PASS", "NOT_APPLICABLE")
        ]

    @api.get("/api/runs/{key}/recoveries")
    def recoveries(key: str):
        app_service.registry.get(key, "run")
        return app_service.registry.logs(key, "recovery")

    @api.get("/api/runs/{key}/explanations")
    def explanations(key: str):
        app_service.registry.get(key, "run")
        return {
            "actions": app_service.registry.logs(key, "execution"),
            "recovery": recoveries(key),
            "model": app_service.registry.latest(key).get("explanation"),
        }

    @api.post("/api/runs/{key}/recover", status_code=202)
    def repair(key: str):
        record = app_service.registry.get(key, "run")
        if record["status"] in ("running", "queued", "recovering"):
            raise HTTPException(409, "Run already active")
        record["status"] = "recovering"
        app_service.registry.put("run", record, key)
        app_service.pool.submit(app_service.repair, key)
        return {"run_id": key, "status": "recovering"}

    @api.post("/api/runs/{key}/resume", status_code=202)
    def resume(key: str):
        record = app_service.registry.get(key, "run")
        if record["status"] in ("running", "queued", "recovering"):
            raise HTTPException(409, "Run already active")
        record["status"] = "queued"
        record["cancel_requested"] = False
        app_service.registry.put("run", record, key)
        app_service.pool.submit(app_service.execute, key)
        return {"run_id": key}

    @api.post("/api/runs/{key}/cancel")
    def cancel(key: str):
        record = app_service.registry.get(key, "run")
        record["cancel_requested"] = True
        app_service.registry.put("run", record, key)
        return {
            "status": "cancellation_requested",
            "detail": "Stops at the next operation boundary",
        }

    @api.post("/api/runs/{key}/review")
    def review(key: str, body: ReviewRequest):
        app_service.registry.get(key, "run")
        app_service.registry.log(key, "review", {"note": body.note})
        return {
            "status": "recorded",
            "detail": "Review does not override failed contracts",
        }

    @api.get("/api/runs/{key}/report")
    @api.get("/api/runs/{key}/export")
    def report(key: str, format: Literal["json", "markdown", "html", "csv"] = "json"):
        data = app_service.report(key, format)
        if format == "json":
            return data
        return Response(
            data,
            media_type={
                "markdown": "text/markdown",
                "html": "text/html",
                "csv": "text/csv",
            }[format],
        )

    @api.post("/api/demo/inject-fault", status_code=202)
    def fault(body: FaultRequest):
        record = app_service.registry.get(body.run_id, "run")
        if record["status"] in ("running", "queued", "recovering"):
            raise HTTPException(409, "Run already active")
        name = inject(app_service, body.run_id, body.fault)
        if body.recover:
            app_service.pool.submit(app_service.repair, body.run_id)
        return {
            "run_id": body.run_id,
            "affected_artifact": name,
            "mode": "controlled demonstration",
        }

    @api.get("/api/benchmarks/results")
    def benchmarks():
        return app_service.registry.list("experiment")

    return api


app = create_app()
