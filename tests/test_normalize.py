import math
import pandas as pd
import pytest

from src.normalize import (
    CrossSourceAggregationError,
    assert_no_cross_source_raw_sum,
    compute_safe_source_totals,
    normalize_within_groups,
)


def _sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "date": "2025-01-31",
                "geo_code": "GLOBAL",
                "source_id": "gtrends_global",
                "category_id": "body_metrics",
                "metric_name": "relative_interest",
                "value_raw": 50.0,
                "coverage_status": "observed",
            },
            {
                "date": "2025-02-28",
                "geo_code": "GLOBAL",
                "source_id": "gtrends_global",
                "category_id": "body_metrics",
                "metric_name": "relative_interest",
                "value_raw": 100.0,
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
        ]
    )


def test_blocks_cross_source_raw_sum():
    df = _sample_df()
    with pytest.raises(CrossSourceAggregationError):
        assert_no_cross_source_raw_sum(df)


def test_preserves_unavailable_by_design_as_nan():
    norm = normalize_within_groups(_sample_df())
    ai_row = norm[norm["source_id"] == "ai_visibility_proxy"].iloc[0]
    assert math.isnan(ai_row["value_index_100"])
    assert math.isnan(ai_row["value_zscore"])


def test_within_group_index_does_not_leak_across_sources():
    norm = normalize_within_groups(_sample_df())
    gt = norm[norm["source_id"] == "gtrends_global"].sort_values("date")
    assert gt["value_index_100"].tolist() == [50.0, 100.0]


def test_safe_totals_grouped_by_source():
    totals = compute_safe_source_totals(_sample_df())
    assert len(totals) == 1
    assert totals.iloc[0]["source_id"] == "gtrends_global"
    assert totals.iloc[0]["raw_sum"] == 150.0