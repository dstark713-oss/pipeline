# RC-001 Part 2: Portfolio application of cross-sectional volatility filtering

## Research question

How do historical portfolio-path diagnostics change as progressively larger portions of the highest-past-RV securities are excluded from the PIT TOP50 cross-section? Does the effect differ when excluded capital remains in cash versus being redistributed among retained securities?

This is a downstream application diagnostic motivated by Part 1. It uses past realized volatility, not a volatility forecast. It does not test forecast skill or authorize an allocation rule.

## Frozen design

- PIT eligibility source: top50_panel.parquet; full price source: adjusted_daily_bars in moex_daily_adjusted.sqlite.
- Formation RV: square root of the sum of squared adjacent-observation log returns over 60 sessions ending at signal close t, calculated from full adjusted history including source warm-up.
- Cross-section: PIT TOP50 members at t with a valid adjusted close at t and a valid 60-session RV.
- Rank: ascending percentile rank of past RV; highest-RV names are removed first.
- Exclusion fractions: top 20%, 40%, 60%, 80%, using ceiling to obtain an integer count.
- Horizons: 5, 20, 60 sessions. Rebalance and recompute cross-sectional ranks after each non-overlapping holding period.
- Baseline: equal-weight all eligible PIT TOP50 securities, horizon matched.
- Signal timing: after close t; returns accrue t+1 through t+H.
- Capital treatment:
  1. Cash: retained names keep their proportional share of original capital; excluded capital remains in zero-yield cash.
  2. Redistribution: retained names are equal-weighted to 100% invested.
- Holdings are quantities, not constant daily weights: security market values drift with their realized returns inside a holding period. Target weights are reset only on a scheduled rebalance with a valid new signal.
- If a scheduled rebalance has no valid signal, existing holdings and cash are carried forward unchanged. Before the first valid signal, capital remains in cash.
- Turnover is one-way turnover based on actual pre-rebalance weights, including cash.
- Gross diagnostic: zero cash return; no fees or slippage. Turnover is reported but not charged.

## Price and event assumptions

- The market calendar is the approved TQBR/EQBR calendar with the configured market-wide suspension interval excluded.
- On a session without a valid security bar, mark the position at its last valid adjusted close. The marked daily return is zero.
- When a valid bar resumes, calculate the return from the last observed close, capturing the cumulative move across the pause.
- Infer a terminal disappearance only when the last valid bar is followed by at least 60 market sessions without a later valid bar before sample end. Mark the position to zero on the 60th missing session, producing a -100% security return. This is a reproducible zero-recovery proxy, not an official delisting event feed.
- If a later valid bar exists, treat the earlier gap as a trading pause, not a delisting.
- PIT membership gates formation eligibility only. Full adjusted history supplies RV and holding prices after PIT exit.
- No ex-post redistribution of missing positions.

## Metrics and interpretation

Report CAGR, maximum drawdown, annualized volatility, Sharpe (zero RF), Calmar, average cash/invested weight, turnover, valid-day coverage, stale-price exposure and inferred-delisting exposure.

Cash variants isolate reducing risky exposure; redistribution variants isolate changes in cross-sectional composition at full nominal exposure. Compare each with the horizon-matched unfiltered baseline.

The 20/40/60/80% grid is an exploratory dose-response curve, not a threshold-selection procedure. Past-RV filtering is not a forecast. These results cannot answer whether predicted volatility adds value; that requires a separate walk-forward forecast experiment.
