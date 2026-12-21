import pandas as pd

from src.ingest import ingest_gtrends_csv, pseudonyms_series_id


def test_ingest_gtrends_csv_handles_censored_and_missing(tmp_path):
    csv_file = tmp_path / "trends_global.csv"
    csv_file.write_text(
        "Month,secret_query_label\n"
        "2025-01-31,75\n"
        "2025-02-28,<1\n"
        "2025-03-31,\n",
        encoding="utf-8",
    )

    df = ingest_gtrends_csv(
        csv_file,
        category_id="body_metrics",
        hmac_secret="local-test-secret",
    )

    assert len(df) == 3
    assert set(df["source_id"]) == {"gtrends_global"}
    assert set(df["geo_code"]) == {"GLOBAL"}
    assert set(df["category_id"]) == {"body_metrics"}

    statuses = df["coverage_status"].tolist()
    assert statuses == ["observed", "censored_low_vol", "missing_period"]

    assert df.loc[0, "value_raw"] == 75.0
    assert pd.isna(df.loc[1, "value_raw"])
    assert pd.isna(df.loc[2, "value_raw"])

    # L'etichetta grezza non deve comparire in chiaro nel metric_name
    assert all("secret_query_label" not in m for m in df["metric_name"])


def test_pseudonyms_series_id_is_deterministic_and_keyed():
    id_a = pseudonyms_series_id("query_alpha", secret_key="key-1")
    id_b = pseudonyms_series_id("query_alpha", secret_key="key-1")
    id_other_key = pseudonyms_series_id("query_alpha", secret_key="key-2")
    id_no_key = pseudonyms_series_id("query_alpha", secret_key=None)

    assert id_a == id_b
    assert id_a != id_other_key
    assert id_no_key == "series_anon"
    assert "query_alpha" not in id_a
    