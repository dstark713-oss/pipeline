# Stage 2 / Batch 1B — frozen experimental design

**Status:** FROZEN DESIGN — approved for implementation  
**Date:** 2026-12-15  
**Parent scope:** [stage2_batch1_scope.md](../reports/stage2_batch1_scope.md)

## 1. Research question

Does elevated realized volatility in a pre-specified source market contain incremental information about the recipient market's future realized volatility, beyond the recipient's own recent realized volatility?

This tests volatility information transmission. It does not test broad risk transmission, causality, tail dependence, liquidity risk or portfolio drawdown.

## 2. Fixed directed relations

1. NASDAQ100 -> BTC
2. NASDAQ100 -> ETH
3. BTC -> ETH

No additional pairs, reverse directions or pair search.

## 3. Volatility measurement

Use simple close-to-close realized variance. No EWMA, GARCH, classifier, volatility-model tournament or alternative-window search.

For each market at decision time D, trailing realized variance is the sum of squared log returns over its latest 20 valid observed returns, all strictly prior to D:

`RV20(t) = sum(r[t-19]^2 ... r[t]^2)`.

Use `log(RV20)` as the predictor. Source and recipient own-history predictors are computed independently from their own valid observation calendars.

Future recipient target:

`RV_H_future(t) = sum(r[t+1]^2 ... r[t+H]^2)`.

Evaluate `log(RV_H_future + 1e-12)`. The epsilon is fixed and only protects the logarithm; no tuning.

Horizons:
- H1: exploratory short-horizon diagnostic.
- H5: primary confirmatory horizon.
- H20: secondary descriptive horizon.

H1 is included because a volatility response may be short-lived and decay before H5. It is not part of the confirmatory family and cannot rescue a failed H5 test. H20 likewise cannot rescue H5.

## 4. Calendar and point-in-time alignment

Do not shift arrays by row number across markets and do not synthesize missing returns.

- Decision dates are drawn from the existing canonical decision calendar.
- At D, source and recipient trailing RV20 values use only observations dated strictly before D under the approved 00:05 UTC date-based convention.
- A date is eligible only when both trailing windows are valid and the recipient has H future valid observations.
- Future H counts recipient observations, not calendar rows. The target interval's start/end dates and observation count must be recorded.
- Source/recipient calendars remain independent; no forward-fill of source returns or fabricated zero returns.
- Baseline and extended models use exactly the same eligible dates for each pair/horizon.
- Record calendar span and source/recipient observation dates so weekend/holiday timing limitations remain visible.

This is the existing date-based approximation, not certified intraday synchronization. The report must state that daily closes cannot establish exact cross-market intraday lead/lag.

## 5. Models

One ordinary least-squares linear regression per directed pair and horizon.

- Baseline: intercept + `log(RV20_recipient)`.
- Extended: same baseline feature + `log(RV20_source)`.
- No EWMA feature or estimator is used in this experiment.
- No additional own-return predictors, interactions, thresholds, nonlinearities or model search.
- If standardization is used, fit it on training data only.
- Monthly expanding walk-forward; minimum 756 complete training observations.
- Purge overlapping future target intervals and apply embargo.
- Baseline and extended predictions must be evaluated on identical OOS dates.

## 6. Primary metric, threshold and inference

Primary loss: OOS MSE for `log(RV_H_future + 1e-12)`.

`relative_gain = (MSE_baseline - MSE_extended) / MSE_baseline`.

Practical-effect threshold (MDE): relative OOS MSE reduction >=1.0%, fixed before OOS.

Confirmatory family: three H5 tests (one per directed relation), Holm FWER at 5%.

Inference: paired circular moving-block bootstrap of chronological OOS loss differences, 9,999 repetitions, block length 40 observations, seed 29. Keep the ordered decision timeline and apply validity masks after block sampling; do not compress missing dates. Report confidence intervals, adjusted p-values, effective sample sizes, fold stability and annual diagnostics.

H1 and H20 are exploratory/secondary diagnostics, reported separately without confirmatory claims and without affecting the H5 Holm family.

A relation is **SURVIVED** only if H5 passes Holm-adjusted inference, achieves >=1% relative OOS MSE reduction, and has no material temporal instability. Otherwise it is **KILLED**.

## 7. Expected Selector contribution

A recipient-specific future-volatility estimate or state input. It may adjust confidence in directional alpha or trigger abstention; it does not add a bullish/bearish vote.

If the source feature has no incremental OOS value, it is excluded from Selector even if source and recipient volatility are contemporaneously correlated.

## 8. Required outputs

- Separate experiment feature/target dataset; do not add experimental features or future labels to the canonical decision panel.
- Run metadata: git commit, DB lineage/fingerprint, pair/horizon, calendar rules, feature/target definitions, fold dates, random seed and software versions.
- OOS predictions with decision date, pair, horizon, fold, baseline prediction, extended prediction and realized future RV.
- Aggregate, annual and fold metrics.
- Paired bootstrap results with raw/adjusted p-values and confidence intervals for H5.
- Human-readable report with sample eligibility, calendar limitations and per-relation binary verdict.

No portfolio metrics or sizing.
