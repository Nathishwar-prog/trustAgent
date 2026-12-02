"""Explicit, typed transformations; no expression evaluation or silent row loss."""

from typing import Literal
import numpy as np
import pandas as pd
from pydantic import BaseModel, Field
from trustds.data_science.ingestion import frame_payload


class FilterRule(BaseModel):
    column: str
    operator: Literal["eq", "ne", "lt", "le", "gt", "ge", "in", "not_null"]
    value: str | int | float | bool | list[str | int | float | bool] | None = None


class Transformations(BaseModel):
    numeric_columns: list[str] = Field(default_factory=list, max_length=100)
    invalid_numeric: Literal["error", "missing"] = "error"
    filters: list[FilterRule] = Field(default_factory=list, max_length=20)


def prepare(frame: pd.DataFrame, spec: Transformations) -> dict:
    result = frame.copy()
    log = []
    source_rows = list(frame.index)
    for column in spec.numeric_columns:
        if column not in result:
            raise ValueError("Unknown transformation column")
        before = result[column].copy()
        converted = pd.to_numeric(before, errors="coerce")
        invalid = before.notna() & converted.isna()
        if invalid.any() and spec.invalid_numeric == "error":
            raise ValueError(
                "Numeric conversion requires an explicit missing-value policy for invalid entries"
            )
        if np.isinf(converted.to_numpy(dtype=float, na_value=np.nan)).any():
            raise ValueError("Conversion produced infinity")
        result[column] = converted
        log.append(
            {
                "operation": "numeric_conversion",
                "column": column,
                "changed_rows": [
                    int(i)
                    for i in before.index
                    if str(before.loc[i]) != str(converted.loc[i])
                ],
                "invalid_rows": list(map(int, before.index[invalid])),
                "before_dtype": str(before.dtype),
                "after_dtype": str(converted.dtype),
                "before_missing": int(before.isna().sum()),
                "after_missing": int(converted.isna().sum()),
                "rationale": "Explicit task configuration",
            }
        )
    for rule in spec.filters:
        if rule.column not in result:
            raise ValueError("Unknown filter column")
        series = result[rule.column]
        if rule.operator == "not_null":
            mask = series.notna()
        elif rule.operator == "in":
            if not isinstance(rule.value, list):
                raise ValueError("An in-filter requires a list")
            mask = series.isin(rule.value)
        else:
            if rule.value is None or isinstance(rule.value, list):
                raise ValueError("Comparison filter requires a scalar")
            try:
                mask = getattr(series, rule.operator)(rule.value) & series.notna()
            except TypeError:
                raise ValueError(
                    "Filter value is incompatible with the column type"
                ) from None
        removed = list(map(int, result.index[~mask]))
        result = result.loc[mask]
        log.append(
            {
                "operation": "filter",
                "rule": rule.model_dump(),
                "removed_rows": removed,
                "remaining_rows": len(result),
                "rationale": "Explicit task configuration",
            }
        )
    if result.empty:
        raise ValueError("Approved filters selected no rows")
    source_rows = list(map(int, result.index))
    result = result.reset_index(drop=True)
    return {
        **frame_payload(result),
        "source_rows": source_rows,
        "transformations": log,
        "parameters": spec.model_dump(),
        "original_rows": len(frame),
        "original_columns": list(frame),
    }


def aggregate(frame, group_by, column, method):
    if group_by not in frame or column not in frame:
        raise ValueError("Unknown aggregation column")
    if method != "count" and not pd.api.types.is_numeric_dtype(frame[column]):
        raise ValueError("Mean/sum aggregation requires numeric values")
    rows = []
    for group, part in frame.groupby(group_by, dropna=False, sort=False):
        values = part[column].dropna()
        value = (
            (float(values.sum()) if method == "sum" else float(values.mean()))
            if len(values) and method != "count"
            else (int(len(values)) if method == "count" else None)
        )
        rows.append(
            {
                "group": None if pd.isna(group) else str(group),
                "n": len(values),
                "value": value,
            }
        )
    return {
        "groups": rows,
        "group_by": group_by,
        "column": column,
        "aggregation": method,
        "value": len(rows),
        "unit": "groups",
    }
