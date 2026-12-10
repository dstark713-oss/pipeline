# Modular descriptive EDA

Run from repository root:

```powershell
python -m scripts.global_macro_research.eda.run
python -m unittest scripts.global_macro_research.eda.tests.test_eda -v
```

Reads processed SQLite read-only (requires processing version 2026-12-09-fast-pass-v4). Does not require/rebuild the decision panel: this is descriptive EDA on realized observation series, not forward-target testing. Writes seven module CSVs under data/gm_dataset/eda/ and the synthesized Data Atlas to docs/research/global_macro_trading/reports/eda/eda_atlas.md.

Six independent descriptive modules execute concurrently. Numeric reductions and rolling windows use NumPy vectorization/sliding_window_view. Continuity segments are respected for autocorrelation and rolling analyses. Volatility-state labels use a lagged 63-observation realized-volatility estimate: the return being classified is excluded from its own state estimate. Cross-asset matching requires exact start/end return intervals; lead/lag shifts the common-date intersection and checks segment continuity. No fundamentals, p-values, feature selection, backtest or P&L.


## CSV review digest for the next assistant/research pass

After the six-module EDA runner has produced its seven CSV artifacts, generate a compact but analytical Markdown digest from them:

```powershell
python -m scripts.global_macro_research.eda.make_review_digest
```

Default output: `docs/research/global_macro_trading/reports/eda/eda_for_review.md`. It consolidates coverage, distribution/tails, temporal stability, return/absolute/squared ACF, matched-interval cross-asset correlations, conditional contrasts, lead/lag scan and volatility-state differences. It is intentionally a navigation/triage artifact, not statistical inference or an alpha ranking. It reads CSVs only and does not rerun EDA or touch SQLite.

Optional paths:

```powershell
python -m scripts.global_macro_research.eda.make_review_digest --input-dir data/gm_dataset/eda --report docs/research/global_macro_trading/reports/eda/eda_for_review.md
```
