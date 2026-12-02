from copy import deepcopy
import pytest
from trustds.schemas import Task
from trustds.artifacts.registry import digest
from trustds.contracts.engine import validate


def test_explicit_transformations_grouping_and_lineage(app):
    d = app.upload(b"amount,region\n10,A\ninvalid,A\n20,B\n30,B", "mixed.csv")
    task = Task(
        dataset_id=d,
        transformations={
            "numeric_columns": ["amount"],
            "invalid_numeric": "missing",
            "filters": [{"column": "amount", "operator": "ge", "value": 15}],
        },
        group_by="region",
        aggregate_column="amount",
        aggregation="mean",
    )
    key = app.create_run(task)
    assert app.registry.get(key)["status"] == "verified", app.registry.get(key)
    latest = app.registry.latest(key)
    prepared = latest["prepared"]["payload"]
    assert prepared["source_rows"] == [2, 3]
    assert latest["grouped"]["payload"]["groups"] == [
        {"group": "B", "n": 2, "value": 25.0}
    ]
    assert app.dataframe(d).iloc[1]["amount"] == "invalid"
    assert app.report(key, "json")["grouped"]["groups"][0]["value"] == 25.0
    a = deepcopy(latest["prepared"])
    a["payload"]["source_rows"] = [0, 1]
    a["content_hash"] = digest(a["payload"])
    assert any(
        c["contract_id"] == "prepared_alignment" and c["status"] == "FAIL"
        for c in validate(a, latest, task, app.dataframe(d))
    )


def test_invalid_numeric_policy_requires_explicit_choice(app):
    d = app.upload(b"amount\n10\nbad", "mixed.csv")
    key = app.create_run(
        Task(dataset_id=d, transformations={"numeric_columns": ["amount"]})
    )
    assert app.registry.get(key)["status"] == "human_review"


def test_domain_failure_blocks_publication(app):
    d = app.upload(b"x\n-1\n2", "domain.csv")
    key = app.create_run(
        Task(
            dataset_id=d, dataset_contract={"columns": [{"column": "x", "minimum": 0}]}
        )
    )
    assert app.registry.get(key)["status"] == "human_review"
    with pytest.raises(ValueError):
        app.report(key)
