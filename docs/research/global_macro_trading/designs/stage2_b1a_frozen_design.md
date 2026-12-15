# Stage 2 / Batch 1A — frozen experimental design

**Status:** FROZEN DESIGN — approved for implementation  
**Date:** 2026-12-15  
**Parent scope:** [stage2_batch1_scope.md](../reports/stage2_batch1_scope.md)

## 1. Research question

Do changes in US nominal yields add out-of-sample information about the next H5 return of NASDAQ100, S&P500 and BTC beyond each target's own recent return history?

This is a conditional-return experiment, not a causal identification of monetary-policy shocks and not a standalone trading signal.

## 2. Universe and features

Targets: `NASDAQ100_INDEX`, `SP500_INDEX`, `BTCUSDT_SPOT`.

Rate markers: `US13W`, `US5Y`, `US10Y`. Use all three jointly only where all three pass the frozen availability rule. No silent substitution or per-target cherry-picking.

Rate features: existing `feature_yield_change_bps` values, one change per marker, using the existing prior-observation definition. Availability rule: source observation age must be <=1 calendar day at the 00:05 UTC decision timestamp. This is the strict previous-calendar-day cohort from the approved date-based convention; it is not certified publication-time PIT.

Own-history baseline features: target's trailing cumulative log returns over 1, 5 and 20 valid observations, each ending strictly before decision date D. Extended model adds the three rate-change features. No other macro variables, interactions, nonlinear transformations, feature selection or lag search.

## 3. Target and horizons

Forward cumulative log return over the next H valid target observations:

`R(t,H) = sum(r[t+1] ... r[t+H])`.

- H5: primary.
- H20: secondary, descriptive and robustness only.

Targets must begin strictly after D. Use existing forward-target conventions only after verifying they match this definition and the approved strict-prior decision timestamp. Otherwise construct the target in the experiment layer without changing the canonical panel.

## 4. Model and walk-forward

One ordinary least-squares linear regression per target and horizon.

- Baseline: intercept + own-history trailing returns (1/5/20).
- Extended: same features + US13W/US5Y/US10Y changes.
- Standardization, if used, is fitted on training data only and applied unchanged to validation/test data. The implementation may use raw features if numerical stability is adequate; it must not select between transformations based on OOS results.
- Monthly expanding walk-forward.
- Minimum training sample: 756 complete observations.
- Purge all training rows whose forward target interval overlaps the test interval; apply an embargo consistent with the maximum target horizon.
- Baseline and extended predictions must be evaluated on identical OOS dates.

No hyperparameter tuning or model tournament.

## 5. Primary metric, effect threshold and inference

Primary loss: OOS MSE of cumulative log-return predictions.

Incremental improvement:

`relative_gain = (MSE_baseline - MSE_extended) / MSE_baseline`.

Practical-effect threshold (MDE): relative OOS MSE reduction >=1.0%. This threshold is fixed before OOS and is not estimated from observed results.

Confirmatory family: three H5 tests (one per target), Holm FWER correction at 5%.

Inference: paired circular moving-block bootstrap on the chronological OOS loss-difference series, 9,999 repetitions, block length 40 observations, seed 29. Missing dates are retained on the ordered decision timeline and validity masks are applied after block sampling; do not compress gaps into adjacent observations. Report confidence intervals, adjusted p-values, effective sample sizes and fold/annual stability.

H20 is secondary and cannot rescue a failed H5 primary result. No H1 test for B1-A.

## 6. Eligibility and failure conditions

- Processing lineage mismatch blocks the experiment.
- All three rate markers must be present and age <=1 day for a date to enter the common cohort.
- No imputation of missing rate features or targets.
- Use matched dates for baseline and extended models.
- Report sample counts before and after train minimum, purge, embargo and OOS matching.
- The accepted `DATE_BASED_APPROXIMATION` is a limitation; do not describe it as certified publication-time PIT.

A target hypothesis is **SURVIVED** only if H5 passes Holm-adjusted inference, achieves >=1% relative OOS MSE reduction, and has no material temporal instability. Otherwise it is **KILLED**. H20 remains secondary evidence only.

## 7. Expected Selector contribution

A contextual conditional-return feature for the corresponding instrument/horizon. It may adjust the Selector's conditional return estimate or its reliability; it is not a BUY/SELL vote.

## 8. Required outputs

- Frozen run metadata: git commit, input DB lineage/fingerprint, exact eligible rate subset, freshness rule, feature/target definitions, fold dates, random seed and software versions.
- OOS predictions with decision date, target, horizon, fold, baseline prediction, extended prediction and realized target.
- Aggregate and annual/fold metrics.
- Paired bootstrap results with raw/adjusted p-values and confidence intervals.
- Human-readable report with data eligibility, limitations, and per-target binary verdict.

No portfolio metrics or sizing.
