# RC-001 Part 2: Portfolio application of cross-sectional volatility filtering

## Research question

How do historical portfolio-path diagnostics change as progressively larger portions of the highest-realized-volatility securities are excluded from the PIT TOP50 cross-section? Does the observed effect differ when excluded capital remains in cash versus being redistributed among retained securities?

This is a downstream application diagnostic motivated by Part 1. It is not a test of predictive forecasting skill and does not authorize an allocation rule.

## Frozen design

- PIT eligibility source: `data/processed/top50/top50_panel.parquet`; full price/return source: `data/processed/moex_daily_adjusted.sqlite`, table `adjusted_daily_bars`.
- Formation RV: square root of the sum of squared adjacent-session log returns over 60 market sessions ending at signal close t, calculated from full adjusted history including the source warm-up period.
- Cross-section: PIT TOP50 members at t with a valid adjusted close at t and a valid 60-session RV from full adjusted history. PIT membership gates eligibility only; it must not truncate a security's pre-membership price history.
- Rank: ascending percentile rank of past RV; highest-RV names are removed first.
- Exclusion fractions: top 20%, 40%, 60%, 80%, using ceiling to obtain an integer count.
- Horizons: 5, 20, 60 sessions. Rebalance and recompute cross-sectional ranks after each non-overlapping holding period.
- Baseline: equal-weight all eligible PIT TOP50 securities, separately for each horizon.
- Signal timing: signal after close t; returns accrue from t+1 through t+H. Weights are fixed during the holding period.
- Capital treatment:
  1. Cash: retained names keep their original equal-weight capital share; excluded capital remains in zero-yield cash.
  2. Redistribution: retained names are equal-weighted to 100% invested.
- Rebalance turnover: one-way turnover (half the sum of absolute weight changes); first formation turnover is reported as initial deployment.
- Metrics: CAGR, maximum drawdown, annualized volatility, Sharpe with zero risk-free rate, Calmar, average cash/invested weight, turnover, and valid-day coverage.
- Gross simulation: zero cash return; no fees or slippage. Turnover is diagnostic only.
- Holding returns: calculated from full adjusted history for all held securities, even after they leave PIT TOP50. Missing returns: no forward fill, gap bridging, or ex-post renormalization. If any held security lacks a valid adjacent-session return in the full source, that portfolio day is invalid. Path-dependent metrics are withheld unless the simulated path is complete.
- No stop losses, ML, parameter tuning, threshold optimization, or live-trading recommendations.

## Interpretation

Cash variants isolate the effect of reducing risky exposure (with the explicit opportunity-cost caveat of zero cash yield). Redistribution variants isolate changes in cross-sectional composition at full nominal exposure. Results must be compared with the horizon-matched unfiltered baseline.

The 20/40/60/80% grid is an exploratory dose-response curve, not a threshold-selection procedure. No “best” threshold is promoted from this run. Historical path metrics do not establish causal risk reduction or forecast skill.

## Implementation

Modular implementation lives in `scripts/experiments/rc001/part2/`. The source loader applies the TOP50 builder's adjusted OHLC board selection: prefer a fully valid OHLC row, then TQBR, then EQBR. The 2004 source warm-up contributes to the first 60-session RV calculations; portfolio simulation begins at the first PIT panel date. User-run outputs are written to `docs/research/hypothesis_research/results/rc001/RC001_PART2_REPORT.md` and compact CSVs.
