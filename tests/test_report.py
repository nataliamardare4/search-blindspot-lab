from pathlib import Path
import pandas as pd

from src.report import build_regime_report


def test_build_regime_report_creates_outputs_without_raw_sum(tmp_path: Path):
    dates = pd.date_range("2026-01-01", periods=4, freq="MS")

    df_global = pd.DataFrame(
        {
            "date": dates,
            "geo_code": ["GLOBAL"] * 4,
            "source_id": ["gtrends_global"] * 4,
            "category_id": ["search_demand_shift"] * 4,
            "metric_name": ["s_test000001"] * 4,
            "value_raw": [50.0, 50.0, 50.0, 65.0],
            "coverage_status": ["observed"] * 4,
        }
    )
    df_sec = pd.DataFrame(
        {
            "date": dates,
            "geo_code": ["IT"] * 4,
            "source_id": ["gtrends_secondary"] * 4,
            "category_id": ["search_demand_shift"] * 4,
            "metric_name": ["s_test000001"] * 4,
            "value_raw": [50.0, 50.0, 50.0, 35.0],
            "coverage_status": ["observed"] * 4,
        }
    )

    g_csv = tmp_path / "global.csv"
    s_csv = tmp_path / "sec.csv"
    out_md = tmp_path / "regime_comparison.md"
    out_csv = tmp_path / "summary.csv"

    df_global.to_csv(g_csv, index=False)
    df_sec.to_csv(s_csv, index=False)

    result = build_regime_report(g_csv, s_csv, out_md, out_summary_csv=out_csv)

    assert result == out_md
    assert out_md.exists()
    assert out_csv.exists()

    md_text = out_md.read_text(encoding="utf-8")
    assert "s_test000001" in md_text
    assert "never" in md_text

    summary = pd.read_csv(out_csv)
    assert len(summary) == 1
    assert summary.loc[0, "n_periods"] == 4
    assert summary.loc[0, "n_divergences"] >= 1
