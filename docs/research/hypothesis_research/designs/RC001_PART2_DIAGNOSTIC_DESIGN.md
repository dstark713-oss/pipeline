# RC-001 Part 2.1: Missingness and source-coverage diagnostic

## Question

Why are Part 2 portfolio paths incomplete, and why do fewer than the expected number of rebalance dates produce portfolios? Separate missing signal dates, held-security return gaps caused by PIT-panel membership boundaries, and genuinely unavailable/invalid adjusted source prices.

This is an implementation/data-contract diagnostic only. It does not change the Part 2 grid or calculate alternative performance metrics.

## Inputs and source contract

- PIT panel: `data/processed/top50/top50_panel.parquet`.
- Full adjusted source: `data/processed/moex_daily_adjusted.sqlite`, table `adjusted_daily_bars`.
- Approved boards: TQBR/EQBR; prefer a row with all adjusted OHLC fields valid, then TQBR, then EQBR, matching `scripts/dataset/05_build_top50_panel.py`.
- Excluded tickers and suspension dates follow the panel builder.
- Trading calendar: ordered unique dates in the panel. No dates are synthesized.

## Diagnostics

1. Reconstruct the exact scheduled rebalance dates for H=5/20/60 using Part 2 index positions.
2. For each scheduled date report signal existence, PIT member count, available panel bars, and valid 60-session RV names. Classify no-signal dates.
3. For each Part 2 variant, inspect every held-security return that invalidates a portfolio day. Check current and previous adjusted closes in the full SQLite source.
4. Classify missing returns as: valid source return hidden by PIT membership boundary; missing current source bar; missing previous source bar; invalid/non-positive source close; or panel/source inconsistency.
5. Aggregate invalid portfolio-days and missing security-day observations by horizon, capital mode, exclusion fraction, and reason. List securities most often responsible.
6. Reconcile scheduled, signalled, and actually rebalanced dates.

## Safeguards

- No return is imputed; no portfolio path is repaired or recomputed.
- Source prices are used only to classify missingness.
- Panel absence alone is never treated as proof of a missing market bar.
- The full source database is required. If unavailable, fail clearly.
- No threshold selection, strategy optimization, or live allocation output.
