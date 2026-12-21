from __future__ import annotations

from pathlib import Path
import pandas as pd

from src.compare import compare_regimes_side_by_side, summarize_regime_divergence


def _attach_regime(df: pd.DataFrame, window: int = 3) -> pd.DataFrame:
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"], errors="coerce")
    out = out.sort_values(["source_id", "geo_code", "metric_name", "date"]).reset_index(drop=True)

    regime_fn = None
    try:
        from src import normalize as _norm
        regime_fn = getattr(_norm, "compute_rolling_regime", None)
    except Exception:
        regime_fn = None

    if callable(regime_fn):
        parts = []
        for _, grp in out.groupby(["source_id", "geo_code", "metric_name"], dropna=False):
            parts.append(regime_fn(grp.copy()))
        out = pd.concat(parts, ignore_index=True)
    else:
        roll_mean = out.groupby(["source_id", "geo_code", "metric_name"])["value_raw"].transform(
            lambda s: s.rolling(window=window, min_periods=1).mean()
        )
        delta = out["value_raw"] - roll_mean
        out["regime"] = pd.cut(
            delta,
            bins=[-float("inf"), -5.0, 5.0, float("inf")],
            labels=["contraction", "flat", "expansion"],
        ).astype(str)

    return out


def build_regime_report(
    global_csv: Path,
    secondary_csv: Path,
    out_md: Path,
    out_summary_csv: Path | None = None,
) -> Path:
    df_global = _attach_regime(pd.read_csv(global_csv))
    df_sec = _attach_regime(pd.read_csv(secondary_csv))

    merged = compare_regimes_side_by_side(df_global, df_sec)
    summary = summarize_regime_divergence(merged)

    out_md.parent.mkdir(parents=True, exist_ok=True)
    if out_summary_csv is not None:
        out_summary_csv.parent.mkdir(parents=True, exist_ok=True)
        summary.to_csv(out_summary_csv, index=False)

    lines = [
        "# Search Blindspot Lab — Regime Comparison Report",
        "",
        "Side-by-side comparison using HMAC-pseudonymized series (`s_*`). "
        "`value_raw` is **never** summed across `source_id` or `geo_code` perimeters.",
        "",
        "## Divergence Summary",
        "",
        "| metric_name | n_periods | n_divergences | divergence_rate |",
        "|---|---:|---:|---:|",
    ]
    for row in summary.itertuples(index=False):
        lines.append(
            f"| `{row.metric_name}` | {row.n_periods} | {row.n_divergences} | {row.divergence_rate:.4f} |"
        )

    divergences = merged[merged.get("regime_diverges", False)].tail(15)
    lines.extend([
        "",
        "## Recent Regime Divergences (up to 15 rows)",
        "",
        "| date | metric_name | regime_global | regime_secondary |",
        "|---|---|---:|---:|",
    ])
    for row in divergences.itertuples(index=False):
        d_str = pd.to_datetime(row.date).strftime("%Y-%m-%d")
        lines.append(
            f"| {d_str} | `{row.metric_name}` | {row.regime_global} | {row.regime_secondary} |"
        )

    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_md
