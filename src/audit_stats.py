from __future__ import annotations

import pandas as pd

from src.normalize import validate_long_schema


def build_coverage_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize coverage_status shares by source_id and geo_code."""
    validate_long_schema(df)
    counts = (
        df.groupby(["source_id", "geo_code", "coverage_status"], dropna=False)
        .size()
        .unstack(fill_value=0)
    )
    totals = counts.sum(axis=1).replace(0, 1)
    shares = counts.div(totals, axis=0).round(3)
    shares.columns = [f"share_{col}" for col in shares.columns]
    return shares.reset_index()


def compute_rolling_regime(df: pd.DataFrame, *, window: int = 3) -> pd.DataFrame:
    """Compute within-group rolling mean on observed rows only."""
    validate_long_schema(df)
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"])
    out["value_raw"] = pd.to_numeric(out["value_raw"], errors="coerce")
    out = out.sort_values("date")

    group_cols = ["source_id", "geo_code", "category_id", "metric_name"]
    out["rolling_mean_obs"] = float("nan")

    for _, grp in out.groupby(group_cols, dropna=False):
        obs_mask = grp["coverage_status"] == "observed"
        if obs_mask.sum() == 0:
            continue
        rolled = (
            grp.loc[obs_mask, "value_raw"]
            .rolling(window=window, min_periods=1)
            .mean()
        )
        out.loc[rolled.index, "rolling_mean_obs"] = rolled

    return out


def compute_pairwise_rank_corr(
    df: pd.DataFrame,
    *,
    category_id: str,
    geo_code: str = "GLOBAL",
    min_overlap: int = 12,
) -> pd.DataFrame:
    """Cautious Spearman rank correlation across aligned dates within one geo/category."""
    validate_long_schema(df)
    sub = df[
        (df["category_id"] == category_id)
        & (df["geo_code"] == geo_code)
        & (df["coverage_status"] == "observed")
    ].copy()
    sub["date"] = pd.to_datetime(sub["date"])

    piv = sub.pivot_table(
        index="date",
        columns="source_id",
        values="value_raw",
        aggfunc="mean",
    )

    rows: list[dict[str, object]] = []
    sources = list(piv.columns)
    for i, s1 in enumerate(sources):
        for s2 in sources[i + 1 :]:
            pair = piv[[s1, s2]].dropna()
            n_obs = len(pair)
            rho = (
                pair[s1].rank().corr(pair[s2].rank(), method="pearson")
                if n_obs >= 2
                else float("nan")
            )
            rows.append(
                {
                    "geo_code": geo_code,
                    "category_id": category_id,
                    "source_a": s1,
                    "source_b": s2,
                    "n_overlap": n_obs,
                    "spearman_rho": round(float(rho), 4) if pd.notna(rho) else None,
                    "caution_flag": "low_overlap_or_autocorr_risk" if n_obs < min_overlap else "check_autocorr",
                }
            )
    return pd.DataFrame(rows)