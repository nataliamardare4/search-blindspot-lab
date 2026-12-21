from __future__ import annotations

import pandas as pd

REQUIRED_COLUMNS = {
    "date",
    "geo_code",
    "source_id",
    "category_id",
    "metric_name",
    "value_raw",
    "coverage_status",
}

VALID_COVERAGE_STATUSES = {
    "observed",
    "censored_low_vol",
    "unavailable_by_design",
    "missing_period",
}


class CrossSourceAggregationError(ValueError):
    """Raised when code attempts to sum or aggregate raw values across sources."""


def validate_long_schema(df: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    invalid_status = set(df["coverage_status"].dropna().unique()) - VALID_COVERAGE_STATUSES
    if invalid_status:
        raise ValueError(f"Invalid coverage_status values: {sorted(invalid_status)}")


def assert_no_cross_source_raw_sum(df: pd.DataFrame, *, operation: str = "sum") -> None:
    """Guardrail against summing or averaging value_raw across distinct sources."""
    if "source_id" not in df.columns or "value_raw" not in df.columns:
        return
    if df["source_id"].nunique(dropna=True) > 1:
        raise CrossSourceAggregationError(
            f"Refusing cross-source '{operation}' on value_raw across incompatible scales."
        )


def compute_safe_source_totals(df: pd.DataFrame) -> pd.DataFrame:
    """Example of allowed aggregation: strictly grouped per source_id and geo_code."""
    validate_long_schema(df)
    observed = df[df["coverage_status"] == "observed"].copy()
    return (
        observed.groupby(["source_id", "geo_code", "category_id"], dropna=False)["value_raw"]
        .agg(n_obs="count", raw_sum="sum", raw_mean="mean")
        .reset_index()
    )


def normalize_within_groups(df: pd.DataFrame) -> pd.DataFrame:
    """Compute within-group relative index (base 100 on max) and z-score.

    Preserves NaN for unavailable_by_design, censored_low_vol, and missing_period.
    """
    validate_long_schema(df)
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"])
    out["value_raw"] = pd.to_numeric(out["value_raw"], errors="coerce")

    out["value_index_100"] = float("nan")
    out["value_zscore"] = float("nan")

    group_cols = ["source_id", "geo_code", "category_id", "metric_name"]
    for _, idx in out.groupby(group_cols, dropna=False).groups.items():
        mask_obs = out.loc[idx, "coverage_status"] == "observed"
        obs_idx = out.loc[idx][mask_obs].index
        if len(obs_idx) == 0:
            continue

        series = out.loc[obs_idx, "value_raw"]
        max_val = series.max()
        if pd.notna(max_val) and max_val != 0:
            out.loc[obs_idx, "value_index_100"] = (series / max_val) * 100.0

        std_val = series.std(ddof=0)
        if pd.notna(std_val) and std_val > 0:
            out.loc[obs_idx, "value_zscore"] = (series - series.mean()) / std_val

    return out