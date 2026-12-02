import io
import csv
import zipfile
import uuid
from pathlib import Path
import numpy as np
import pandas as pd
import pandera.pandas as pa


def validate_frame(df, settings):
    if df.empty:
        raise ValueError("Dataset is empty")
    if len(df) > settings.max_rows or len(df.columns) > settings.max_columns:
        raise ValueError("Dataset resource limit exceeded")
    if df.columns.duplicated().any():
        raise ValueError("Duplicate column names")
    if any(not str(c).strip() or len(str(c)) > 150 for c in df.columns):
        raise ValueError("Invalid column name")
    pa.DataFrameSchema(
        {c: pa.Column(nullable=True) for c in df.columns}, strict=True
    ).validate(df)
    if np.isinf(df.select_dtypes(include="number").to_numpy()).any():
        raise ValueError("Infinite numeric values are unsupported")
    return df


def ingest(content, filename, settings):
    if (
        not filename
        or Path(filename).name != filename
        or "\\" in filename
        or ".." in filename
    ):
        raise ValueError("Unsafe filename")
    ext = Path(filename).suffix.lower()
    if ext not in (".csv", ".xlsx"):
        raise ValueError("Only CSV and XLSX are supported")
    if not content or len(content) > settings.max_upload_mb * 1024**2:
        raise ValueError("Empty or oversized upload")
    try:
        if ext == ".xlsx":
            with zipfile.ZipFile(io.BytesIO(content)) as z:
                if (
                    sum(i.file_size for i in z.infolist())
                    > settings.max_upload_mb * 1024**2 * 10
                ):
                    raise ValueError("Expanded workbook too large")
            df = pd.read_excel(io.BytesIO(content), nrows=settings.max_rows + 1)
        else:
            if b"\x00" in content:
                raise ValueError("Invalid CSV encoding")
            header = next(csv.reader(io.StringIO(content.decode("utf-8-sig"))))
            if len(header) != len(set(header)):
                raise ValueError("Duplicate columns")
            df = pd.read_csv(io.BytesIO(content), nrows=settings.max_rows + 1)
        df.columns = df.columns.astype(str)
        validate_frame(df, settings)
    except (ValueError, UnicodeError, zipfile.BadZipFile) as e:
        raise ValueError("Invalid dataset: " + type(e).__name__) from e
    key = uuid.uuid4().hex
    path = settings.storage_root / "datasets" / f"{key}.json"
    path.write_text(df.to_json(orient="table", date_format="iso"))
    return key, df


def frame_payload(df):
    import json

    return json.loads(df.to_json(orient="split", date_format="iso"))


def from_payload(p):
    frame = pd.DataFrame(p["data"], columns=p["columns"], index=p["index"])
    return frame.where(pd.notna(frame), np.nan)


def profile(df):
    cols = {}
    for c in df:
        s = df[c]
        d = {
            "dtype": str(s.dtype),
            "missing": int(s.isna().sum()),
            "unique": int(s.nunique()),
            "mode": None if s.mode().empty else str(s.mode().iloc[0]),
        }
        if pd.api.types.is_numeric_dtype(s):
            d["statistics"] = {
                k: (float(v) if pd.notna(v) else None) for k, v in s.describe().items()
            }
            q1, q3 = s.quantile([0.25, 0.75])
            d["outliers_iqr"] = int(
                ((s < q1 - 1.5 * (q3 - q1)) | (s > q3 + 1.5 * (q3 - q1))).sum()
            )
        else:
            d["frequencies"] = {
                str(k): int(v) for k, v in s.value_counts().head(20).items()
            }
        cols[c] = d
    return {
        "rows": len(df),
        "columns": cols,
        "duplicate_rows": int(df.duplicated().sum()),
        "policy": "Repeated records and outliers retained; no row deletion.",
    }
