# Trend × Volatility Gate — Statistical Test Design

Status: approved for implementation; one frozen primary hypothesis.
Date: 2026-12-06

## Research question

Does a simple, point-in-time panel state distinguish the next 20-session return of the formation-date PIT TOP50 cohort, before any portfolio construction, exposure rule, or trading simulation?

This is a test of conditional panel-return predictability. It is not a portfolio test and does not authorize a trading rule.

## Frozen signal

One observation per MOEX trading session.

1. Construct the daily equal-weight PIT TOP50 panel return using each date's own PIT cohort, adjusted prices, and the established minimum 80% constituent price coverage. This is the same historical panel-return series used by the Stage 1/2 panel-volatility feature.
2. Trend: compound the latest 20 daily panel returns, requiring at least 16 valid observations:
   `trend20 = exp(sum(log(1 + panel_return))) - 1`.
3. Volatility ratio: use the already-built Stage 1/2 `v20_60` feature, the ratio of 20-session to 60-session realized volatility of the historical PIT equal-weight panel-return series.
4. Stress threshold: the 80th percentile of the previous 756 trading-session `v20_60` observations. The current date is excluded. Require all 756 prior session values; no partial-window threshold.
5. State:
   - Risk-on if `trend20 > 0` and `v20_60 <= prior_q80`.
   - Risk-off otherwise, provided all signal inputs and the threshold are available.
   - If signal inputs are unavailable, state is unavailable; do not silently classify it as Risk-off.

This is one rule, one threshold and one primary horizon. No alternative windows, thresholds, or state definitions are tested.

## Primary outcome and estimand

Use the existing Stage 1/2 target for H=20: forward arithmetic mean of valid adjusted-price simple returns of the formation-date PIT TOP50 cohort fixed at the signal date, initially equal-weighted, retained only at >=80% endpoint coverage.

Primary estimand:

`Delta = mean(forward_return_20 | Risk-on) - mean(forward_return_20 | Risk-off)`.

One-sided hypotheses: H0: Delta <= 0; H1: Delta > 0.

The signal's trailing return is built from the daily reconstituted PIT panel series; the forward outcome is the existing fixed-formation-cohort target. This distinction is explicit: the former represents the evolving panel, the latter measures the next 20 sessions of the cohort selected at formation.

Adjusted-price-only outcomes are not guaranteed total returns; dividend completeness is a known limitation.

## Inference

- One primary hypothesis only; no Holm correction across alternative horizons or specifications because none are part of this experiment.
- HAC/Newey-West with Bartlett weights, primary maximum lag 59 trading sessions. The full chronological session grid is retained; unavailable signal/outcome dates contribute zero influence rather than being compressed into adjacent observations.
- Circular moving-block bootstrap on the full chronological session grid, 1,000 replicates, block lengths 60, 120 and 240 sessions; fixed seed 20261206. Report percentile 95% intervals. Each bootstrap draw resamples contiguous circular blocks, preserving local clustering and the original time ordering within blocks.
- Four contiguous chronological evaluation periods are used only for stability diagnostics. Report each period's conditional mean difference and all four leave-one-period-out differences.
- Require at least 100 valid observations in each state overall. For period diagnostics, require at least 30 observations in each state per period; otherwise the period is marked insufficient, not silently omitted.

## Predeclared statistical gate

Pass only if all conditions hold:
1. Overall Risk-on minus Risk-off mean return is positive.
2. HAC 95% two-sided lower confidence bound is above zero.
3. One-sided HAC p-value is below 0.05.
4. All three moving-block bootstrap 95% lower bounds are above zero.
5. At least three of four chronological period differences are positive, with all four periods estimable.
6. All four leave-one-period-out differences are positive.
7. Both state counts are at least 100.

If any condition fails, record the result as not statistically established. Do not tune the signal or replace it with HMM/PCA/another rule within this experiment.

## Secondary diagnostics (not additional significance tests)

For each state report count/share, mean, median, 10th percentile, 90th percentile, mean negative return conditional on a negative outcome, and average endpoint coverage. Report average state episode length and number of episodes. These describe the effect; they cannot rescue a failed primary gate.

## Data handling and leakage controls

- Merge by exact formation date; require unique date keys and one H=20 target per date.
- Signal at date t uses only adjusted-price history through t and historical volatility ratios strictly before t for the threshold.
- Forward target dates must be after formation dates; no target data enters signal construction.
- Preserve missing dates in the inference time grid. No forward outcome imputation.
- Fail closed on duplicate dates, missing required columns, non-finite valid values, invalid returns <= -100%, insufficient timeline, or absent states.

## Execution sequence

1. Run synthetic tests for signal chronology, threshold lag, state assignment, HAC inference, bootstrap determinism, missing-date handling, and fail-closed validation.
2. Run the real-data runner using existing local Stage 1/2 target and feature Parquets plus the established read-only adjusted-price SQLite loader and PIT membership file. No upstream dataset rebuild.
3. Inspect and push the generated Markdown report only; raw Parquet/CSV/JSON outputs stay local and ignored.
4. Research Agent reviews the report and decides whether the statistical gate passed.
5. Only after a pass may a separate full-pipeline economic test be designed. It must compare frozen Ridge TOP10 without the gate versus Ridge TOP10 with the proposed state gate, with execution, cash yield, costs and benchmarks. No portfolio work is included here.
6. If the gate fails, close this regime hypothesis and keep Ridge as an analytical selector without a validated panel regime signal.

## Interpretation boundary

A pass is historical statistical evidence, not proof of causal mechanism, independent replication, investable net alpha, or a validated exposure policy. The research history has already examined the same broad market dataset, so this is not a pristine untouched confirmation sample. This limitation must appear in the report.
