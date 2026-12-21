# Search Blindspot Lab

Methodological repository to audit search trend shifts at a **global** scale across public sources while explicitly accounting for **blind spots** (private AI prompts, zero-click responses, platform moderation, and non-comparable scales).

> **Scope & Ethics Note:** This project does **not** publish coded terms, slang lists, or trigger keywords, and does **not** fabricate query volumes for AI assistants, TikTok, or YouTube.

## Core Questions
- Is a decline in relative search indices specific to a topic or part of broader visibility and click-out shifts?
- Where are **coverage gaps** (`unavailable_by_design`, `censored_low_vol`, `missing_period`) concentrated across regions and platforms?
- Which comparisons are statistically defensible (within-source normalization, rank correlation, changepoint audits) and which are invalid (cross-source raw sums)?

## Planned Structure
- `config/taxonomy.yml` — Abstract category IDs only (no sensitive term lists).
- `data/registry/sources.csv` — Source metadata, access type, geo scope, and known bias.
- `data/raw/` — Dated exports and reference snapshots (no aggressive scraping).
- `data/interim/` — Normalized long-format tables with explicit coverage flags.
- `src/normalize.py` — Per-group normalization and guardrails against cross-source raw aggregation.
- `src/audit_stats.py` — Missingness matrices, rolling/regime checks, and cautious rank/lag audits.
- `tests/test_normalize.py` — Automated checks for schema, missingness, and anti-sum rules.
- `notebooks/01_global_blindspot_audit.ipynb` — Exploratory audit and hypothesis ledger.
- `docs/METHODOLOGY.md` — Governance rules, limitations, and causality verdict template.

## Non-Comparability Rules
- **No raw cross-source sums:** `value_raw` from different platforms/scales cannot be added together.
- **No proxy-as-fact:** public video metadata, visibility reports, and institutional snapshots remain distinct from search indices.
