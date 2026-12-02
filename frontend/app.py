"""Streamlit client: all data operations use the local FastAPI service."""

import json
import os
import secrets
from dotenv import load_dotenv

load_dotenv()
import httpx
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="TrustDS AI", page_icon="◈", layout="wide")
st.markdown(
    """<style>.block-container{padding-top:2rem;max-width:1400px}h1{letter-spacing:-.04em}div[data-testid="stMetric"]{border:1px solid #64748b55;border-radius:12px;padding:16px} .hero{padding:24px;border-left:4px solid #14b8a6;background:#14b8a611;border-radius:8px;margin-bottom:24px}</style>""",
    unsafe_allow_html=True,
)
AUTH_TOKEN = os.getenv("API_AUTH_TOKEN", "")
if AUTH_TOKEN and not st.session_state.get("authenticated"):
    st.title("TrustDS AI access")
    supplied = st.text_input("Access token", type="password")
    if st.button("Sign in"):
        if secrets.compare_digest(supplied.encode(), AUTH_TOKEN.encode()):
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Invalid access token")
    st.stop()
BASE = os.getenv("API_URL", "http://127.0.0.1:8008")


def api(path, method="GET", **kw):
    try:
        with httpx.Client(timeout=45) as client:
            r = client.request(
                method,
                BASE + path,
                headers={"Authorization": "Bearer " + AUTH_TOKEN} if AUTH_TOKEN else {},
                **kw,
            )
        if r.is_error:
            st.error(r.json().get("detail", "Request failed"))
            return None
        return (
            r.json()
            if "application/json" in r.headers.get("content-type", "")
            else r.text
        )
    except httpx.HTTPError:
        st.error("Backend unavailable. Start FastAPI on port 8008.")
        return None


st.sidebar.title("◈ TrustDS AI")
st.sidebar.caption("Analyze. Verify. Recover. Explain.")
pages = [
    "Overview",
    "Datasets",
    "Analysis workspace",
    "Explore data",
    "Machine learning",
    "Verification",
    "Recovery",
    "Dependency graph",
    "Explainability",
    "Verified report",
    "Research",
]
page = st.sidebar.radio("Workspace", pages)
st.sidebar.divider()
st.sidebar.caption("Local research prototype · offline by default")
if st.sidebar.button("Refresh results"):
    st.rerun()
datasets = api("/api/datasets") or []
runs = api("/api/runs") or []
st.title(page)
if page == "Overview":
    st.markdown(
        '<div class="hero"><h2>Evidence before confidence.</h2><p>A data science workspace that checks its results, repairs affected computations, and shows the evidence behind every reported finding.</p></div>',
        unsafe_allow_html=True,
    )
    cols = st.columns(4)
    for c, label, value in zip(
        cols,
        ["Datasets", "Analysis runs", "Verified", "Needs review"],
        [
            len(datasets),
            len(runs),
            sum(r["status"] == "verified" for r in runs),
            sum(r["status"] == "human_review" for r in runs),
        ],
    ):
        c.metric(label, value)
    st.subheader("Recent activity")
    if runs:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "run": r["id"],
                        "objective": r["task"]["request"],
                        "status": r["status"],
                    }
                    for r in runs
                ]
            ),
            width="stretch",
            hide_index=True,
        )
    else:
        st.info("Upload the included retail.csv in Datasets, then create an analysis.")
    st.caption(
        "Verification means implemented contracts passed. It is not a guarantee against all analytical errors."
    )
elif page == "Datasets":
    file = st.file_uploader("Add a tabular dataset", type=["csv", "xlsx"])
    if file and st.button("Import dataset", type="primary"):
        result = api(
            "/api/datasets/upload", "POST", files={"file": (file.name, file.getvalue())}
        )
        if result:
            st.success("Dataset imported.")
            st.rerun()
    if datasets:
        d = st.selectbox(
            "Dataset", datasets, format_func=lambda d: d["name"] + " · " + d["id"][:8]
        )
        detail = api("/api/datasets/" + d["id"])
        if detail:
            st.dataframe(pd.DataFrame(detail["preview"]), width="stretch")
            st.json(detail["profile"], expanded=False)
            st.caption(
                "Raw version 1 is immutable. Transformations are recorded as separate run artifacts."
            )
            data = api("/api/datasets/" + d["id"] + "/download")
            if data:
                st.download_button("Download dataset", data, "dataset.csv", "text/csv")
