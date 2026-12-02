import time
from pathlib import Path
import httpx
from streamlit.testing.v1 import AppTest

base = "http://127.0.0.1:8008"
with httpx.Client(timeout=60) as client:
    assert client.get(base + "/health").status_code == 200
    response = client.post(
        base + "/api/datasets/upload",
        files={"file": ("retail.csv", open("datasets/sample/retail.csv", "rb").read())},
    )
    dataset = response.json()["dataset_id"]
    run = client.post(
        base + "/api/analysis",
        json={
            "dataset_id": dataset,
            "task_type": "regression",
            "target": "sales",
            "features": ["quantity", "unit_price", "region"],
        },
    ).json()["run_id"]
    for _ in range(100):
        state = client.get(base + "/api/runs/" + run).json()
        if state["status"] not in ("queued", "running"):
            break
        time.sleep(0.2)
    assert state["status"] == "verified", state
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
for page in pages:
    at = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "frontend" / "app.py"),
        default_timeout=60,
    ).run()
    at.sidebar.radio[0].set_value(page).run()
    assert not at.exception, [(e.message, e.stack_trace) for e in at.exception]
    print("PASS", page, flush=True)
