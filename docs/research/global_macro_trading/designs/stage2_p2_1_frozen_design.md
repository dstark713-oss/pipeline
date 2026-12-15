# Stage 2 / P2.1 — Oil-move confirmation design

Status: FROZEN — approved 2026-12-15.

## Question
Does Copper confirmation add out-of-sample predictive information about H5/H20 forward returns of IMOEX and CNYRUB_TOM conditional on a large Brent move?

This is a predictive state test, not structural oil-shock identification. Copper is an imperfect global-demand proxy.

## Event construction
At decision date D, use only completed common-calendar Brent/Copper observations strictly before D. Compute log returns between consecutive dates in the common valid calendar; do not row-shift independently sampled series, forward-fill, or synthesize zero returns.

A strong Brent move is |r_Brent| above the expanding trailing 90th percentile of |r_Brent| over the previous 252 common observations. Require at least 126 prior observations. Copper confirms when its return has the same sign as Brent and |r_Copper| is above the trailing 50th percentile of |r_Copper| over the previous 252 common observations. Both thresholds use prior observations only.

State categories: strong-up-confirmed, strong-up-unconfirmed, strong-down-confirmed, strong-down-unconfirmed; all other dates are neutral. The model's incremental confirmation feature is the signed strong-Brent event multiplied by the Copper confirmation indicator. Preserve the separate strong-Brent event in the baseline.

## Models and targets
Baseline OLS predictors: target own returns over 1/5/20 observations, Brent return, Copper return, and signed strong-Brent event. Extended adds the confirmation interaction. Targets: forward cumulative log return of IMOEX and CNYRUB_TOM at H5 (primary) and H20 (secondary). H20 cannot rescue H5.

## EXPECTED_TOOL_CONTRIBUTION
- Standardized output: oil-state category plus conditional forward-return estimate.
- Instruments/horizons: IMOEX and CNYRUB_TOM; H5 primary, H20 secondary.
- Type: conditional alpha/state.
- Selector action: adjust the conditional return estimate for Russian-market instruments when a large Brent move is or is not confirmed by Copper; not a standalone trade signal.
- Incremental information: Copper confirmation beyond own history, Brent/Copper main effects, and strong-Brent event.
- Test: matched-date OOS comparison of frozen baseline and extended OLS.

## Evaluation
Monthly expanding walk-forward; minimum 756 complete training observations; full forward-target interval purge; identical OOS dates for baseline/extended; MDE 1% relative OOS MSE reduction. Paired circular moving-block bootstrap: 9,999 repetitions, block 40, seed 29. H5 joins the three-test Batch 2 Holm FWER 5% family. Annual and five-year stability are diagnostics; no short subperiod can rescue a failed primary.

## Calendar and freshness
Decision timestamp 00:05 UTC. Predictor observations must precede D. Maximum source age: 3 calendar days for both external source returns and the target's own-history predictors; record target source date and age as well. Common Brent/Copper dates define the predictor return calendar; target outcomes use the target instrument's own observed calendar. Record interval start/end and age. No forward-fill, row-shift, synthetic zeros, or hand-adjusted outliers.

## Data gate
Validate processed/panel lineage; instrument coverage and statuses; common-calendar matched dates; feature ages; H5/H20 target coverage; and Brent/Copper large jumps with source payload and continuity-segment context. Vendor-roll ambiguity that cannot be separated from genuine price movement blocks the affected hypothesis. Do not manually adjust prices or mask inconvenient extremes.

## Frozen exclusions
No threshold/window/lag search; no GARCH/EWMA/classifiers; no structural shock decomposition; no added instruments or factors; no portfolio metrics or sizing.
