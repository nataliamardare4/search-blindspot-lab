import pandas as pd

from src.context_adapter import build_unavailable_context_frame


def test_build_unavailable_context_frame_schema_and_nans():
    dates = ["2026-01-01", "2026-02-01"]
    df = build_unavailable_context_frame(dates=dates)

    expected_cols = [
        "date",
        "geo_code",
        "source_id",
        "category_id",
        "metric_name",
        "value_raw",
        "coverage_status",
    ]
    assert list(df.columns) == expected_cols
    assert len(df) == 2
    assert df["value_raw"].isna().all()
    assert (df["coverage_status"] == "unavailable_by_design").all()
