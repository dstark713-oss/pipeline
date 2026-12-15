# Stage 2 — Batch 1: US rates and cross-market volatility transmission

**Date:** 2026-12-15  
**Status:** frozen designs committed; implementation authorized  
**Parent:** [stage2_hypothesis_pool.md](stage2_hypothesis_pool.md)  
**Frozen designs:** [B1-A](../designs/stage2_b1a_frozen_design.md) · [B1-B](../designs/stage2_b1b_frozen_design.md)

## Objective

Test two distinct information channels for the Global Macro Tool. They have separate hypotheses, targets, baselines, metrics, implementations and reports.

- **B1-A:** US nominal yield changes -> future returns of NASDAQ100, S&P500 and BTC.
- **B1-B:** realized volatility of a source market -> future realized volatility of a recipient market.

Neither experiment is a causal identification exercise or a standalone trading signal. No portfolio metrics or sizing at this stage.

## B1-A — US nominal yields -> forward returns

Targets: NASDAQ100_INDEX, SP500_INDEX, BTCUSDT_SPOT. Rate markers: US13W, US5Y, US10Y.

The three yield series are nominal yields at different curve maturities, not real yields or direct measures of Fed expectations. All three are used jointly on the common eligible cohort; no silent substitution.

- H5 primary; H20 secondary.
- Rate changes use existing `feature_yield_change_bps` values.
- Availability rule: all three markers must have source age <=1 calendar day at decision timestamp 00:05 UTC on D. This is the strict previous-calendar-day cohort under the accepted `DATE_BASED_APPROXIMATION`, not certified publication-time PIT.
- Baseline: own trailing cumulative log returns over 1/5/20 valid observations.
- Extended: same baseline plus US13W/US5Y/US10Y changes.
- One OLS model; monthly expanding walk-forward; minimum 756 complete training observations; purge overlapping forward targets; matched OOS dates.
- Primary metric: OOS MSE of forward cumulative log returns. MDE: >=1% relative MSE reduction.
- Confirmatory family: three H5 target tests; Holm FWER 5%; paired circular moving-block bootstrap, 9,999 repetitions, block 40, seed 29.
- H20 is secondary and cannot rescue H5.

Selector contribution: conditional-return context for the target instrument, not BUY/SELL.

## B1-B — cross-market realized-volatility transmission

Fixed directed relations:

- NASDAQ100 -> BTC
- NASDAQ100 -> ETH
- BTC -> ETH

This tests whether past realized volatility of the source contains incremental information about future realized volatility of the recipient, beyond the recipient's own past realized volatility.

- Historical source and recipient volatility: simple trailing RV20, sum of squared log returns over each instrument's latest 20 valid observations strictly before D.
- Future recipient target: sum of squared returns over the next H valid recipient observations.
- H1 exploratory; H5 primary; H20 secondary.
- Baseline: OLS using log recipient RV20.
- Extended: same baseline plus log source RV20.
- No EWMA, GARCH, classifier, alternative windows or model tournament.
- Separate experimental feature/target builder. Do not extend or modify the canonical decision panel; future labels never enter decision-time features.
- Independent source/recipient calendars; no row-shifting, forward-fill or synthetic zero returns. Record target observation dates and calendar spans.
- Monthly expanding walk-forward; minimum 756 complete training observations; purge overlapping future target intervals; matched OOS dates.
- Primary metric: OOS MSE of log future RV. MDE: >=1% relative MSE reduction.
- Confirmatory family: three H5 relation tests; Holm FWER 5%; paired circular moving-block bootstrap, 9,999 repetitions, block 40, seed 29.
- H1/H20 are exploratory/secondary diagnostics, not confirmatory and cannot rescue H5.

Selector contribution: recipient-specific future-volatility context that may adjust confidence in directional alpha or trigger abstention; not a bullish/bearish vote.

## Common implementation and reporting rules

- Stage 0 owns broad source-data quality/coverage audit; do not repeat it.
- A processed/panel lineage mismatch blocks B1-A and must be recorded before experiments.
- Strict-prior feature rule: only observations dated before D enter features at 00:05 UTC D.
- The accepted date-based timing convention is not certified intraday synchronization or publication-time PIT.
- Baseline and extended models use identical OOS dates.
- No feature/model/window/lag search after seeing OOS results.
- Hypothesis-level verdicts are binary: SURVIVED or KILLED. A SURVIVED result requires both Holm-adjusted significance and the pre-registered >=1% practical effect threshold, plus no material temporal instability.
- Keep B1-A and B1-B artifacts separate. Do not interpret contemporaneous correlation as predictive transmission.
- The absence of volatility columns in the canonical decision panel is not a B1-B blocker: B1-B computes its experimental features and future labels separately from processed returns.

## Data gate disposition

The focused availability report confirms matching processed/panel lineage and documents B1-A date-based availability. Its earlier statement that B1-B was blocked by missing panel volatility columns is superseded by the approved separate-builder architecture. No panel extension is authorized or required.
