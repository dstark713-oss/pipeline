# Portfolio review runner

One entry point for the minimal portfolio-level evidence pack. Does not refresh source datasets, execute trades, or modify Ridge.

## Run

From repository root, using the project's Python environment:

```powershell
python scripts/portfolio/run.py
```

Reads:
- `data/processed/top50/top50_panel.parquet`
- `docs/tools/rs_ru_stocks/latest.md` (current quant nomination ranks)
- committed global macro/fundamental research documents for interpretive context

Writes:
- tracked report: `docs/portfolio/latest.md`
- local machine output: `data/output/portfolio_review/latest.json` (do not commit)

Dependencies: pandas, numpy, pyarrow (for Parquet), already used by the research pipeline.

## H1

Historical point-in-time cohort test: rank each formation date's available cohort using adjusted return t-240 to t-60; compare top10, cohort equal-weight and bottom10 over next 20 source sessions. Forward windows overlap. Output is descriptive, not a significance test, and excludes execution costs, liquidity, cash carry and portfolio constraints. Corporate-action/delist survivorship handling must be audited before treating as investable evidence.

## Scope intentionally minimal

- Does not retrain or alter Ridge, its OOS folds, features or degradation monitor.
- Does not claim SBLB bond-return/curve data exists in the equity panel.
- Does not fabricate CoE or SBER fair value. SBER bridge is identified as the next required valuation calculation.
- No orders or allocation changes.
