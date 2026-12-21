import pandas as pd

from src.audit_stats import (
    build_coverage_matrix,
    compute_pairwise_rank_corr,
    compute_rolling_regime,
)


def _audit_sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "date": "2025-01-31",
                "geo_code": "GLOBAL",
                "source_id": "gtrends_global",
                "category_id": "body_metrics",
                "metric_name": "relative_interest",
                "value_raw": 80.0,
                "coverage_status": "observed",
            },
            {
                "date": "2025-02-28",
                "geo_code": "GLOBAL",
                "source_id": "gtrends_global",
                "category_id": "body_metrics",
                "metric_name": "relative_interest",
                "value_raw": 60.0,
                "coverage_status": "observed",
            },
            {
                "date": "2025-03-31",
                "geo_code": "GLOBAL",
                "source_id": "gtrends_global",
                "category_id": "body_metrics",
                "metric_name": "relative_interest",
                "value_raw": 40.0,
                "coverage_status": "observed",
            },
            {
                "date": "2025-02-28",
                "geo_code": "GLOBAL",
                "source_id": "ai_visibility_proxy",
                "category_id": "body_metrics",
                "metric_name": "citation_rate",
                "value_raw": None,
                "coverage_status": "unavailable_by_design",
            },
            {
                "date": "2025-01-31",
                "geo_code": "GLOBAL",
                "source_id": "who_inst_context",
                "category_id": "body_metrics",
                "metric_name": "annual_rate",
                "value_raw": 10.0,
                "coverage_status": "observed",
            },
            {
                "date": "2025-02-28",
                "geo_code": "GLOBAL",
                "source_id": "who_inst_context",
                "category_id": "body_metrics",
                "metric_name": "annual_rate",
                "value_raw": 12.0,
                "coverage_status": "observed",
            },
            {
                "date": "2025-03-31",
                "geo_code": "GLOBAL",
                "source_id": "who_inst_context",
                "category_id": "body_metrics",
                "metric_name": "annual_rate",
                "value_raw": 14.0,
                "coverage_status": "observed",
            },
        ]
    )


def test_build_coverage_matrix_shares():
    cov = build_coverage_matrix(_audit_sample_df())
    ai_row = cov[cov["source_id"] == "ai_visibility_proxy"].iloc[0]
    assert ai_row["share_unavailable_by_design"] == 1.0


def test_compute_rolling_regime_preserves_unobserved_nan():
    rolled = compute_rolling_regime(_audit_sample_df(), window=2)
    ai_row = rolled[rolled["source_id"] == "ai_visibility_proxy"].iloc[0]
    assert pd.isna(ai_row["rolling_mean_obs"])

    gt = rolled[rolled["source_id"] == "gtrends_global"].sort_values("date")
    assert gt["rolling_mean_obs"].tolist() == [80.0, 70.0, 50.0]


def test_compute_pairwise_rank_corr_flags_low_overlap():
    corr = compute_pairwise_rank_corr(
        _audit_sample_df(),
        category_id="body_metrics",
        geo_code="GLOBAL",
        min_overlap=12,
    )
    assert len(corr) == 1
    row = corr.iloc[0]
    assert row["n_overlap"] == 3
    assert row["spearman_rho"] == -1.0
    assert row["caution_flag"] == "low_overlap_or_autocorr_risk"        