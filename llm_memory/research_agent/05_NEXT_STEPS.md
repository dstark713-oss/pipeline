# Research Agent — Next Steps

## Current stage: RC-001 Part 2 marked-price and buy-and-hold rerun

The Part 2 implementation has been corrected again. Run from repository root:

    python -m scripts.experiments.rc001.part2.run

The runner reads PIT eligibility from top50_panel.parquet and full adjusted prices from moex_daily_adjusted.sqlite.

### Changes to validate

1. No-trade sessions carry the last valid adjusted close; the daily marked return is zero.
2. A resumed bar captures the cumulative price move from the last observed close.
3. A terminal disappearance is inferred only after 60 market sessions without a later valid bar in the sample; the position is marked to zero on that boundary.
4. A missing signal at rebalance preserves existing holdings; before the first signal the portfolio stays in cash.
5. Portfolio simulation now holds quantities between rebalances. Asset weights drift with prices rather than being reset implicitly every day.
6. Turnover uses actual pre-rebalance weights, including cash.
7. Daily outputs include stale-price and inferred-delisting exposure.

After execution, push:
- docs/research/hypothesis_research/results/rc001/RC001_PART2_REPORT.md
- docs/research/hypothesis_research/results/rc001/portfolio_summary.csv
- data/interim/rc001_part2/daily_portfolio_returns.csv
- data/interim/rc001_part2/run_metadata.json
- data/interim/rc001_part2/delisting_events.csv

Review sequence:
1. Confirm all 27 variants produce complete daily paths and path metrics, or inspect every remaining invalid row.
2. Reconcile stale-price and inferred-delisting counts and inspect the largest contributors.
3. Check that the delisting proxy does not classify known resumed securities as terminal.
4. Verify buy-and-hold weight drift and rebalance turnover from daily output.
5. Compare cash and redistribution variants separately against their horizon-matched baseline.
6. Keep the exclusion grid exploratory. Do not select a threshold or produce a trading rule.

RC-001 Part 2 uses past realized volatility, not predicted volatility. Only after this corrected run is reviewed should the project design the walk-forward forecast-value test needed to answer whether predicted volatility adds useful information.
