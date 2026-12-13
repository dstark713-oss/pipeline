# C1 Stage B — incremental predictive-value test

**Status:** frozen implementation design, 2026-12-14. Stage A was reviewed as sufficient motivation to test incremental prediction; its full-sample association is not treated as proof.

## Question

Do the predefined external daily changes improve strictly chronological OOS forecasts of IMOEX/RGBI future cumulative returns beyond simple target own-history features?

This is predictive validation, not causal identification, a trading strategy, or portfolio evaluation.

## Scope and feature sets

Two independent target models, never pooled:

- IMOEX: own-only features own_return_1, own_return_5, own_return_20; extended adds latest strict-prior S&P 500 daily return and VIX daily log change.
- RGBI: same own-history features; extended adds latest strict-prior CNY/RUB daily log return.

No new predictors, Nasdaq substitution, oil/copper additions, nonlinear challenger, thresholding or feature selection in this run. The script consumes the already-built C1 c1_panel.csv; it does not rerun or broaden Stage A's data audit.

The evaluated universe is complete-case on the full external feature set so own-only and extended models are compared on exactly the same rows. The own-only model is not allowed to gain an easier or larger sample.

## Targets

Use the frozen Stage A future cumulative log-return labels H1/H5/H20, requiring target continuity and valid returns. H1/H5 are primary; H20 secondary.

## Walk-forward protocol

- Monthly expanding walk-forward refit. Each month is a test block.
- Training decision dates precede the test month.
- Purge any training observation whose full forward target end date is on or after the first decision date in the test month. Strict condition: target end < test-month start.
- Minimum 756 complete training observations (nominal three trading years) before a fold can forecast.
- Monthly predictions for a fold are generated from one model fitted only on its eligible prior training rows.
- No random train/test split, shuffle, or cross-sectional pooling.

## Estimator and baselines

- Ridge regression, fixed alpha=1.0. No hyperparameter search.
- X standardization fit on training fold only.
- y centering/scaling fit on training fold only, then predictions transformed back to original return units.
- Own-only and extended models use the same train/test rows and target.
- Baselines: zero-return forecast and expanding training-mean forecast.
- Metrics: RMSE, MAE, Pearson forecast IC, MSE skill versus zero.

## Incremental inference

Paired loss difference per OOS row:

d_t = (forecast_extended - y_t)^2 - (forecast_own - y_t)^2.

Negative mean ΔMSE favors the external features.

- Primary family: exactly four own-vs-extended comparisons (IMOEX H1/H5; RGBI H1/H5).
- Two-sided circular moving-block bootstrap on ordered OOS rows: 9,999 reps, block length 40, seed 29; percentile 95% CI; centered-bootstrap p-value with plus-one correction; Holm across the four primary tests.
- H20 remains secondary and is not included in Holm family.
- Annual paired ΔMSE and post-2022 paired ΔMSE are stability diagnostics. They do not expand the confirmatory family. Post-2022 means OOS decision dates >= 2022-01-01; an alternative post-2022-02-24 cut is reported as regime robustness. Model training remains historical expanding-window, which is the intended live-like protocol.
- If a period has fewer than 80 paired OOS observations, the block-bootstrap CI/p-value is reported NA rather than pretending precision.

## Interpretation gate

- Incremental evidence requires lower OOS error for extended than own-only, primary CI entirely below zero and Holm p<0.05, with no obvious temporal concentration that invalidates generalization.
- CI crossing zero or corrected p>=0.05: not survived/inconclusive; do not infer exact zero relationship.
- Aggregate benefit with material instability is at most conditional survival.
- No admission to Selector and no portfolio/P&L claims from this experiment alone.

## Implementation

- Script: scripts/global_macro_research/c1_stage_b_ridge.py
- Tests: scripts/global_macro_research/tests/test_c1_stage_b_ridge.py
- Input: local Stage A data/gm_dataset/c1_association/c1_panel.csv
- Outputs: data/gm_dataset/c1_stage_b/ (predictions, aggregate metrics, annual metrics, paired primary tests, annual/post-2022 incremental diagnostics, metadata)
- Report: docs/research/global_macro_trading/reports/stage1_c1_stage_b_ridge_report.md
- Run command: python -m scripts.global_macro_research.c1_stage_b_ridge

The code is committed; tests and local experiment remain **not runtime-verified** until executed against the user's environment.
