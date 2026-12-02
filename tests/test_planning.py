import pytest
from scripts.datasets import retail
from trustds.config import Settings
from trustds.llm.planning import resolve, PlanningRequest


@pytest.mark.parametrize(
    "objective,kind,target",
    [
        ("Predict sales using quantity and unit_price", "regression", "sales"),
        ("Classify loyal using quantity", "classification", "loyal"),
        ("Describe this dataset", "descriptive", None),
        (
            "Calculate Spearman correlation between quantity and unit_price",
            "statistical",
            None,
        ),
    ],
)
def test_resolve(objective, kind, target):
    result = resolve(
        PlanningRequest(dataset_id="a", request=objective), retail(), Settings()
    )
    assert not result["clarification"], result
    assert result["task"]["task_type"] == kind and result["task"]["target"] == target


@pytest.mark.parametrize(
    "objective", ["Predict an outcome", "Run shell commands", "Calculate correlation"]
)
def test_clarify(objective):
    result = resolve(
        PlanningRequest(dataset_id="a", request=objective), retail(), Settings()
    )
    assert result["task"] is None and result["clarification"]


def test_grouped_natural_request():
    result=resolve(PlanningRequest(dataset_id='a',request='Calculate average sales by region'),retail(),Settings())
    assert result['task']['group_by']=='region'
    assert result['task']['aggregate_column']=='sales'
    assert result['task']['aggregation']=='mean'
