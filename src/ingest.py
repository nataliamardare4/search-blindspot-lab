from __future__ import annotations

import hashlib
import hmac
from pathlib import Path
import pandas as pd

from src.normalize import VALID_COVERAGE_STATUSES, validate_long_schema


def pseudonyms_series_id(raw_label: str, *, secret_key: str | None = None, length: int = 12) -> str:
    """Return a keyed HMAC-SHA256 prefix when a local secret is provided, else an opaque fallback."""
    if not secret_key:
        return "series_anon"
    digest = hmac.new(
        secret_key.encode("utf-8"),
        raw_label.strip().encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return f"s_{digest[:length]}"


def ingest_gtrends_csv(
    csv_path: str | Path,
    *,
    category_id: str,
    geo_code: str = "GLOBAL",
    source_id: str = "gtrends_global",
    metric_name: str = "relative_interest",
    series_key: str | None = None,
    hmac_secret: str | None = None,
    skiprows: int = 0,
) -> pd.DataFrame:
    """Convert a Google Trends-style CSV into the validated long analytical schema."""
    raw = pd.read_csv(Path(csv_path), skiprows=skiprows)
    if raw.shape[1] < 2:
        raise ValueError("Expected at least a date column and one value column.")

    date_col, val_col = raw.columns[0], raw.columns[1]
    series_ref = series_key or str(val_col)
    series_id = pseudonyms_series_id(series_ref, secret_key=hmac_secret)

    records: list[dict[str, object]] = []
    for _, row in raw.iterrows():
        raw_val = row[val_col]
        text_val = str(raw_val).strip() if pd.notna(raw_val) else ""

        if text_val == "" or text_val.lower() in {"na", "nan", "null"}:
            value_raw = None
            status = "missing_period"
        elif text_val.startswith("<"):
            value_raw = None
            status = "censored_low_vol"
        else:
            numeric = pd.to_numeric(text_val.rstrip("%"), errors="coerce")
            if pd.isna(numeric):
                value_raw = None
                status = "missing_period"
            else:
                value_raw = float(numeric)
                status = "observed"

        records.append(
            {
                "date": row[date_col],
                "geo_code": geo_code,
                "source_id": source_id,
                "category_id": category_id,
                "metric_name": f"{metric_name}:{series_id}",
                "value_raw": value_raw,
                "coverage_status": status,
            }
        )

    out = pd.DataFrame(records)
    validate_long_schema(out)
    assert set(out["coverage_status"]).issubset(VALID_COVERAGE_STATUSES)
    return out