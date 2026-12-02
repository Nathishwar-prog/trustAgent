import time
from fastapi.testclient import TestClient
from backend.main import create_app
from trustds.schemas import Task


def test_api_upload_to_report(app):
    with TestClient(create_app(app)) as client:
        assert client.get("/health").status_code == 200
        data = client.post(
            "/api/datasets/upload",
            files={"file": ("demo.csv", b"x,y\n1,2\n3,4\n5,8", "text/csv")},
        )
        assert data.status_code == 201
        key = data.json()["dataset_id"]
        assert client.get("/api/datasets/" + key + "/profile").json()["rows"] == 3
        result = client.post("/api/analysis", json={"dataset_id": key})
        assert result.status_code == 202
        run = result.json()["run_id"]
        for _ in range(200):
            state = client.get("/api/runs/" + run).json()
            if state["status"] not in ("queued", "running"):
                break
            time.sleep(0.05)
        assert state["status"] == "verified", state
        for suffix in [
            "artifacts",
            "graph",
            "contracts",
            "failures",
            "recoveries",
            "explanations",
            "report",
            "export",
        ]:
            assert client.get("/api/runs/" + run + "/" + suffix).status_code == 200
        for fmt in ["json", "markdown", "csv", "html"]:
            assert (
                client.get("/api/runs/" + run + "/export?format=" + fmt).status_code
                == 200
            )
        assert client.get("/api/runs/not-found").status_code == 404
        assert (
            client.post(
                "/api/datasets/upload", files={"file": ("../bad.csv", b"a\n1")}
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/analysis", json={"dataset_id": key, "task_type": "regression"}
            ).status_code
            == 422
        )


def test_persistence(app, dataset):
    from trustds.artifacts.registry import Registry

    run = app.create_run(Task(dataset_id=dataset))
    registry = Registry(app.settings.storage_root)
    assert registry.get(run)["status"] == "verified"
    assert registry.latest(run)["report"]["validation_status"] == "valid"
