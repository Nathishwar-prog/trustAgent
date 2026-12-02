"""User-configured domain rules; missing requirements never pass silently."""

from typing import Literal
import pandas as pd
from pydantic import BaseModel, Field, model_validator


class ColumnRule(BaseModel):
    column: str = Field(min_length=1, max_length=150)
    kind: Literal["any", "numeric", "integer", "string", "datetime"] = "any"
    nullable: bool = True
    minimum: float | None = None
    maximum: float | None = None
    categories: list[str | int | float] | None = None
    unique: bool = False

    @model_validator(mode="after")
    def bounds(self):
        if (
            self.minimum is not None
            and self.maximum is not None
            and self.minimum > self.maximum
        ):
            raise ValueError("Minimum exceeds maximum")
        return self


class DatasetContract(BaseModel):
    columns: list[ColumnRule] = Field(default_factory=list)
    allow_duplicate_rows: bool = True
    minimum_rows: int = Field(1, ge=1)


def checks(frame: pd.DataFrame, contract: DatasetContract):
    yield "minimum_rows", len(
        frame
    ) >= contract.minimum_rows, contract.minimum_rows, len(frame)
    if not contract.allow_duplicate_rows:
        count = int(frame.duplicated().sum())
        yield "duplicate_rows", count == 0, 0, count
    for rule in contract.columns:
        prefix = "domain:" + rule.column + ":"
        exists = rule.column in frame
        yield prefix + "exists", exists, True, exists
        if not exists:
            continue
        series = frame[rule.column]
        present = series.dropna()
        missing = int(series.isna().sum())
        if not rule.nullable:
            yield prefix + "missing", missing == 0, 0, missing
        numeric = pd.to_numeric(present, errors="coerce")
        kind_ok = {
            "any": True,
            "numeric": pd.api.types.is_numeric_dtype(series),
            "integer": pd.api.types.is_numeric_dtype(series)
            and bool((numeric % 1 == 0).all()),
            "string": all(isinstance(v, str) for v in present),
            "datetime": (
                pd.to_datetime(present, errors="coerce", format="mixed").notna().all()
                if rule.kind == "datetime"
                else True
            ),
        }[rule.kind]
        yield prefix + "dtype", bool(kind_ok), rule.kind, str(series.dtype)
        if rule.minimum is not None:
            violations = int((numeric < rule.minimum).sum() + numeric.isna().sum())
            yield prefix + "minimum", violations == 0, rule.minimum, {
                "violations": violations
            }
        if rule.maximum is not None:
            violations = int((numeric > rule.maximum).sum() + numeric.isna().sum())
            yield prefix + "maximum", violations == 0, rule.maximum, {
                "violations": violations
            }
        if rule.categories is not None:
            invalid = int((~present.isin(rule.categories)).sum())
            yield prefix + "categories", invalid == 0, rule.categories, {
                "violations": invalid
            }
        if rule.unique:
            count = int(present.duplicated().sum())
            yield prefix + "unique", count == 0, 0, count
