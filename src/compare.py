from __future__ import annotations

import pandas as pd


def assert_separate_perimeters(
    df_left: pd.DataFrame,
    df_right: pd.DataFrame,
    left_label: str = "left",
    right_label: str = "right",
) -> None:
    """Garantisce che i due frame rappresentino perimetri distinti e non aggregabili per somma."""
    for name, df in ((left_label, df_left), (right_label, df_right)):
        if df.empty:
            raise ValueError(f"Dataset '{name}' vuoto: impossibile confrontare i regimi.")
        for col in ("source_id", "geo_code"):
            if col not in df.columns:
                raise KeyError(f"Colonna obbligatoria mancante in '{name}': {col}")
            if df[col].nunique(dropna=False) != 1:
                raise ValueError(
                    f"Dataset '{name}' contiene più valori in '{col}'; "
                    "filtra un singolo perimetro prima del confronto."
                )

    left_key = (df_left["source_id"].iloc[0], df_left["geo_code"].iloc[0])
    right_key = (df_right["source_id"].iloc[0], df_right["geo_code"].iloc[0])
    if left_key == right_key:
        raise ValueError(
            f"Impossibile confrontare perimetri identici ({left_key}): "
            "servono due fonti o aree geografiche distinte."
        )


def compare_regimes_side_by_side(
    df_left: pd.DataFrame,
    df_right: pd.DataFrame,
    left_suffix: str = "_global",
    right_suffix: str = "_secondary",
) -> pd.DataFrame:
    """Allinea due dataset già arricchiti con `regime` su (date, metric_name) senza sommare value_raw."""
    assert_separate_perimeters(df_left, df_right)

    left = df_left.copy()
    right = df_right.copy()
    left["date"] = pd.to_datetime(left["date"], errors="coerce")
    right["date"] = pd.to_datetime(right["date"], errors="coerce")

    merged = left.merge(
        right,
        on=["date", "metric_name"],
        suffixes=(left_suffix, right_suffix),
        how="inner",
    )

    reg_left = f"regime{left_suffix}"
    reg_right = f"regime{right_suffix}"
    if reg_left in merged.columns and reg_right in merged.columns:
        merged["regime_diverges"] = merged[reg_left] != merged[reg_right]

    return merged.sort_values(["metric_name", "date"]).reset_index(drop=True)


def summarize_regime_divergence(merged: pd.DataFrame) -> pd.DataFrame:
    """Sintetizza per serie pseudonimizzata il numero di osservazioni e i mesi di divergenza."""
    if merged.empty:
        return pd.DataFrame(columns=["metric_name", "n_periods", "n_divergences", "divergence_rate"])

    rows = []
    for metric, grp in merged.groupby("metric_name", dropna=False):
        n_periods = len(grp)
        n_div = int(grp["regime_diverges"].sum()) if "regime_diverges" in grp.columns else 0
        rows.append(
            {
                "metric_name": metric,
                "n_periods": n_periods,
                "n_divergences": n_div,
                "divergence_rate": round(n_div / n_periods, 4) if n_periods else 0.0,
            }
        )
    return pd.DataFrame(rows).sort_values("metric_name").reset_index(drop=True)
