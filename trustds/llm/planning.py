"""Schema-grounded task resolution with mandatory clarification on ambiguity."""

import json
import re
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict
import pandas as pd
from trustds.schemas import Task
from trustds.data_science.transformations import Transformations
from trustds.llm.providers import provider


class PlanningRequest(BaseModel):
    dataset_id: str
    request: str = Field(min_length=1, max_length=2000)


class Intent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task_type: Literal["descriptive", "classification", "regression", "statistical"] = (
        "descriptive"
    )
    group_by: str | None = None
    aggregate_column: str | None = None
    aggregation: Literal["mean","sum","count"] = "mean"
    transformations: Transformations | None = None
    target: str | None = None
    features: list[str] | None = None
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
    split: Literal["random", "group", "time"] = "random"
    split_column: str | None = None
    clarification: list[str] = Field(default_factory=list)


def resolve(request: PlanningRequest, frame: pd.DataFrame, settings) -> dict:
    p = provider(settings)
    text = request.request.lower()
    schema = [
        {"column": c, "dtype": str(frame[c].dtype), "unique": int(frame[c].nunique())}
        for c in frame
    ]
    if settings.llm_provider != "offline":
        intent = p.structured(
            json.dumps(
                {
                    "instruction": "Resolve an analytical task using only the supplied schema. Do not infer an unstated target or study design. Return clarification questions when ambiguous. No data contents or executable code are available.",
                    "request": request.request,
                    "schema": schema,
                }
            ),
            Intent,
        )
    else:
        mentioned = [
            c
            for c in frame
            if re.search(r"(?<!\w)" + re.escape(c.lower()) + r"(?!\w)", text)
        ]
        intent = Intent()
        tests = [
            ("spearman", "spearman"),
            ("pearson", "pearson"),
            ("correlation", "pearson"),
            ("mann", "mannwhitney"),
            ("chi", "chi_square"),
            ("anova", "anova"),
            ("kruskal", "kruskal"),
            ("paired", "paired_t"),
            ("t-test", "independent_t"),
            ("t test", "independent_t"),
        ]
        selected = next((method for word, method in tests if word in text), None)
        if selected:
            intent = Intent(
                task_type="statistical", statistic=selected, columns=mentioned
            )
            if len(mentioned) < 2:
                intent.clarification = [
                    "Which two or more dataset columns should the test compare?"
                ]
        elif ' by ' in text and any(word in text for word in ('sum','mean','average','count')):
            groups=[c for c in mentioned if re.search(r'\bby\s+["`\']?'+re.escape(c.lower())+r'(?!\w)',text)]
            values=[c for c in mentioned if c not in groups]
            if len(groups)==1 and len(values)==1:
                intent=Intent(group_by=groups[0],aggregate_column=values[0],aggregation='sum' if 'sum' in text else ('count' if 'count' in text else 'mean'))
            else:intent=Intent(clarification=['Which column should be aggregated, and which column defines the groups?'])
        elif any(word in text for word in ("predict", "classif", "regress")):
            targets = []
            for c in frame:
                if re.search(
                    r"(?:predict(?:ing)?|classify|target(?:\s+(?:column|variable))?\s*[:=]?)\s+[\"`\']?"
                    + re.escape(c.lower())
                    + r"(?!\w)",
                    text,
                ):
                    targets.append(c)
            if len(targets) != 1:
                intent = Intent(
                    clarification=["Which exact column is the prediction target?"]
                )
            else:
                target = targets[0]
                classification = "classif" in text
                regression = "regress" in text
                numeric = pd.api.types.is_numeric_dtype(frame[target])
                if (
                    numeric
                    and frame[target].nunique() <= 10
                    and not classification
                    and not regression
                ):
                    intent = Intent(
                        clarification=[
                            "Should the numeric target be treated as categories or as a regression outcome?"
                        ]
                    )
                else:
                    intent = Intent(
                        task_type=(
                            "classification"
                            if classification or not numeric
                            else "regression"
                        ),
                        target=target,
                    )
                    predictors = [c for c in mentioned if c != target]
                    if predictors:
                        intent.features = predictors
        elif any(
            word in text
            for word in (
                "describe",
                "summari",
                "profile",
                "analy",
                "explore",
                "revenue",
                "statistic",
            )
        ):
            intent = Intent()
        else:
            intent = Intent(
                clarification=[
                    "Choose descriptive analysis, a supported statistical test, classification, or regression."
                ]
            )
        if any(
            word in text
            for word in ("time split", "chronological", "group split", "group-aware")
        ):
            intent.clarification.append(
                "Select the exact time/group column and split strategy in the task settings."
            )
    result = {
        "mode": p.mode if hasattr(p, "mode") else "external structured intent",
        "clarification": intent.clarification,
        "task": None,
        "tokens": p.tokens,
        "requests": p.requests,
    }
    names = [
        *intent.columns,
        *(intent.features or []),
        *([intent.target] if intent.target else []),
        *([intent.split_column] if intent.split_column else []),
    ]
    names.extend([v for v in (intent.group_by,intent.aggregate_column) if v])
    if intent.transformations:names.extend(intent.transformations.numeric_columns+[f.column for f in intent.transformations.filters])
    unknown = set(names) - set(frame.columns)
    if unknown:
        result["clarification"].append(
            "The proposed plan referenced unknown columns; choose columns from the dataset schema."
        )
    if result["clarification"]:
        return result
    try:
        task = Task(
            dataset_id=request.dataset_id,
            request=request.request,
            **intent.model_dump(exclude={"clarification"}),
        )
        if (
            task.task_type == "statistical"
            and task.statistic not in ("anova", "kruskal")
            and len(task.columns) != 2
        ):
            raise ValueError("This test requires exactly two columns")
        if task.features and (task.target in task.features):
            raise ValueError("Target cannot be a feature")
        result["task"] = task.model_dump()
    except ValueError as error:
        result["clarification"] = [str(error)]
    return result
