import pandas as pd
import pytest

from src.compare import (
    assert_separate_perimeters,
    compare_regimes_side_by_side,
    summarize_regime_divergence,
)


def _sample_df(source_id: str, geo_code: str, regimes: list[str]) -> pd.DataFrame:
    dates = pd.date_range("2026-01-01", periods=len(regimes), freq="MS")
    return pd.DataFrame(
        {
            "date": dates,
            "source_id": [source_id] * len(regimes),
            "geo_code": [geo_code] * len(regimes),
            "metric_name": ["s_e5b1fd50e7b1"] * len(regimes),
            "value_raw": [80.0 + i for i in range(len(regimes))],
            "regime": regimes,
        }
    )


def test_compare_regimes_side_by_side_and_divergence_summary():
    left = _sample_df("gtrends_global", "GLOBAL", ["flat", "expansion", "contraction"])
    right = _sample_df("gtrends_secondary", "IT", ["flat", "contraction", "contraction"])

    merged = compare_regimes_side_by_side(left, right)
    assert "value_raw" not in merged.columns
    assert list(merged["regime_diverges"]) == [False, True, False]

    summary = summarize_regime_divergence(merged)
    assert summary.loc[0, "n_periods"] == 3
    assert summary.loc[0, "n_divergences"] == 1
    assert summary.loc[0, "divergence_rate"] == pytest.approx(1 / 3, abs=1e-3)


def test_assert_separate_perimeters_rejects_same_perimeter():
    left = _sample_df("gtrends_global", "GLOBAL", ["flat", "flat"])
    right = _sample_df("gtrends_global", "GLOBAL", ["flat", "expansion"])

    with pytest.raises(ValueError, match="perimetri identici"):
        assert_separate_perimeters(left, right)
