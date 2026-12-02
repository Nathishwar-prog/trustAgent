"""Allowlisted producers. Each output records actual consumed artifact versions."""

from dataclasses import dataclass, field
from typing import Callable
import json
import hashlib
import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from trustds.data_science.ingestion import frame_payload, from_payload, profile
from trustds.data_science.statistics import describe, hypothesis
from trustds.data_science import ml
from trustds.data_science.transformations import prepare, aggregate


@dataclass
class Operation:
    name: str
    agent: str
    inputs: list[str]
    compute: Callable
    columns: list[str] = field(default_factory=list)
    scope: str = "all"


def build_operations(df, task, settings, run_id):
    ops = {}

    def add(name, agent, inputs, fn, columns=None):
        ops[name] = Operation(name, agent, inputs, fn, columns or [])

    add("raw", "data_engineer", [], lambda _: frame_payload(df))
    data_key = "prepared" if task.transformations is not None else "raw"
    if task.transformations is not None:
        add(
            "prepared",
            "data_engineer",
            ["raw"],
            lambda p: prepare(from_payload(p["raw"]["payload"]), task.transformations),
        )
    analytical_df = (
        from_payload(prepare(df, task.transformations))
        if task.transformations is not None
        else df
    )
    add(
        "profile",
        "data_engineer",
        [data_key],
        lambda p: profile(from_payload(p[data_key]["payload"])),
    )
    for c in analytical_df.select_dtypes(include="number"):

        def clean(p, c=c):
            raw = from_payload(p[data_key]["payload"])
            s = raw[c]
            median = float(s.median()) if s.notna().any() else 0.0
            return dict(
                column=c,
                values=s.fillna(median).astype(float).tolist(),
                rows=list(raw.index),
                changed_rows=list(map(int, raw.index[s.isna()])),
                method="median",
                fill_value=median,
                rationale="Descriptive demonstration imputation only; ML uses train-only pipeline",
            )

        add("column:" + c, "data_engineer", [data_key], clean, [c])
        add(
            "stat:" + c,
            "statistical_analyst",
            ["column:" + c],
            lambda p, c=c: describe(p["column:" + c]["payload"]["values"]),
            [c],
        )
    column_inputs = [name for name in ops if name.startswith("column:")]

    def cleaned(p):
        frame = from_payload(p[data_key]["payload"])
        for name in column_inputs:
            frame[name[7:]] = p[name]["payload"]["values"]
        return {
            **frame_payload(frame),
            "changed_columns": [
                n[7:] for n in column_inputs if p[n]["payload"]["changed_rows"]
            ],
            "source_rows": p[data_key]["payload"].get(
                "source_rows", p[data_key]["payload"]["index"]
            ),
        }

    add("cleaned", "data_engineer", [data_key] + column_inputs, cleaned)
    if {"quantity", "unit_price"} <= set(analytical_df):

        def revenue(p):
            q = p["column:quantity"]["payload"]["values"]
            prices = p["column:unit_price"]["payload"]["values"]
            values = (np.asarray(q) * prices).tolist()
            return dict(
                value=float(sum(values)),
                values=values,
                unit="currency",
                formula="quantity * unit_price",
            )

        add(
            "revenue",
            "statistical_analyst",
            ["column:quantity", "column:unit_price"],
            revenue,
            ["quantity", "unit_price"],
        )
    if "customer_id" in analytical_df:
        add(
            "customers",
            "statistical_analyst",
            [data_key],
            lambda p: dict(
                value=int(
                    from_payload(p[data_key]["payload"])["customer_id"].nunique()
                ),
                unit="customers",
            ),
            ["customer_id"],
        )
    if task.group_by:
        add(
            "grouped",
            "statistical_analyst",
            [data_key],
            lambda p: aggregate(
                from_payload(p[data_key]["payload"]),
                task.group_by,
                task.aggregate_column,
                task.aggregation,
            ),
            [task.group_by, task.aggregate_column],
        )
    if task.task_type == "statistical":
        add(
            "hypothesis",
            "statistical_analyst",
            [data_key],
            lambda p: hypothesis(
                from_payload(p[data_key]["payload"]), task.statistic, task.columns
            ),
            task.columns,
        )
    if task.task_type in ("classification", "regression"):
        add(
            "split",
            "ml_engineer",
            [data_key],
            lambda p: ml.split_data(from_payload(p[data_key]["payload"]), task),
        )

        def model(p):
            fitted, meta = ml.fit(
                from_payload(p[data_key]["payload"]), task, p["split"]["payload"]
            )
            import uuid

            filename = uuid.uuid4().hex + ".joblib"
            path = settings.storage_root / "models" / filename
            joblib.dump(fitted, path)
            meta["file"] = filename
            meta["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            return meta

        add("model", "ml_engineer", [data_key, "split"], model)

        def load(p):
            meta = p["model"]["payload"]
            path = settings.storage_root / "models" / meta["file"]
            if (
                path.parent.resolve() != (settings.storage_root / "models").resolve()
                or hashlib.sha256(path.read_bytes()).hexdigest() != meta["sha256"]
            ):
                raise ValueError("Untrusted model artifact")
            return joblib.load(
                path
            )  # Only application-generated, hash-checked models; no import endpoint.

        add(
            "predictions",
            "ml_engineer",
            [data_key, "split", "model"],
            lambda p: ml.predict(
                load(p),
                from_payload(p[data_key]["payload"]),
                p["split"]["payload"],
                p["model"]["artifact_id"],
            ),
        )
        add(
            "metrics",
            "ml_engineer",
            ["predictions"],
            lambda p: ml.evaluate(p["predictions"]["payload"], task.task_type),
        )
        add(
            "explanation",
            "explainability",
            [data_key, "split", "model"],
            lambda p: ml.explain(
                load(p),
                from_payload(p[data_key]["payload"]),
                p["split"]["payload"],
                p["model"]["artifact_id"],
            ),
        )
    sources = [
        n
        for n in ops
        if n.startswith("stat:")
        or n in ("revenue", "customers", "metrics", "hypothesis", "grouped")
    ]
    for source in sources:

        def chart(p, s=source):
            payload = p[s]["payload"]
            value = payload.get(
                "value",
                payload.get(
                    "mean",
                    payload.get(
                        "accuracy", payload.get("rmse", payload.get("statistic"))
                    ),
                ),
            )
            fig = go.Figure(go.Bar(x=[s], y=[value]))
            fig.update_layout(
                xaxis_title="Verified source",
                yaxis_title=payload.get("unit", "value"),
                title=s,
            )
            return dict(
                source=p[s]["artifact_id"],
                value=value,
                label=s,
                unit=payload.get("unit", "value"),
                figure=json.loads(fig.to_json()),
            )

        add("chart:" + source, "visualization", [source], chart)

        def claim(p, s=source):
            payload = p[s]["payload"]
            value = payload.get(
                "value",
                payload.get(
                    "mean",
                    payload.get(
                        "accuracy", payload.get("rmse", payload.get("statistic"))
                    ),
                ),
            )
            return dict(
                source=p[s]["artifact_id"],
                source_version=p[s]["version"],
                value=value,
                unit=payload.get("unit", "value"),
                text=f"{s}: {value}",
                causal=False,
            )

        add("claim:" + source, "reporter", [source], claim)
    claims = [n for n in ops if n.startswith("claim:")]
    add(
        "report",
        "reporter",
        claims,
        lambda p: dict(
            objective=task.request,
            claims=[p[n]["artifact_id"] for n in claims],
            limitations=[
                "Observational analysis does not establish causation.",
                "Validation covers implemented contracts, not every analytical error.",
                "Descriptive median imputation changes distribution; original data retained.",
            ],
        ),
    )
    return ops
