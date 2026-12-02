"""Independent deterministic checks. Unknown evidence never counts as PASS."""

import math
import statistics
import numpy as np
from trustds.schemas import Check
from trustds.artifacts.registry import digest
from trustds.data_science.ingestion import from_payload, frame_payload


def validate(artifact, latest, task, original):
    aid = artifact["artifact_id"]
    name = artifact["name"]
    p = artifact["payload"]
    checks = []

    def check(cid, ok, expected, observed, category="integrity"):
        checks.append(
            Check(
                contract_id=cid,
                artifact_id=aid,
                status="PASS" if ok else "FAIL",
                expected=expected,
                observed=observed,
                category=category,
                evidence={"inputs": artifact["input_artifact_ids"]},
                repair={
                    "model": "refit_pipeline",
                    "split": "reconstruct_split",
                    "metrics": "recalculate_metrics",
                    "explanation": "regenerate_explanation",
                }.get(name, "recompute"),
            ).model_dump()
        )

    def source(n):
        return latest[n]["payload"]

    try:
        check(
            "content_hash",
            digest(p) == artifact["content_hash"],
            artifact["content_hash"],
            digest(p),
        )
        by_id = {a["artifact_id"]: a for a in latest.values()}
        deps = [by_id.get(i) for i in artifact["input_artifact_ids"]]
        check(
            "current_valid_dependencies",
            all(d and d["validation_status"] == "valid" for d in deps),
            "all current and valid",
            [d["validation_status"] if d else "superseded/missing" for d in deps],
        )
        if name == "raw":
            frame = from_payload(p)
            check(
                "raw_preservation",
                digest(p) == digest(frame_payload(original)),
                "immutable original",
                {"rows": len(frame)},
                "data_quality",
            )
            check(
                "finite_nonempty",
                len(frame) > 0
                and not np.isinf(
                    frame.select_dtypes(include="number").to_numpy()
                ).any(),
                "nonempty finite numeric data",
                len(frame),
                "data_quality",
            )
        elif name == "profile":
            raw = from_payload(source("raw"))
            check(
                "profile_counts",
                p["rows"] == len(raw)
                and all(
                    p["columns"][c]["missing"] == int(raw[c].isna().sum()) for c in raw
                ),
                "independent missing and row counts",
                p["rows"],
                "data_quality",
            )
        elif name.startswith("column:"):
            c = name[7:]
            raw = from_payload(source("raw"))
            series = raw[c]
            present = series.dropna().tolist()
            median = statistics.median(present) if present else 0.0
            expected = [median if v != v or v is None else float(v) for v in series]
            check(
                "imputation",
                np.allclose(p["values"], expected, equal_nan=False),
                expected[:5],
                p["values"][:5],
                "preprocessing",
            )
            check(
                "row_alignment",
                p["rows"] == list(raw.index) and len(p["values"]) == len(raw),
                list(raw.index),
                p["rows"],
                "preprocessing",
            )
            check(
                "transformation_log",
                p["changed_rows"] == list(map(int, raw.index[series.isna()]))
                and p["method"] == "median",
                "logged missing rows",
                p["changed_rows"],
                "preprocessing",
            )
        elif name.startswith("stat:"):
            values = source("column:" + name[5:])["values"]
            n = len(values)
            expected = math.fsum(values) / n if n else None
            check("sample_denominator", p["n"] == n, n, p["n"], "statistical")
            check(
                "independent_mean",
                (
                    p["mean"] is None
                    if expected is None
                    else math.isclose(p["mean"], expected, rel_tol=1e-8, abs_tol=1e-8)
                ),
                expected,
                p["mean"],
                "statistical",
            )
            check(
                "independent_total",
                math.isclose(p["total"], math.fsum(values), rel_tol=1e-8, abs_tol=1e-8),
                math.fsum(values),
                p["total"],
                "statistical",
            )
            check(
                "confidence_bounds",
                p["ci"] is None or p["ci"][0] <= p["mean"] <= p["ci"][1],
                "ordered interval around mean",
                p["ci"],
                "statistical",
            )
        elif name == "revenue":
            values = [
                float(q) * float(price)
                for q, price in zip(
                    source("column:quantity")["values"],
                    source("column:unit_price")["values"],
                    strict=True,
                )
            ]
            expected = math.fsum(values)
            check(
                "revenue_product",
                math.isclose(p["value"], expected, rel_tol=1e-9)
                and np.allclose(values, p["values"]),
                expected,
                p["value"],
                "statistical",
            )
        elif name == "customers":
            expected = len(set(from_payload(source("raw"))["customer_id"].dropna()))
            check(
                "customer_count",
                p["value"] == expected,
                expected,
                p["value"],
                "statistical",
            )
        elif name == "hypothesis":
            check(
                "test_bounds",
                0 <= p["p_value"] <= 1 and math.isfinite(p["statistic"]),
                "finite statistic and p in [0,1]",
                p["p_value"],
                "statistical",
            )
            check(
                "test_method",
                p["method"] == task.statistic and p["columns"] == task.columns,
                "requested test and columns",
                p["method"],
                "statistical",
            )
        elif name == "split":
            train, test = set(p["train"]), set(p["test"])
            raw = from_payload(source("raw"))
            check(
                "disjoint_split",
                not train & test and train | test == set(range(len(raw))),
                "disjoint exhaustive row IDs",
                list(train & test),
                "machine_learning",
            )
            check(
                "feature_leakage",
                task.target not in p["features"]
                and not set(task.forbidden_features) & set(p["features"]),
                "target and forbidden features excluded",
                p["features"],
                "machine_learning",
            )
            check(
                "seed", p["seed"] == task.seed, task.seed, p["seed"], "machine_learning"
            )
            if task.split == "group":
                check(
                    "group_split",
                    not set(raw.iloc[p["train"]][task.split_column])
                    & set(raw.iloc[p["test"]][task.split_column]),
                    "disjoint groups",
                    task.split_column,
                    "machine_learning",
                )
            if task.split == "time":
                check(
                    "time_split",
                    raw.iloc[p["train"]][task.split_column].max()
                    < raw.iloc[p["test"]][task.split_column].min(),
                    "train before test",
                    task.split_column,
                    "machine_learning",
                )
        elif name == "model":
            split = source("split")
            check(
                "train_only_fit",
                p["fit_rows"] == split["train"]
                and p["selection_rows"] == split["train"],
                "training rows only",
                p["fit_rows"],
                "machine_learning",
            )
            check(
                "model_features",
                p["features"] == split["features"] and task.target not in p["features"],
                split["features"],
                p["features"],
                "machine_learning",
            )
        elif name == "predictions":
            split = source("split")
            raw = from_payload(source("raw"))
            check(
                "prediction_alignment",
                p["rows"] == split["test"]
                and p["actual"] == raw.iloc[split["test"]][task.target].tolist()
                and len(p["predicted"]) == len(p["rows"]),
                "aligned held-out rows",
                p["rows"],
                "machine_learning",
            )
            check(
                "prediction_model",
                p["model_id"] == latest["model"]["artifact_id"],
                latest["model"]["artifact_id"],
                p["model_id"],
                "machine_learning",
            )
        elif name == "metrics":
            pred = source("predictions")
            a = np.asarray(pred["actual"])
            b = np.asarray(pred["predicted"])
            if task.task_type == "classification":
                expected = float(np.mean(a == b))
                observed = p["accuracy"]
            else:
                expected = float(
                    np.sqrt(np.mean((a.astype(float) - b.astype(float)) ** 2))
                )
                observed = p["rmse"]
            check(
                "independent_metric",
                math.isclose(observed, expected, rel_tol=1e-8, abs_tol=1e-8),
                expected,
                observed,
                "machine_learning",
            )
        elif name == "explanation":
            check(
                "explanation_model",
                p["model_id"] == latest["model"]["artifact_id"],
                latest["model"]["artifact_id"],
                p["model_id"],
                "explainability",
            )
            vals = np.asarray(p["local_values"])
            base = np.asarray(p["base_values"])
            pred = np.asarray(p["predictions"])
            check(
                "shap_additivity",
                np.allclose(base + vals.sum(axis=1), pred, atol=1e-5),
                "base + contributions = prediction",
                "checked sampled predictions",
                "explainability",
            )
        elif name.startswith(("chart:", "claim:")):
            parent = latest[name.split(":", 1)[1]]
            payload = parent["payload"]
            expected = payload.get(
                "value",
                payload.get(
                    "mean",
                    payload.get(
                        "accuracy", payload.get("rmse", payload.get("statistic"))
                    ),
                ),
            )
            check(
                "evidence_value",
                p["source"] == parent["artifact_id"] and p["value"] == expected,
                expected,
                p["value"],
                "report_claims" if name.startswith("claim:") else "visualization",
            )
            check(
                "evidence_units",
                p["unit"] == payload.get("unit", "value"),
                payload.get("unit", "value"),
                p["unit"],
                "report_claims",
            )
            if name.startswith("claim:"):
                check(
                    "claim_scope",
                    not p["causal"]
                    and p["source_version"] == parent["version"]
                    and p["text"] == f"{name[6:]}: {expected}",
                    "current numerical evidence; no causal assertion",
                    p["text"],
                    "report_claims",
                )
            else:
                ys = p["figure"]["data"][0]["y"]
                check(
                    "chart_values",
                    ys == [expected] and p["label"] == name[6:],
                    [expected],
                    ys,
                    "visualization",
                )
        elif name == "report":
            check(
                "report_evidence",
                set(p["claims"])
                == {
                    a["artifact_id"]
                    for n, a in latest.items()
                    if n.startswith("claim:") and a["validation_status"] == "valid"
                },
                "all current verified claims",
                p["claims"],
                "report_claims",
            )
        else:
            checks.append(
                Check(
                    contract_id="supported_contract",
                    artifact_id=aid,
                    status="UNKNOWN",
                    expected="registered validator",
                    observed=name,
                ).model_dump()
            )
    except Exception as exc:
        checks.append(
            Check(
                contract_id="validator_execution",
                artifact_id=aid,
                status="ERROR",
                observed=type(exc).__name__,
                expected="successful independent validation",
            ).model_dump()
        )
    return checks