elif page == "Analysis workspace":
    if not datasets:
        st.info("Import a dataset first.")
        st.stop()
    d = st.selectbox("Dataset", datasets, format_func=lambda d: d["name"])
    with st.expander("Plan from a natural-language request"):
        goal = st.text_area("What would you like to investigate?", key="planning_goal")
        if st.button("Resolve analytical task"):
            proposed = api(
                "/api/planning", "POST", json={"dataset_id": d["id"], "request": goal}
            )
            st.session_state["proposed_task"] = proposed
        proposed = st.session_state.get("proposed_task")
        if proposed:
            for question in proposed.get("clarification", []):
                st.info(question)
            if proposed.get("task"):
                st.json(proposed["task"], expanded=False)
                if st.button("Start proposed task"):
                    result = api("/api/analysis", "POST", json=proposed["task"])
                    if result:
                        st.success("Analysis queued: " + result["run_id"])
    with st.form("analysis"):
        request = st.text_area(
            "Analytical objective", "Describe the dataset and verify the findings"
        )
        task = st.selectbox(
            "Task type", ["descriptive", "classification", "regression", "statistical"]
        )
        target = st.selectbox("Target (supervised tasks)", [None] + d["columns"])
        features = st.multiselect(
            "Features (empty uses permitted columns)", d["columns"]
        )
        forbidden = st.multiselect("Forbidden / post-outcome features", d["columns"])
        split = st.selectbox("Split strategy", ["random", "group", "time"])
        split_column = st.selectbox("Group or time column", [None] + d["columns"])
        test = st.selectbox(
            "Statistical test",
            [
                "pearson",
                "spearman",
                "independent_t",
                "paired_t",
                "mannwhitney",
                "chi_square",
                "anova",
                "kruskal",
            ],
        )
        columns = st.multiselect("Statistical columns", d["columns"])
        st.caption(
            "Offline mode executes explicit settings. Optional external providers receive the objective and plan metadata; no dataset rows."
        )
        group_by = st.selectbox("Optional group column", [None] + d["columns"])
        aggregate_column = st.selectbox(
            "Optional aggregation column", [None] + d["columns"]
        )
        aggregation = st.selectbox("Group aggregation", ["mean", "sum", "count"])
        transformations_text = st.text_area(
            "Optional approved transformations (JSON)",
            value="null",
            help='Example: {"numeric_columns":["quantity"],"invalid_numeric":"missing","filters":[{"column":"quantity","operator":"gt","value":0}]}',
        )
        contract_text = st.text_area(
            "Optional dataset contract (JSON)",
            value='{"columns": [], "allow_duplicate_rows": true, "minimum_rows": 1}',
            help="Column rules support kind, nullable, minimum, maximum, categories and unique.",
        )
        submit = st.form_submit_button("Start analysis", type="primary")
    if submit:
        try:
            dataset_contract = json.loads(contract_text)
            transformations = json.loads(transformations_text)
        except ValueError:
            st.error("Dataset contract must be valid JSON.")
            st.stop()
        result = api(
            "/api/analysis",
            "POST",
            json=dict(
                transformations=transformations,
                group_by=group_by,
                aggregate_column=aggregate_column,
                aggregation=aggregation,
                dataset_contract=dataset_contract,
                dataset_id=d["id"],
                request=request,
                task_type=task,
                target=target if task in ["classification", "regression"] else None,
                features=features or None,
                forbidden_features=forbidden,
                split=split,
                split_column=split_column,
                statistic=test if task == "statistical" else None,
                columns=columns,
            ),
        )
        if result:
            st.session_state["run_id"] = result["run_id"]
            st.success("Analysis queued. Refresh to see progress.")
    for r in runs[-5:]:
        with st.expander(r["id"][:8] + " · " + r["status"]):
            st.json(r)
            if r["status"] in ["running", "queued"] and st.button(
                "Cancel", key=r["id"]
            ):
                api("/api/runs/" + r["id"] + "/cancel", "POST")
            if r["status"] == "human_review" and st.button(
                "Resume and revalidate", key="resume" + r["id"]
            ):
                api("/api/runs/" + r["id"] + "/resume", "POST")
