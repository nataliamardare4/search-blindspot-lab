# Search Blindspot Lab

`python` `pandas` `pytest` `hmac-sha256` `data-quality` `time-series`

Audit and regime-comparison toolkit for time-series search demand data with explicit privacy and integrity guardrails. Rather than training predictive models or imputing missing values, the repository separates perimeters, pseudonymizes series identifiers, and surfaces coverage gaps.

## Core Questions
- Is a decline in relative search indices specific to a topic or part of broader visibility and click-out shifts?
- Where are **coverage gaps** (`unavailable_by_design`, `censored_low_vol`, `missing_period`) concentrated across regions and platforms?
- Which comparisons are statistically defensible (within-source normalization, rank correlation, changepoint audits) and which are invalid (cross-source raw sums)?

## Why, How & Where It Applies
- **Why:** Relative search indices, zero-click responses, AI Overviews, and partial platform samples often look like demand drops when compared across mismatched perimeters.
- **How:** Register source limits and blind spots (`data/registry/sources.csv`), pseudonymize series IDs (`s_*`), classify rolling regimes within each perimeter, and audit divergences (`reports/regime_comparison.md`).
- **Where:** Data governance and privacy engineering, SEO/brand intelligence, hospitality & revenue operations, public research/policy audits, and AI visibility monitoring.

## Key Guardrails
- **HMAC-SHA256 Pseudonymization:** Series names are mapped to opaque IDs (`s_*`) using `BLINDSPOT_HMAC_SECRET` before tracking interim exports in Git.
- **No Cross-Source Raw Sums:** `assert_separate_perimeters` and `compare_regimes_side_by_side` block summing `value_raw` across distinct `source_id` or `geo_code` perimeters.
- **Explicit Coverage States:** Missing or non-public context (such as `ai_visibility_proxy`) is represented with `coverage_status="unavailable_by_design"` and `NaN` values instead of synthetic estimates.

## Repository Structure
- `src/ingest.py` & `src/normalize.py`: Ingestion and rolling regime classification.
- `src/audit_stats.py`: Audit statistics and coverage checks.
- `src/compare.py`: Side-by-side regime alignment and divergence summaries.
- `src/report.py`: Generates `reports/regime_comparison.md` and `reports/regime_divergence_summary.csv`.
- `src/context_adapter.py`: Explicit adapter for non-Trends context rows.
- `notebooks/01_global_blindspot_audit.ipynb`: End-to-end audit walkthrough and 3-line verdict.
- `tests/`: Unit tests covering ingestion, normalization, comparison guards, reporting, and context adapters.

## Observed Baseline (2021-12-01 to 2026-12-01)
- Perimeters: `gtrends_global` (`GLOBAL`) and `gtrends_secondary` (`IT`), 183 observed rows each across 3 pseudonymized series (`s_1ba4038d31c5`, `s_a1ff414c7377`, `s_e5b1fd50e7b1`).
- Divergence rates: `0.0164` (1/61), `0.0000` (0/61), and `0.2295` (14/61).

## Artifacts & Portfolio
- Regime Comparison Report: [reports/regime_comparison.md](reports/regime_comparison.md)
- Divergence Summary CSV: [reports/regime_divergence_summary.csv](reports/regime_divergence_summary.csv)
- End-to-End Audit Notebook: [notebooks/01_global_blindspot_audit.ipynb](notebooks/01_global_blindspot_audit.ipynb)
- Portfolio Showcase: [nataliamardare4.github.io](https://nataliamardare4.github.io/)

## Quickstart
```powershell
python -m pytest -v