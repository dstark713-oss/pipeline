# Portfolio review runner

One entry point for portfolio-level diagnostics. Does not refresh source datasets, execute trades, rerun the completed RS validation, or modify Ridge.

## Run

From repository root, using the project's Python environment:

```powershell
python scripts/portfolio/run.py
```

Reads:
- `data/processed/top50/top50_panel.parquet`
- `docs/tools/rs_ru_stocks/latest.md` (current quant nomination ranks; consumed as-is)
- adjusted SQLite history for trailing returns and 252-session historical risk diagnostics
- committed global macro/fundamental research documents for interpretive context

Writes:
- tracked report: `docs/portfolio/latest.md`
- local machine output: `data/output/portfolio_review/latest.json` (do not commit)

Dependencies: pandas, numpy, pyarrow (for Parquet), already used by the research pipeline.

## Quant and historical risk

The existing RS validation is completed upstream and is not recalculated by this runner. Current RS/Ridge ranks are used only to nominate candidates. The runner reports 252-session return, annualized volatility, downside deviation, maximum drawdown, correlation with SBER, and a pairwise correlation/annualized covariance matrix from adjusted closes. These are historical diagnostics, not forecasts or a complete portfolio stress model; current positions and futures are still required before sizing.

## Scope intentionally minimal

- Does not retrain or alter Ridge, its OOS folds, features or degradation monitor.
- Does not claim SBLB bond-return/curve data exists in the equity panel.
- Does not fabricate CoE or SBER fair value. SBER bridge is identified as the next required valuation calculation.
- Historical 5% / 5% / residual SBMM weights are shown only as the last reported initial loading reference, not as targets or sizing rules. The 5% heuristic is retired.
- No fixed percentage, equal-weight rule or rank-to-weight mapping is used. Position size must follow marginal expected return, portfolio covariance/stress, liquidity and margin constraints.
- No orders or allocation changes.


## Historical Ridge / RS agreement test (hypothesis 1A)

Run after the Ridge OOS artifact audit has passed:

\`\`\`powershell
python -m unittest scripts.portfolio.test_ridge_1a_unit -v
python scripts/portfolio/test_ridge_1a.py
\`\`\`

The runner reads the existing Stage 4 per-security OOS Ridge predictions, Stage 2 frozen RS 240/60 ranks, the PIT TOP50 panel and adjusted-price SQLite database. It reconstructs the Stage 1 H20 labels to verify every stored Target B percentile and calculate the primary H20 relative-log-return outcome.

It partitions each signal-date common complete-case cohort into BOTH, RS-only, Ridge-only and neither. The two primary paired contrasts are BOTH minus RS-only and BOTH minus Ridge-only. Inference uses Newey-West with 20-session lags and a circular 20-session block bootstrap performed separately within each chronological fold.

Output:
- Tracked report: \`docs/portfolio_management/ridge_1a_hypothesis_test_2026-12-08.md\`

The runner excludes final_lockbox, does not retrain or modify Ridge, and writes no machine artifacts. The result is historical selector evidence only; it is not a portfolio construction or sizing instruction.
