import time
import pytest
from sqlalchemy import text
from trustds.config import Settings
from trustds.services.application import Application
from trustds.schemas import Task


def _blocked_worker(settings, run_id, action, kwargs):
    time.sleep(30)


def wait_for(app, key):
    deadline = time.time() + 30
    while time.time() < deadline:
        run = app.registry.get(key)
        if run["status"] not in ("queued", "running", "recovering"):
            return run
        time.sleep(0.1)
    raise AssertionError("Worker did not finish")


def test_hard_timeout(tmp_path, monkeypatch):
    import trustds.services.processes as processes

    monkeypatch.setattr(processes, "_child", _blocked_worker)
    app = Application(Settings(storage_root=tmp_path, max_execution_seconds=1))
    d = app.upload(b"x\n1\n2\n3", "a.csv")
    start = time.monotonic()
    key = app.create_run(Task(dataset_id=d))
    assert time.monotonic() - start < 6
    assert app.registry.get(key)["error"] == "hard_timeout"
    with pytest.raises(ValueError):
        app.report(key)
    app.pool.shutdown()


def test_hard_cancel(tmp_path, monkeypatch):
    import trustds.services.processes as processes

    monkeypatch.setattr(processes, "_child", _blocked_worker)
    app = Application(Settings(storage_root=tmp_path, max_execution_seconds=30))
    d = app.upload(b"x\n1\n2\n3", "a.csv")
    key = app.create_run(Task(dataset_id=d), background=True)
    time.sleep(0.3)
    r = app.registry.get(key)
    r["cancel_requested"] = True
    app.registry.put("run", r, key)
    assert wait_for(app, key)["status"] == "cancelled"
    app.pool.shutdown()


def test_real_isolated_workflow(tmp_path):
    app = Application(Settings(storage_root=tmp_path, max_execution_seconds=30))
    d = app.upload(b"x\n1\n2\n3", "a.csv")
    key = app.create_run(Task(dataset_id=d))
    assert app.registry.get(key)["status"] == "verified", app.registry.get(key)
    assert app.registry.checkpoints(key) and all(
        c["state"] == "verified" for c in app.registry.checkpoints(key)
    )
    with app.registry.engine.connect() as conn:
        job = (
            conn.execute(text("SELECT * FROM jobs WHERE run_id=:id"), {"id": key})
            .mappings()
            .one()
        )
        assert job["status"] == "done" and job["child_pid"] != job["owner_pid"]
    app.pool.shutdown()


def test_automatic_resume_preserves_valid_outputs(tmp_path):
    settings = Settings(storage_root=tmp_path, isolated_workers=False)
    app = Application(settings)
    d = app.upload(b"x\n1\n2\n3", "a.csv")
    task = Task(dataset_id=d)
    key = app.registry.put("run", {"task": task.model_dump(), "status": "running"})
    original = app.workflow(key).execute("raw")
    resumed = Application(settings)
    assert wait_for(resumed, key)["status"] == "verified"
    assert resumed.registry.latest(key)["raw"]["artifact_id"] == original["artifact_id"]
    assert resumed.registry.get(key)["restart_attempts"] == 1
    app.pool.shutdown()
    resumed.pool.shutdown()


def test_forward_migration_preserves_records(tmp_path):
    app = Application(Settings(storage_root=tmp_path, isolated_workers=False))
    key = app.registry.put("test", {"value": 42})
    from trustds.artifacts.registry import Registry

    again = Registry(tmp_path)
    assert again.schema_version == 2 and again.get(key) == {"value": 42}
    with again.engine.begin() as conn:
        conn.execute(text("INSERT INTO schema_migrations(version) VALUES (999)"))
    with pytest.raises(RuntimeError, match="newer"):
        Registry(tmp_path)
    app.pool.shutdown()