elif page == "Explore data":
    if not datasets:
        st.info("Import a dataset first.")
        st.stop()
    d = st.selectbox("Dataset", datasets, format_func=lambda d: d["name"])
    csv = api("/api/datasets/" + d["id"] + "/download")
    if csv:
        import io

        df = pd.read_csv(io.StringIO(csv))
        st.dataframe(df.describe(include="all").astype(str), width="stretch")
        numeric = list(df.select_dtypes(include="number"))
        column = st.selectbox("Column", list(df))
        kind = st.selectbox(
            "Chart",
            [
                "Histogram",
                "Bar",
                "Box",
                "Scatter",
                "Line",
                "Missing values",
                "Correlation",
            ],
        )
        if kind in ["Scatter", "Line"]:
            y = st.selectbox("Y column", numeric)
        if kind == "Histogram":
            fig = px.histogram(df, x=column)
        elif kind == "Bar":
            fig = px.bar(df[column].value_counts().reset_index(), x=column, y="count")
        elif kind == "Box":
            fig = px.box(df, y=column)
        elif kind == "Scatter":
            fig = px.scatter(df, x=column, y=y)
        elif kind == "Line":
            fig = px.line(df, x=column, y=y)
        elif kind == "Missing values":
            fig = px.bar(
                x=list(df),
                y=df.isna().sum(),
                labels={"x": "Column", "y": "Missing rows"},
            )
        else:
            fig = px.imshow(
                df[numeric].corr(), color_continuous_scale="RdBu", zmin=-1, zmax=1
            )
        st.plotly_chart(fig, width="stretch")
        st.caption(
            "Exploratory view of raw data; not a contract-verified report artifact."
        )
elif page == "Research":
    results = api("/api/benchmarks/results") or []
    st.write(
        "TrustDS-FaultBench compares measured execution policies under the same data and fault conditions."
    )
    if not results:
        st.info(
            "Run python -m benchmarks.experiment_runner to populate measured results."
        )
    for result in results:
        st.json(result, expanded=False)
        st.download_button(
            "Download experiment JSON",
            json.dumps(result, indent=2),
            "experiment.json",
            key=result["id"],
        )
