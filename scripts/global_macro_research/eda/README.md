# Modular descriptive EDA

Run from repository root:

```powershell
python -m scripts.global_macro_research.eda.run
python -m unittest scripts.global_macro_research.eda.tests.test_eda -v
```

Reads processed SQLite read-only (requires processing version 2026-12-09-fast-pass-v4). Does not require/rebuild the decision panel: this is descriptive EDA on realized observation series, not forward-target testing. Writes seven module CSVs under data/gm_dataset/eda/ and the synthesized Data Atlas to docs/research/global_macro_trading/reports/eda/eda_atlas.md.

Six independent descriptive modules execute concurrently. Numeric reductions and rolling windows use NumPy vectorization/sliding_window_view. Continuity segments are respected for autocorrelation and rolling analyses. Cross-asset matching requires exact start/end return intervals; lead/lag shifts the common-date intersection and checks segment continuity. No fundamentals, p-values, feature selection, backtest or P&L.
