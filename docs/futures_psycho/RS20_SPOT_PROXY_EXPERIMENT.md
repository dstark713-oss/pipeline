# H-FP-001: RS20 spot-proxy experiment

## Scope and frozen design

- Spot/underlying proxy research only. Not a futures backtest, executable FORTS PnL, or live signal.
- One combined cross-asset ranking pool; RS lookback 20 observations; LONG-only top 3.
- Holding horizons H1-H5, measured in each instrument's observed rows.
- Primary statistic: cross-sectional Spearman Rank IC, one-sided Holm FWER 5% across H1-H5.
- Economic comparison: equal-weight top 3 versus equal-weight full eligible universe.
- Portfolio metrics reported for every cost cell: Sharpe, Calmar, CAGR, MDD and realized volatility.
- Portfolio metrics use non-overlapping H-observation cohorts; bootstrap inference uses moving blocks.

## Stock universe must be frozen before the test

The preparation stage intersects the current MOEX ISS FORTS session securities table with observed MOEX_STOCK rows in the local Parquet panel. Multiple contract series for one underlying collapse to one stock ticker, preventing duplicate economic assets in the cross-sectional ranking. The resulting machine-readable file is the pre-run universe dictionary.

The exchange's public statement of 71 Russian single-stock futures is a count of contracts, not proof of 71 distinct underlying tickers. The operative list is the actual ISS-to-Parquet intersection. The owner explicitly approved current listing membership without historical listing reconstruction. This is a current-list snapshot, not point-in-time history.

## Costs

Commission and slippage are separate per-side stress assumptions:
- Commission: 5, 10, 15, 20 bps per side.
- Slippage: 5, 10, 15, 20, 25 bps per side.
- Full 4 x 5 grid, plus a zero-cost gross reference row for each horizon.
- Round-trip cost = 2 x (commission + slippage), from 20 to 90 bps in the stressed net surface.

These are robustness assumptions, not observed broker fees or fills.

## Run order

First freeze and inspect the universe. This step does not run statistics:

    python scripts/futures_psycho/experiments/02_run_rs20_spot_proxy.py --prepare-universe

Push the generated file data/futures_psycho/rs20_stock_universe_frozen.json for review. Only then run:

    python scripts/futures_psycho/experiments/02_run_rs20_spot_proxy.py --run

Outputs:
- data/futures_psycho/rs20_spot_proxy_results.json
- data/futures_psycho/rs20_spot_proxy_cost_grid.csv
- docs/futures_psycho/RS20_SPOT_PROXY_REPORT.md

## Limitations

1. Current ISS listing snapshot; no historical point-in-time contract membership reconstruction.
2. Spot proxy omits futures basis, roll, margin, multiplier, lot rounding and execution.
3. Commission/slippage are stress assumptions, not measured fills.
4. Instrument calendars differ; H is not certified common FORTS sessions.
5. Adjusted MOEX stock prices do not reinvest cash dividends; commodity series retain vendor proxy labels.
6. Liquidity, margin feasibility and actual contract execution are not certified.

A positive result supports only the ranking effect on the available proxy panel. It cannot authorize a futures position.


## Statistical controls

In addition to the equal-weight full-universe benchmark, each decision date receives a random TOP3 control estimated from 250 random selections without replacement. This is a diagnostic control, not a separately optimized strategy. The random-control excess is reported with the same block-bootstrap interval as the full-universe excess.


## Methodology corrections after baseline review

The first owner-run output was reviewed and retained as the original baseline snapshot. The runner was then corrected without changing the RS20 score, TOP3 selection, horizons, universe or cost grid:

- Random TOP3 is charged the same assumed round-trip cost as the selected TOP3 portfolio. Therefore TOP3-minus-random-TOP3 excess is cost-invariant; the common cost is no longer incorrectly subtracted from this relative comparison.
- Portfolio observations are now greedily purged at the cross-sectional portfolio level. After a cohort is selected, the next entry date must be on or after the latest forward endpoint among all eligible instruments in that cohort. This prevents overlapping forward windows even when instruments have missing observations and different own-row calendars.
- Annualization for portfolio metrics uses the observed mean spacing, in panel sessions, between selected cohort start dates rather than assuming exactly H sessions between every selected row.
- Bootstrap quantiles at 5% and 95% are labelled as one-sided 95% lower/upper confidence limits. They are not described as a two-sided 95% confidence interval; together they form a central 90% interval.

The corrected runner has not been executed by the assistant. The owner must rerun locally and push fresh JSON/CSV/Markdown outputs before any corrected performance interpretation. The previously reviewed output remains the uncorrected baseline and must not be overwritten in interpretation as if it were produced by the corrected method.
