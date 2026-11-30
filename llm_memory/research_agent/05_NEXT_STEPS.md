# Research Agent — Next Steps

## Current stage: RC-001 Part 2 corrected full-history run

The Part 2 source contract has been corrected. Run from repository root:

```bash
python -m scripts.experiments.rc001.part2.run
```

The runner reads PIT eligibility from `data/processed/top50/top50_panel.parquet` and full adjusted prices/returns from `data/processed/moex_daily_adjusted.sqlite`.

After execution, push:
- `docs/research/hypothesis_research/results/rc001/RC001_PART2_REPORT.md`
- `docs/research/hypothesis_research/results/rc001/portfolio_summary.csv`
- `data/interim/rc001_part2/daily_portfolio_returns.csv`
- `data/interim/rc001_part2/run_metadata.json`

Review sequence:
1. Confirm signal counts and valid-day coverage increase materially relative to the pre-fix run.
2. Confirm all holding returns are computed from full source history, including after PIT exit.
3. Inspect any remaining invalid days; they must correspond to genuine missing/invalid adjacent source prices.
4. Only then interpret CAGR, drawdown, volatility, Sharpe, Calmar, cash/invested weights and turnover.
5. Keep the 20/40/60/80% grid exploratory; do not select a threshold or produce a trading rule.

Do not reopen DM-001 or start RC-001 Part 3 before this corrected Part 2 run is reviewed.
