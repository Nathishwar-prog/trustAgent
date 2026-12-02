from copy import deepcopy
import pytest
from trustds.schemas import Task
from trustds.artifacts.registry import Registry
from trustds.scar.engine import operation_graph
from benchmarks.faults import inject


def test_original_file_tamper_is_rejected(app, dataset):
    path = app.settings.storage_root / "datasets" / f"{dataset}.json"
    path.write_text("{}")
    with pytest.raises(ValueError, match="integrity"):
        app.dataframe(dataset)


def test_duplicate_columns_rejected(app):
    with pytest.raises(ValueError):
        app.upload(b"a,a\n1,2", "duplicate.csv")


def test_cancel_at_boundary(app, dataset):
    key = app.registry.put(
        "run",
        {
            "task": Task(dataset_id=dataset).model_dump(),
            "status": "running",
            "cancel_requested": True,
        },
    )
    with pytest.raises(InterruptedError):
        app.workflow(key).execute("raw")


def test_time_budget(app, dataset):
    key = app.registry.put(
        "run", {"task": Task(dataset_id=dataset).model_dump(), "status": "running"}
    )
    workflow = app.workflow(key)
    workflow.started -= app.settings.max_execution_seconds + 1
    with pytest.raises(TimeoutError):
        workflow.execute("raw")


def test_historical_graph_cycle_rejected(app, dataset):
    key = app.create_run(Task(dataset_id=dataset))
    arts = app.registry.latest(key)
    with pytest.raises(ValueError, match="cycle"):
        app.registry.add_edge(arts["report"]["artifact_id"], arts["raw"]["artifact_id"])


def test_unchanged_content_still_updates_provenance(app, dataset):
    key = app.create_run(Task(dataset_id=dataset))
    before = app.registry.latest(key)
    a = before["revenue"]
    app.registry.register(
        key,
        "revenue",
        a["payload"],
        a["input_artifact_ids"],
        a["producer_agent"],
        a["operation_parameters"],
    )
    result = app.repair(key)
    assert result["status"] == "verified"
    after = app.registry.latest(key)
    assert (
        after["claim:revenue"]["artifact_id"] != before["claim:revenue"]["artifact_id"]
    )
    assert (
        after["claim:revenue"]["payload"]["source"] == after["revenue"]["artifact_id"]
    )


def test_review_does_not_override(app, dataset):
    key = app.create_run(Task(dataset_id=dataset))
    inject(app, key, "claim")
    app.registry.log(key, "review", {"note": "Looks good to me"})
    with pytest.raises(ValueError):
        app.report(key)


def test_html_report_escapes_objective(app, dataset):
    key = app.create_run(Task(dataset_id=dataset, request="<script>alert(1)</script>"))
    html = app.report(key, "html")
    assert "<script>" not in html
    assert "&lt;script&gt;" in html
