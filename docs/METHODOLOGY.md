# Methodology & Governance

This document defines the non-negotiable methodological, ethical, and technical rules for `search-blindspot-lab`.

## 1. Abstract Public Taxonomy & Privacy-Preserving Hashing
- **Public repository policy:** No coded terms, slang lists, or sensitive trigger keywords are ever committed or published in this repository.
- **Macro-categories:** All public schemas, configs (`config/taxonomy.yml`), and outputs reference abstract category IDs only (`clinical_terms`, `body_metrics`, `coded_cues_abstract`, `help_resources`).
- **Private-to-public mapping:** When real queries or tags are audited locally to construct aggregated series, raw strings must remain outside version control (e.g., in gitignored local files). In public tables, any series-level identifier must be replaced by either an opaque ID (`series_001`) or a **keyed/salted hash** (`HMAC-SHA256`) using a local secret key never committed to Git. Plain unsalted hashes of common words are discouraged because they can be dictionary-reversed.

## 2. Anti-Aggregation Rule (Cross-Source Guardrail)
- **No raw cross-source sums or averages:** `value_raw` from different `source_id` values (e.g., Google Trends `0-100` relative index vs. YouTube/TikTok public metadata counts vs. institutional reports) **must never** be added, averaged, or directly compared on raw scales.
- **Enforcement:** Any aggregation must be strictly grouped within `(source_id, geo_code, category_id, metric_name)`. This constraint is enforced in code via `assert_no_cross_source_raw_sum` in `src/normalize.py`.
- **Allowed comparisons:** Relative trends normalized within each source (`value_index_100`, `value_zscore`), rolling regime checks, and cautious rank correlations (`Spearman`) computed only on aligned dates with overlapping temporal granularity.

## 3. Blind-Spot Taxonomy (`coverage_status`)
Every row in the long-format analytical table must explicitly declare its coverage state instead of replacing missingness with `0`:

| Status | Meaning | Analytical Treatment |
| :--- | :--- | :--- |
| `observed` | Valid public data point observed for the period and source | Included in within-group normalization and rolling checks |
| `censored_low_vol` | Source suppresses values below a minimum volume threshold | Kept as `NaN` in index/z-score; flagged in coverage matrix |
| `unavailable_by_design` | Data does not exist publicly by platform design (e.g., private AI chat prompts, age-filtered search volumes) | Kept as `NaN`; explicitly reported as a structural blind spot |
| `missing_period` | Expected period is absent from the snapshot or export | Kept as `NaN`; excluded from overlap counts |

## 4. Three-Tier Verdict Standard
Every audit note, notebook summary, and finding must separate conclusions into three explicit tiers:

1. **Observed:** Strictly what is directly measured in the public series (direction, coverage share, regime shift, or overlap count).
2. **Consistent with hypothesis:** Patterns compatible with competing explanations (e.g., zero-click search/AI Overviews, migration toward short-form video, or moderation changes) without claiming proof of causality.
3. **Unverifiable:** Questions that cannot be resolved from public data alone (e.g., private LLM prompt volumes or hidden algorithmic suppression).