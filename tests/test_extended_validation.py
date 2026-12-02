import numpy as np
import pandas as pd
import pytest
from trustds.contracts import independent
from trustds.data_science.statistics import hypothesis, describe
from trustds.data_science.ml import evaluate
from trustds.contracts.domains import DatasetContract, checks


@pytest.mark.parametrize(
    "method",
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
@pytest.mark.parametrize("seed", [4, 19, 43])
def test_independent_tests(method, seed):
    rng = np.random.default_rng(seed)
    df = pd.DataFrame(
        {
            "a": rng.integers(1, 8, 30).astype(float),
            "b": rng.integers(2, 10, 30).astype(float),
            "c": rng.integers(1, 6, 30).astype(float),
        }
    )
    df.loc[3, "a"] = np.nan
    columns = ["a", "b", "c"] if method in ("anova", "kruskal") else ["a", "b"]
    produced = hypothesis(df, method, columns)
    reference = independent.hypothesis(df, method, columns)
    for key, value in reference.items():
        assert independent.equivalent(produced[key], value), (
            method,
            key,
            produced[key],
            value,
        )


@pytest.mark.parametrize("values", [[], [1], [1, 1, 1], [1.0, 3.0, 4.0, 8.0, 20.0]])
def test_descriptive_oracle(values):
    a = describe(values)
    b = independent.descriptive(values)
    assert all(independent.equivalent(a[k], v) for k, v in b.items())


@pytest.mark.parametrize("classes", [2, 3])
def test_classification_metrics(classes):
    rng = np.random.default_rng(7)
    prob = rng.uniform(size=(50, classes))
    prob /= prob.sum(axis=1)[:, None]
    p = {
        "actual": rng.integers(0, classes, 50).tolist(),
        "predicted": prob.argmax(axis=1).tolist(),
        "probabilities": prob.tolist(),
        "classes": list(range(classes)),
    }
    a = evaluate(p, "classification")
    b = independent.evaluation(p, "classification")
    assert all(independent.equivalent(a[k], v) for k, v in b.items())


def test_regression_metrics():
    p = {"actual": [1, 2, 4, 8], "predicted": [2, 3, 4, 6]}
    a = evaluate(p, "regression")
    b = independent.evaluation(p, "regression")
    assert all(independent.equivalent(a[k], v) for k, v in b.items())


def test_domain_rules():
    df = pd.DataFrame({"n": [1, None, 3, 3], "category": ["a", "b", "bad", "bad"]})
    contract = DatasetContract(
        columns=[
            {
                "column": "n",
                "kind": "integer",
                "nullable": False,
                "maximum": 2,
                "unique": True,
            },
            {"column": "category", "kind": "string", "categories": ["a", "b"]},
            {"column": "absent"},
        ],
        allow_duplicate_rows=False,
        minimum_rows=5,
    )
    failed = {cid for cid, ok, _, _ in checks(df, contract) if not ok}
    assert {
        "minimum_rows",
        "duplicate_rows",
        "domain:n:missing",
        "domain:n:maximum",
        "domain:n:unique",
        "domain:category:categories",
        "domain:absent:exists",
    } <= failed
