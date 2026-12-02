import io
import json
import html
import hashlib
import time
import uuid
import threading
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from trustds.config import Settings
from trustds.schemas import Task
from trustds.artifacts.registry import Registry, digest
from trustds.data_science.ingestion import ingest, profile
from trustds.orchestration.graph import Workflow
from trustds.scar.engine import recover


class Application:
    def __init__(self, settings=None, recover_on_start=True):
        self.settings = (settings or Settings()).prepare()
        self.registry = Registry(self.settings.storage_root)
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="trustds")
        self.lock = threading.RLock()
        if recover_on_start:
            from trustds.services.processes import recover_interrupted

            recover_interrupted(self)

    def upload(self, content, filename):
        key, df = ingest(content, filename, self.settings)
        self.registry.put(
            "dataset",
            dict(
                name=filename,
                rows=len(df),
                columns=list(df),
                version=1,
                profile=profile(df),
                content_hash=hashlib.sha256(
                    (
                        self.settings.storage_root / "datasets" / f"{key}.json"
                    ).read_bytes()
                ).hexdigest(),
            ),
            key,
        )
        return key

    def dataframe(self, key):
        record = self.registry.get(key, "dataset")
        path = self.settings.storage_root / "datasets" / f"{key}.json"
        if hashlib.sha256(path.read_bytes()).hexdigest() != record["content_hash"]:
            raise ValueError("Original dataset integrity check failed")
        # Identifier lookup precedes file access. Uploaded paths are never trusted.
        return pd.read_json(
            self.settings.storage_root / "datasets" / f"{key}.json", orient="table"
        )

    def create_run(self, task, background=False):
        df = self.dataframe(task.dataset_id)
        if task.target and task.target not in df:
            raise ValueError("Unknown target column")
        key = self.registry.put(
            "run", dict(task=task.model_dump(), status="queued", created=time.time())
        )
        if background:
            self.pool.submit(self.execute, key)
        else:
            self.execute(key)
        return key

    def workflow(self, key):
        run = self.registry.get(key, "run")
        task = Task.model_validate(run["task"])
        return Workflow(
            self.registry, self.settings, key, self.dataframe(task.dataset_id), task
        )

    def execute(self, key):
        if not self.settings.isolated_workers:
            return self._execute_local(key)
        from trustds.services.processes import supervise

        with self.lock:
            return supervise(self, key, "execute")

    def _execute_local(self, key):
        with self.lock:
            record = self.registry.get(key, "run")
            if record.get("cancel_requested"):
                record["status"] = "cancelled"
                self.registry.put("run", record, key)
                return
            record.update(status="running", cancel_requested=False)
            self.registry.put("run", record, key)
            try:
                result = self.workflow(key).run()
                record.update(result)
            except Exception as e:
                record.update(
                    status="human_review",
                    error=type(e).__name__
                    + ": "
                    + (
                        str(e)
                        if isinstance(e, ValueError)
                        else "Execution failed; inspect local diagnostics"
                    ),
                )
                self.registry.log(
                    key,
                    "error",
                    dict(
                        error_type=type(e).__name__,
                        message="Workflow failed",
                        recovery_status="human_review",
                    ),
                )
            self.registry.put("run", record, key)

    def repair(self, key, policy="scar", **kwargs):
        if not self.settings.isolated_workers:
            return self._repair_local(key, policy, **kwargs)
        from trustds.services.processes import supervise

        with self.lock:
            record = supervise(self, key, "repair", dict(policy=policy, **kwargs))
        return record.get(
            "last_recovery",
            dict(
                status=record["status"],
                affected=[],
                preserved=[],
                attempts=0,
                operations=0,
                seconds=0.0,
            ),
        )

    def _repair_local(self, key, policy="scar", **kwargs):
        with self.lock:
            run = self.registry.get(key, "run")
            run["status"] = "recovering"
            self.registry.put("run", run, key)
            try:
                result = recover(self.workflow(key), policy, **kwargs)
            except Exception as exc:
                run.update(
                    status="human_review",
                    error="Recovery failed: " + type(exc).__name__,
                )
                self.registry.put("run", run, key)
                self.registry.log(
                    key,
                    "error",
                    dict(
                        error_type=type(exc).__name__,
                        message="Recovery could not establish valid evidence",
                        recovery_status="human_review",
                    ),
                )
                return dict(
                    status="human_review",
                    affected=[],
                    preserved=[],
                    attempts=0,
                    operations=0,
                    seconds=0.0,
                )
            latest = self.registry.latest(key)
            if result["status"] == "no_failure":
                result["status"] = (
                    "verified"
                    if len(latest) == len(self.workflow(key).operations)
                    and all(a["validation_status"] == "valid" for a in latest.values())
                    else "human_review"
                )
            run["status"] = result["status"]
            self.registry.put("run", run, key)
            return result

    def report(self, key, format="markdown"):
        if self.registry.get(key, "run")["status"] != "verified":
            raise ValueError("Report blocked: run is not verified")
        with self.lock:
            return self._report_local(key, format)

    def _report_local(self, key, format="markdown"):
        run = self.registry.get(key, "run")
        w = self.workflow(key)
        checks = w.verify_all()
        latest = self.registry.latest(key)
        if (
            run["status"] != "verified"
            or len(latest) != len(w.operations)
            or any(c["status"] not in ("PASS", "NOT_APPLICABLE") for c in checks)
        ):
            raise ValueError("Report blocked: evidence is incomplete or unverified")
        claims = [
            dict(artifact_id=a["artifact_id"], version=a["version"], **a["payload"])
            for n, a in latest.items()
            if n.startswith("claim:")
        ]
        data = dict(
            run_id=key,
            objective=run["task"]["request"],
            status="verified",
            claims=claims,
            limitations=latest["report"]["payload"]["limitations"],
            recoveries=self.registry.logs(key, "recovery"),
        )
        if "grouped" in latest:
            data["grouped"] = {
                "artifact_id": latest["grouped"]["artifact_id"],
                "version": latest["grouped"]["version"],
                **latest["grouped"]["payload"],
            }
        if format == "json":
            return data
        if format == "csv":
            return pd.DataFrame(claims).to_csv(index=False)
        md = (
            "# TrustDS AI — Verified analysis\n\n"
            + data["objective"]
            + "\n\n"
            + "\n".join(
                f"- {c['text']} {c['unit']} (evidence `{c['source']}`, version {c['source_version']})"
                for c in claims
            )
            + "\n\n## Limitations\n\n"
            + "\n".join("- " + x for x in data["limitations"])
        )
        if "grouped" in data:
            grouped = data["grouped"]
            md += (
                "\n\n## Grouped "
                + grouped["aggregation"]
                + " of "
                + grouped["column"]
                + "\n\nEvidence `"
                + grouped["artifact_id"]
                + "`, version "
                + str(grouped["version"])
                + "\n\n"
            )
            for row in grouped["groups"]:
                md += f"- {row['group']}: {row['value']} (non-missing n={row['n']})\n"
        if format == "html":
            return (
                '<!doctype html><meta charset="utf-8"><title>TrustDS report</title><pre>'
                + html.escape(md)
                + "</pre>"
            )
        return md
