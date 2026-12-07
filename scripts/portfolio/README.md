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
