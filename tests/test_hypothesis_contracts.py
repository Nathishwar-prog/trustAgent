from copy import deepcopy
from trustds.schemas import Task
from trustds.contracts.engine import validate
from trustds.artifacts.registry import digest


def test_hypothesis_verification(app, dataset):
    task = Task(
        dataset_id=dataset,
        task_type="statistical",
        statistic="pearson",
        columns=["quantity", "unit_price"],
    )
    run = app.create_run(task)
    assert app.registry.get(run)["status"] == "verified"
    latest = app.registry.latest(run)
    for field, value, contract in [
        ("p_value", 2, "test_bounds"),
        ("method", "anova", "test_method"),
    ]:
        a = deepcopy(latest["hypothesis"])
        a["payload"][field] = value
        a["content_hash"] = digest(a["payload"])
        checks = validate(a, latest, task, app.dataframe(dataset))
        assert any(
            c["contract_id"] == contract and c["status"] == "FAIL" for c in checks
        )
