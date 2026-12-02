"""Each registered validator is exercised with current and mutated evidence."""

from copy import deepcopy
import pytest
from trustds.schemas import Task
from trustds.contracts.engine import validate
from trustds.artifacts.registry import digest


@pytest.fixture(scope="module")
def evidence(tmp_path_factory):
    from trustds.config import Settings
    from trustds.services.application import Application
    from scripts.datasets import retail

    app = Application(Settings(storage_root=tmp_path_factory.mktemp("contracts")))
    d = app.upload(retail(n=60).to_csv(index=False).encode(), "retail.csv")
    task = Task(
        dataset_id=d,
        task_type="regression",
        target="sales",
        features=["quantity", "unit_price", "region"],
    )
    run = app.create_run(task)
    assert app.registry.get(run)["status"] == "verified"
    yield app.registry.latest(run), task, app.dataframe(d)
    app.pool.shutdown()


@pytest.mark.parametrize(
    "name,field,value,contract",
    [
        ("raw", "data", [], "raw_preservation"),
        ("profile", "rows", 0, "profile_counts"),
        ("column:quantity", "method", "drop", "transformation_log"),
        ("column:quantity", "rows", [], "row_alignment"),
        ("column:quantity", "values", [0] * 60, "imputation"),
        ("stat:quantity", "n", 0, "sample_denominator"),
        ("stat:quantity", "mean", 100, "independent_mean"),
        ("stat:quantity", "total", -1, "independent_total"),
        ("stat:quantity", "ci", [100, 101], "confidence_bounds"),
        ("revenue", "value", 0, "revenue_product"),
        ("customers", "value", 0, "customer_count"),
        ("split", "train", [], "disjoint_split"),
        ("split", "seed", 999, "seed"),
        ("split", "features", ["sales"], "feature_leakage"),
        ("model", "fit_rows", [], "train_only_fit"),
        ("model", "features", ["sales"], "model_features"),
        ("predictions", "rows", [], "prediction_alignment"),
        ("predictions", "model_id", "old", "prediction_model"),
        ("metrics", "rmse", 999, "independent_metric"),
        ("explanation", "model_id", "old", "explanation_model"),
        ("explanation", "base_values", [999] * 5, "shap_additivity"),
        ("chart:revenue", "value", 0, "evidence_value"),
        ("chart:revenue", "unit", "wrong", "evidence_units"),
        ("chart:revenue", "label", "wrong", "chart_values"),
        ("claim:revenue", "causal", True, "claim_scope"),
        ("report", "claims", [], "report_evidence"),
    ],
)
def test_contract_rejects_mutation(evidence, name, field, value, contract):
    latest, task, df = evidence
    a = deepcopy(latest[name])
    a["payload"][field] = value
    a["content_hash"] = digest(a["payload"])
    results = validate(a, latest, task, df)
    assert any(
        c["status"] in ("FAIL", "ERROR")
        and c["contract_id"] in (contract, "validator_execution")
        for c in results
    ), (name, results)


def test_content_and_dependency_contracts(evidence):
    latest, task, df = evidence
    a = deepcopy(latest["revenue"])
    a["content_hash"] = "bad"
    a["input_artifact_ids"] = ["unknown"]
    failed = {
        c["contract_id"] for c in validate(a, latest, task, df) if c["status"] == "FAIL"
    }
    assert {"content_hash", "current_valid_dependencies"} <= failed
