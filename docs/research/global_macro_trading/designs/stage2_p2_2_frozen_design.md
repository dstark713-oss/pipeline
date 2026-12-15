# Stage 2 / P2.2 — Brent × CNY/RUB interaction design

Status: FROZEN — approved 2026-12-15.

## Question
Does the interaction between Brent and CNYRUB_TOM add OOS information about IMOEX forward returns beyond IMOEX own history and the separate Brent and CNY/RUB effects?

## Features
Use strictly-prior, completed observations on the common Brent/CNYRUB calendar. Compute log returns between consecutive common valid dates. Maximum predictor age is 3 calendar days. No row-shifting, forward-fill, or synthetic zero returns.

Baseline OLS predictors: IMOEX own returns over 1/5/20 observations, Brent return, and CNYRUB_TOM return. Extended adds z(Brent return) × z(CNYRUB_TOM return). Standardization parameters are estimated only on each fold's training data and then applied unchanged to its test observation. No full-sample scaling.

## Targets
IMOEX forward cumulative log return at H5 (primary) and H20 (secondary). H20 cannot rescue H5.

## EXPECTED_TOOL_CONTRIBUTION
- Standardized output: conditional IMOEX return estimate under the joint oil/FX state.
- Instrument/horizons: IMOEX; H5 primary, H20 secondary.
- Type: conditional alpha/state.
- Selector action: adjust expected IMOEX return when the joint Brent/CNYRUB configuration contains information beyond the separate factors.
- Incremental information: interaction term beyond IMOEX own history and Brent/CNYRUB main effects.
- Test: matched-date OOS comparison of frozen baseline and extended OLS.

## Evaluation
Monthly expanding walk-forward; minimum 756 complete training observations; full forward-target interval purge; identical OOS dates for baseline/extended; MDE 1% relative OOS MSE reduction. Paired circular moving-block bootstrap: 9,999 repetitions, block 40, seed 29. H5 joins the three-test Batch 2 Holm FWER 5% family. Annual and five-year stability are diagnostics; no short subperiod can rescue a failed primary.

## Calendar and freshness
Decision timestamp 00:05 UTC. Predictor observations must precede D. Maximum source age: 3 calendar days. Brent/CNYRUB common dates define the predictor return calendar; target outcomes use the IMOEX observed calendar. Record interval start/end and age. No forward-fill, row-shift, or synthetic zeros.

## Data gate
Validate processed/panel lineage; instrument coverage and statuses; common-calendar coverage; feature freshness; H5/H20 target coverage; and Brent vendor-roll discontinuities. Vendor-roll ambiguity that cannot be separated from genuine price movement blocks the affected hypothesis. Do not manually adjust prices or mask inconvenient extremes.

## Frozen exclusions
No threshold/window/lag search; no GARCH/EWMA/classifiers; no extra macro factors; no portfolio metrics or sizing.
