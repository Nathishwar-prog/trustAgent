from typing import Any, Literal
from pydantic import BaseModel, Field, model_validator


class Task(BaseModel):
    dataset_id: str
    request: str = Field("Describe this dataset", max_length=2000)
    task_type: Literal["descriptive", "classification", "regression", "statistical"] = (
        "descriptive"
    )
    target: str | None = None
    features: list[str] | None = None
    forbidden_features: list[str] = Field(default_factory=list)
    split: Literal["random", "group", "time"] = "random"
    split_column: str | None = None
    test_size: float = Field(0.25, ge=0.1, le=0.4)
    seed: int = 42
    statistic: (
        Literal[
            "pearson",
            "spearman",
            "independent_t",
            "paired_t",
            "mannwhitney",
            "chi_square",
            "anova",
            "kruskal",
        ]
        | None
    ) = None
    columns: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def prerequisites(self):
        if self.task_type in ("classification", "regression") and not self.target:
            raise ValueError("Choose a target column; it cannot be inferred safely")
        if self.split != "random" and not self.split_column:
            raise ValueError("Group/time splitting requires a split column")
        if self.task_type == "statistical" and (
            not self.statistic or len(self.columns) < 2
        ):
            raise ValueError("Choose a test and at least two columns")
        return self


class Step(BaseModel):
    operation: str
    agent: str
    inputs: list[str] = Field(default_factory=list)
    parameters: dict[str, Any] = Field(default_factory=dict)


class Plan(BaseModel):
    objective: str
    mode: str = "offline deterministic"
    steps: list[Step]
    limitations: list[str] = Field(default_factory=list)


class Check(BaseModel):
    contract_id: str
    artifact_id: str
    status: Literal["PASS", "FAIL", "NOT_APPLICABLE", "UNKNOWN", "ERROR"]
    severity: str = "mandatory"
    expected: Any = None
    observed: Any = None
    evidence: dict[str, Any] = Field(default_factory=dict)
    category: str = "integrity"
    repair: str = "recompute"


class FaultRequest(BaseModel):
    run_id: str
    fault: Literal[
        "revenue",
        "denominator",
        "chart",
        "claim",
        "leakage",
        "metric",
        "missing",
        "alignment",
        "target_leakage",
        "explanation",
    ]
    recover: bool = True


class ReviewRequest(BaseModel):
    note: str = Field(min_length=1, max_length=2000)