else:
    if not runs:
        st.info("Create an analysis first.")
        st.stop()
    run = st.selectbox(
        "Analysis run", runs, format_func=lambda r: r["id"][:8] + " · " + r["status"]
    )
    key = run["id"]
    artifacts = api("/api/runs/" + key + "/artifacts") or []
    arts = {a["name"]: a for a in artifacts}
    st.caption("Run status: " + run["status"])
    if page == "Machine learning":
        for name in ["split", "model", "metrics", "predictions"]:
            if name in arts:
                st.subheader(name.title())
                st.json(arts[name]["payload"], expanded=name == "metrics")
        if "model" in arts:
            st.plotly_chart(
                px.bar(
                    x=list(arts["model"]["payload"]["comparison"]),
                    y=list(arts["model"]["payload"]["comparison"].values()),
                    labels={"x": "Model", "y": "Training CV score"},
                ),
                width="stretch",
            )
        if "metrics" in arts:
            st.download_button(
                "Download metrics",
                json.dumps(arts["metrics"]["payload"], indent=2),
                "metrics.json",
            )
        else:
            st.info("This run has no supervised model.")
    elif page == "Verification":
        checks = api("/api/runs/" + key + "/contracts") or []
        st.caption(
            "Includes historical validation attempts. Artifact IDs distinguish old and current results."
        )
        if checks:
            st.dataframe(
                pd.DataFrame(checks)
                .drop(columns=["evidence"], errors="ignore")
                .astype(str),
                width="stretch",
                hide_index=True,
            )
    elif page == "Recovery":
        st.warning(
            "Controlled demonstration: creates a faulty artifact version, never edits the uploaded dataset."
        )
        fault = st.selectbox(
            "Fault",
            [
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
            ],
        )
        if st.button("Inject fault and recover", type="primary"):
            result = api(
                "/api/demo/inject-fault",
                "POST",
                json={"run_id": key, "fault": fault, "recover": True},
            )
            if result:
                st.success("Recovery queued. Refresh to inspect evidence.")
        recoveries = api("/api/runs/" + key + "/recoveries") or []
        for rec in recoveries:
            c = st.columns(3)
            c[0].metric("Recomputed", rec["operations"])
            c[1].metric("Preserved", len(rec["preserved"]))
            c[2].metric("Recovery seconds", f"{rec['seconds']:.3f}")
            st.json(rec, expanded=False)
    elif page == "Dependency graph":
        graph = api("/api/runs/" + key + "/graph?history=true")
        if graph:
            import networkx as nx

            g = nx.node_link_graph(graph, edges="edges")
            pos = nx.spring_layout(g, seed=42)
            fig = go.Figure()
            for u, v in g.edges:
                fig.add_trace(
                    go.Scatter(
                        x=[pos[u][0], pos[v][0]],
                        y=[pos[u][1], pos[v][1]],
                        mode="lines",
                        line=dict(color="#64748b", width=1),
                        hoverinfo="skip",
                        showlegend=False,
                    )
                )
            fig.add_trace(
                go.Scatter(
                    x=[pos[n][0] for n in g],
                    y=[pos[n][1] for n in g],
                    mode="markers",
                    marker=dict(
                        size=12,
                        color=[
                            "#14b8a6" if g.nodes[n]["status"] == "valid" else "#f59e0b"
                            for n in g
                        ],
                    ),
                    text=[
                        g.nodes[n]["name"]
                        + " v"
                        + str(g.nodes[n]["version"])
                        + " · "
                        + g.nodes[n]["status"]
                        for n in g
                    ],
                    hoverinfo="text",
                    showlegend=False,
                )
            )
            fig.update_layout(height=600, xaxis_visible=False, yaxis_visible=False)
            st.plotly_chart(fig, width="stretch")
        if artifacts:
            a = st.selectbox(
                "Inspect artifact", artifacts, format_func=lambda a: a["name"]
            )
            st.json(a)
    elif page == "Explainability":
        if "explanation" in arts:
            p = arts["explanation"]["payload"]
            st.caption(p["method"] + " · " + p["limitation"])
            st.plotly_chart(
                px.bar(
                    x=p["global_importance"],
                    y=p["features"],
                    orientation="h",
                    labels={
                        "x": "Mean absolute SHAP contribution",
                        "y": "Encoded feature",
                    },
                ),
                width="stretch",
            )
            row = st.selectbox(
                "Local explanation",
                range(len(p["rows"])),
                format_func=lambda i: "Test row " + str(p["rows"][i]),
            )
            st.json(
                {
                    "contributions": p["local_values"][row],
                    "base": p["base_values"][row],
                    "prediction": p["predictions"][row],
                    "model_id": p["model_id"],
                }
            )
        st.json(api("/api/runs/" + key + "/explanations"), expanded=False)
    elif page == "Verified report":
        if run["status"] != "verified":
            st.warning(
                "Publication blocked until all required artifacts pass validation."
            )
        else:
            report = api("/api/runs/" + key + "/report?format=markdown")
            if report:
                st.markdown(report)
            processed = api("/api/runs/" + key + "/processed-dataset")
            if processed:
                st.download_button(
                    "Download processed dataset", processed, "processed.csv", "text/csv"
                )
            for fmt in ["markdown", "html", "json", "csv"]:
                data = api("/api/runs/" + key + "/export?format=" + fmt)
                if data:
                    st.download_button(
                        "Download " + fmt,
                        json.dumps(data, indent=2) if isinstance(data, dict) else data,
                        "report." + ("md" if fmt == "markdown" else fmt),
                        key=fmt,
                    )
            for n, a in arts.items():
                if n.startswith("chart:"):
                    st.plotly_chart(go.Figure(a["payload"]["figure"]), width="stretch")
