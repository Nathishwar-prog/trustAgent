"""Independent row-wise transformation and grouped-aggregation checks."""

import math
import operator
import pandas as pd
from trustds.data_science.ingestion import from_payload
from trustds.contracts.independent import equivalent


def verify_prepared(payload, original, spec):
    records = original.to_dict("records")
    expected_rows = []
    expected = []
    comparison = {
        "eq": operator.eq,
        "ne": operator.ne,
        "lt": operator.lt,
        "le": operator.le,
        "gt": operator.gt,
        "ge": operator.ge,
    }
    for i, row in enumerate(records):
        row = dict(row)
        for column in spec.numeric_columns:
            value = row[column]
            if pd.isna(value):
                row[column] = None
            else:
                try:
                    row[column] = float(value)
                except (ValueError, TypeError):
                    if spec.invalid_numeric != "missing":
                        raise ValueError("Invalid numeric value")
                    row[column] = None
        keep = True
        for rule in spec.filters:
            value = row[rule.column]
            if rule.operator == "not_null":
                ok = not pd.isna(value)
            elif rule.operator == "in":
                ok = value in rule.value
            else:
                ok = not pd.isna(value) and comparison[rule.operator](value, rule.value)
            keep = keep and ok
        if keep:
            expected_rows.append(i)
            expected.append(row)
    actual = from_payload(payload)
    values_match = len(actual) == len(expected) and list(actual) == list(original)
    if values_match:
        for actual_row, expected_row in zip(actual.to_dict("records"), expected):
            for key, value in expected_row.items():
                observed = actual_row[key]
                if pd.isna(value) and pd.isna(observed):
                    continue
                values_match = values_match and equivalent(observed, value)
    yield "prepared_values", bool(
        values_match
    ), "independently applied configured transformations", {"rows": len(actual)}
    yield "prepared_alignment", payload["source_rows"] == expected_rows and payload[
        "index"
    ] == list(range(len(expected))), expected_rows, payload["source_rows"]
    yield "prepared_parameters", payload[
        "parameters"
    ] == spec.model_dump(), spec.model_dump(), payload["parameters"]
    yield "prepared_log", len(payload["transformations"]) == len(
        spec.numeric_columns
    ) + len(spec.filters), "one record per approved transformation", len(
        payload["transformations"]
    )


def verify_grouped(frame, group_by, column, method):
    groups = {}
    for row in frame.to_dict("records"):
        key = None if pd.isna(row[group_by]) else str(row[group_by])
        groups.setdefault(key, [])
        if pd.notna(row[column]):
            groups[key].append(row[column])
    result = []
    for group, values in groups.items():
        value = (
            len(values)
            if method == "count"
            else (
                math.fsum(values) / (len(values) if method == "mean" else 1)
                if values
                else None
            )
        )
        result.append({"group": group, "n": len(values), "value": value})
    return result
