# Target B + Ridge H20 — Direct Portfolio Risk Test

**Status:** implementation specification, frozen before the real-data run  
**Date:** 2026-12-06  
**Scope:** direct portfolio-path evaluation of the supported Level 1 selector. No regime overlay, no sizing model, no parameter search.

## 1. Question

What happens to capital if the OOS Target B + Ridge H=20 ranking is traded directly, with realistic signal timing, overlapping 20-session holding vintages, and explicit transaction-cost sensitivity?

This is an economic risk test, not a second selector significance test and not a production trading system.

## 2. Frozen model and sample

- Use only security-level predictions from Stage 4 `combined_model_predictions.parquet`.
- Select exactly `target=B`, `horizon=20`, `algorithm=ridge`, `fold_id in wf1..wf4`.
- `feature_spec` is the Stage 4 combined model by construction; reject unexpected duplicate prediction keys.
- Exclude `final_lockbox`. Its time window was previously inspected and is not pristine confirmation.
- The prediction is the model's estimate of future cross-sectional percentile. Select the ten highest predictions per formation date; ties break by ascending SECID.
- Never use `target_value` or any future outcome in portfolio construction.
- Use only formation dates with a complete 20-session holding/exit path available in the source calendar. Drop right-censored final signals and report the count.

## 3. Execution and holding protocol

- Features and predictions are formed after the close of session t.
- Execute at adjusted open of t+1. No same-close execution.
- Each daily signal creates one equal-weight TOP10 vintage.
- Execute the vintage at the next source-session open and hold its actual share quantities without intra-vintage rebalancing for 20 open-to-open intervals. Exit at the open after the 20th interval.
- Each new vintage receives up to 1/20 of current pre-trade NAV, limited by available cash. This creates up to 20 overlapping buy-and-hold vintages without borrowing or leverage. Initial capital ramps from cash over the first 20 signal sessions.
- If a signal date has no valid prediction set, no vintage is opened and its 1/20 allocation remains cash; do not redistribute it.
- The portfolio is long-only, unlevered, without stops or discretionary intervention.
- Charge costs on actual buys and sells. If a selected name has no executable open at entry, leave that name's slice in cash and do not redistribute it.
- At vintage expiry, sell every position with an executable open. A holding without an executable open remains locked and is retried on subsequent sessions; report locked/stale exposure until it can be sold or is terminally written off 60 source sessions after its last valid open, following the established source-data policy.

## 4. Benchmarks

All strategies use the same OOS signal dates, execution timing, 20-vintage holding protocol, source calendar, marking policy, and cost scenarios:

1. **Ridge TOP10:** top ten by OOS Target B + Ridge H20 prediction.
2. **Frozen RS TOP10:** top ten by `reference_rs_240_60_rank`, using the same complete-case prediction cohort on each date.
3. **PIT TOP50 equal-weight:** equal-weight the full formation-date PIT cohort (up to 50 names); one 1/20 vintage per signal date.
4. **Cash at zero:** reference floor only, not a proxy for SBMM yield.

The RS comparator is a matched, frozen ranking baseline. The PIT TOP50 comparator measures broad market exposure. Do not interpret either as a guaranteed investable benchmark.

## 5. Price and cost assumptions

- Use the existing adjusted SQLite database, table `adjusted_daily_bars`, read-only.
- Execute and mark at `adjusted_open`; use the established board-resolution policy (complete adjusted OHLC preferred, then TQBR, then EQBR).
- Exclude the established 2022-02-28 through 2022-03-23 suspension interval from the source calendar.
- Adjusted prices reflect the source's corporate-action scale adjustments but do not reinvest cash dividends. Results are not total returns.
- Run one-way transaction-cost sensitivities of 0, 5, 10, 25 and 50 bps on every buy and sell notional. The 10 bps case is a reference scenario, not a claim about the user's actual broker costs.
- No market-impact or capacity model is possible without a portfolio capital amount and executable order-book/ADV assumptions. Report this limitation; do not invent capacity.

## 6. Required risk outputs

For gross and every net-cost scenario, report:
- Total return, CAGR, annualized volatility, Sharpe (zero risk-free reference), Sortino.
- Maximum drawdown and longest time below prior NAV peak.
- Worst single session; worst rolling 20- and 60-session compounded returns.
- Daily 95%/99% VaR and CVaR.
- Average and maximum gross exposure, cash share, stale/locked exposure.
- Annualized and cumulative turnover, total costs, executed trade count and trade days.
- Average effective number of holdings and maximum single-name weight.
- Number of signal dates, executable dates, omitted right-censored dates, and price-coverage/stale statistics.
- Risk is measured daily at adjusted opens (open-to-open); intraday drawdowns and intraday liquidation paths are outside this test.

## 7. Implementation checks

Fail closed on:
- Missing source artifacts or required columns.
- Duplicate prediction or feature keys.
- Unexpected model task, horizon, algorithm, or fold IDs.
- Missing matched RS score for a model prediction row.
- A formation date absent from the source calendar.
- Fewer than ten finite model predictions on a signal date.
- Invalid/non-positive execution prices must never be treated as fills: the selected name's entry slice remains cash, and an expired holding without a valid open remains locked.
- Target weights above 100%, negative cash beyond numerical tolerance, or non-finite NAV.

Synthetic tests cover deterministic TOP10 ranking, next-open entry and exact H-session exit timing, missing vintages and unexecutable entry slices remaining cash, transaction-cost accounting, stale-price locked exits and retry, terminal write-off, and risk metric calculations.


## 8. Run and outputs

From the repository root:

```powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.stock_picking.tests.test_portfolio_test -v
python -m scripts.experiments.stock_picking.cli.evaluate_ridge_portfolio
```

The runner reads existing local Stage 4 predictions, Stage 2 features, the PIT panel and adjusted-price SQLite read-only. It does not rebuild earlier stages. Local machine outputs are written to `data/interim/stock_picking/portfolio_test/`; the human-readable report is written to `docs/research/models/results/stock_picking/RIDGE_H20_PORTFOLIO_TEST_REPORT.md`. Commit only the Markdown report after inspecting it. Do not commit generated Parquet/CSV/JSON outputs.

## 9. Interpretation boundary

A good backtest does not authorize live trading. A poor one is still useful: it quantifies how much turnover, drawdown, tail loss, and execution friction can destroy a selector that looked statistically strong. No tuning of holding period, top-N, vintage weights, or thresholds is allowed after seeing the result. Any amended portfolio design is a new experiment.
