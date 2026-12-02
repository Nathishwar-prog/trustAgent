"""Controlled immutable fault versions. Never modify a raw uploaded dataset."""

from copy import deepcopy
import networkx as nx
from trustds.scar.engine import operation_graph

FAULTS = [
    "revenue",
    "denominator",
    "chart",
    "claim",
    "leakage",
    "metric",
    "missing",
    "alignment",
    "target_leakage",
    "explanation",
]


def inject(app, run_id, fault):
    if fault not in FAULTS:
        raise ValueError("Unknown fault")
    with app.lock:
        latest = app.registry.latest(run_id)
        numeric = next((n for n in latest if n.startswith("stat:")), None)
        mapping = {
            "revenue": "revenue",
            "denominator": numeric,
            "chart": "chart:revenue",
            "claim": "claim:revenue",
            "leakage": "model",
            "metric": "metrics",
            "missing": "column:quantity",
            "alignment": "column:quantity",
            "target_leakage": "split",
            "explanation": "explanation",
        }
        name = mapping[fault]
        if name not in latest:
            raise ValueError("This fault requires a retail or supervised workflow")
        a = latest[name]
        p = deepcopy(a["payload"])
        if fault == "revenue":
            p["value"] += 100.0
        elif fault == "denominator":
            p["n"] += 10
            p["mean"] *= 0.5
        elif fault == "chart":
            p["value"] += 1
            p["figure"]["data"][0]["y"] = [p["value"]]
        elif fault == "claim":
            p["value"] += 1
            p["text"] = "Unsupported causal claim"
            p["causal"] = True
        elif fault == "leakage":
            import hashlib
            import uuid
            import joblib
            from sklearn.base import clone
            from trustds.data_science.ml import pipeline_evidence
            from trustds.data_science.ingestion import from_payload

            data = (
                from_payload(latest["prepared"]["payload"])
                if "prepared" in latest
                else app.dataframe(app.registry.get(run_id)["task"]["dataset_id"])
            )
            path = app.settings.storage_root / "models" / p["file"]
            if (
                path.parent.resolve()
                != (app.settings.storage_root / "models").resolve()
                or hashlib.sha256(path.read_bytes()).hexdigest() != p["sha256"]
            ):
                raise ValueError("Untrusted model")
            leaked = clone(joblib.load(path)).fit(
                data[p["features"]], data[p["target"]]
            )
            filename = uuid.uuid4().hex + ".joblib"
            new_path = app.settings.storage_root / "models" / filename
            joblib.dump(leaked, new_path)
            p.update(
                file=filename,
                sha256=hashlib.sha256(new_path.read_bytes()).hexdigest(),
                fit_rows=list(range(len(data))),
                pipeline_state=pipeline_evidence(leaked),
            )
        elif fault == "metric":
            p["accuracy" if "accuracy" in p else "rmse"] += 0.2
        elif fault == "missing":
            p["values"][0] = None
        elif fault == "alignment":
            p["rows"] = p["rows"][::-1]
        elif fault == "target_leakage":
            p["features"].append(p["target"])
        elif fault == "explanation":
            p["model_id"] = "stale-model-version"
        new = app.registry.register(
            run_id,
            name,
            p,
            a["input_artifact_ids"],
            a["producer_agent"],
            a["operation_parameters"],
            a["input_columns"],
            a["row_dependency_scope"],
        )
        app.registry.status(new["artifact_id"], "pending")
        graph = operation_graph(app.workflow(run_id).operations)
        for child in nx.descendants(graph, name):
            if child in latest:
                app.registry.status(latest[child]["artifact_id"], "stale")
        run = app.registry.get(run_id)
        run["status"] = "pending_verification"
        app.registry.put("run", run, run_id)
        # Injection labels are deliberately excluded from diagnostic records consumed by SCAR.
        return name
