from copy import deepcopy
from scripts.datasets import retail
from benchmarks.faults import inject
from trustds.schemas import Task
from trustds.artifacts.registry import digest
from trustds.contracts.engine import validate


def test_leakage_changes_fitted_model_and_is_detected_even_if_manifest_lies(app):
    d = app.upload(retail(n=80).to_csv(index=False).encode(), "retail.csv")
    task = Task(
        dataset_id=d,
        task_type="regression",
        target="sales",
        features=["quantity", "unit_price", "region"],
    )
    key = app.create_run(task)
    before = app.registry.latest(key)
    assert app.registry.get(key)["status"] == "verified"
    inject(app, key, "leakage")
    after = app.registry.latest(key)
    assert before["model"]["payload"]["sha256"] != after["model"]["payload"]["sha256"]
    a = deepcopy(after["model"])
    a["payload"]["fit_rows"] = before["model"]["payload"]["fit_rows"]
    a["content_hash"] = digest(a["payload"])
    results = validate(a, after, task, app.dataframe(d))
    assert any(
        c["contract_id"] == "fitted_scaler" and c["status"] == "FAIL" for c in results
    )
    assert app.repair(key)["status"] == "verified"
    assert (
        app.registry.latest(key)["customers"]["artifact_id"]
        == before["customers"]["artifact_id"]
    )
