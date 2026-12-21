from __future__ import annotations

import pandas as pd


def build_unavailable_context_frame(
    dates: list[str],
    geo_code: str = "GLOBAL",
    metric_name: str = "ai_visibility_proxy",
    reason: str = "unavailable_by_design",
) -> pd.DataFrame:
    """Crea righe di contesto esplicite per fonti non disponibili senza inventare valori."""
    return pd.DataFrame(
        {
            "date": pd.to_datetime(dates),
            "geo_code": [geo_code] * len(dates),
            "source_id": ["context_registry"] * len(dates),
            "category_id": ["visibility_context"] * len(dates),
            "metric_name": [metric_name] * len(dates),
            "value_raw": [float("nan")] * len(dates),
            "coverage_status": [reason] * len(dates),
        }
    )
