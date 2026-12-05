# Panel Direction — Stage 5 Statistical Inference Design

Date: 2026-12-06

## Objective and boundary

Evaluate whether any frozen Stage 4 model/specification/horizon produces out-of-sample probability skill beyond the fold-specific matured-training prevalence baseline. This is a statistical predictive-skill test only. No threshold selection, trading rule, exposure sizing, portfolio simulation, cash-yield comparison, or economic claim is permitted.

The Stage 4 comparison family is frozen: 2 algorithms × 6 feature specifications × 3 horizons = 36 comparisons. No refitting, tuning, calibration, feature changes, or candidate additions.

## Primary estimand and metric

For each OOS observation i, define paired Brier-loss improvement:

d_i = (y_i - p_prevalence,i)^2 - (y_i - p_model,i)^2.

Positive d means the model improves on the prevalence baseline. The primary reported effect is pooled Brier Skill:

BSS = 1 - mean(Brier_model) / mean(Brier_prevalence).

The primary inferential statistic is the mean paired Brier-loss improvement. Its HAC standard error and one-sided p-value test H0: E[d] <= 0 against H1: E[d] > 0. BSS is reported with moving-block bootstrap percentile intervals.

The prevalence baseline is the only primary inferential comparator. The sign-last-block baseline is reported descriptively on the same observations; it is not added as a second significance family.

## Dependence and multiplicity

- Preserve chronological order and fold membership.
- Primary Newey-West/HAC lag: 59 sessions, matching the maximum forward-label overlap horizon minus one.
- Predeclared HAC sensitivity lags: 119 and 239 sessions.
- Moving-block bootstrap is performed independently within each OOS fold, preserving each fold's sample size and chronology within sampled circular blocks.
- Bootstrap block lengths: 60, 120 and 240 sessions; 1,000 replicates per comparison and block length; fixed deterministic seeds.
- Holm family-wise correction is applied once across all 36 primary one-sided HAC p-values.
- No p-value family is created for diagnostic metrics or the sign baseline.

The OOS folds are concatenated chronologically for HAC estimation. Bootstrap resampling is stratified by fold so resampled blocks never cross fold boundaries.

## Robust statistical gate

A model/specification/horizon is considered to clear the Stage 5 statistical gate only if all conditions hold:

1. Positive pooled Brier Skill.
2. Positive paired Brier-loss improvement and positive lower bound of the primary HAC 95% confidence interval (lag 59).
3. Holm-adjusted one-sided p-value < 0.05 across all 36 comparisons.
4. Positive lower 95% moving-block bootstrap bound for Brier Skill at each of the three predeclared block lengths (60, 120, 240).
5. Positive fold-level Brier-loss improvement in at least 4 of 5 OOS folds.
6. Positive pooled Brier-loss improvement in every leave-one-fold-out calculation.

This is deliberately stricter than a nominal p-value. Sensitivity results are not used to select a preferred lag or block length.

## Secondary diagnostics

Report, without additional significance claims:
- model and prevalence Brier scores and Brier Skill;
- descriptive Brier Skill versus sign-last-block baseline;
- log loss for model and prevalence baseline;
- ROC-AUC, accuracy and balanced accuracy at probability threshold 0.5;
- calibration-in-the-large (observed positive share minus mean predicted probability);
- per-fold Brier scores, Brier Skill and paired loss improvement;
- fold positive-label prevalence and model mean probability.

The sign-last-block baseline can issue exact 0/1 probabilities, so its log loss is intentionally omitted rather than hidden behind arbitrary clipping.

## Input integrity and failure policy

Read only Stage 4 `model_predictions.parquet`. Require exactly the frozen 36 model/spec/horizon combinations and five folds per horizon. Require unique (model, spec, horizon, fold, date) keys, identical OOS keys and labels across all candidates, finite probabilities in [0,1], and identical baseline values for duplicate copies of each OOS key. Fail closed on any mismatch, missing value, or unexpected family member.

No missing OOS rows are imputed. No outputs are written to Git except the human-readable Markdown report.

## Outputs

Local, ignored outputs under `data/interim/panel_direction/inference/`:
- `stage5_comparison_results.csv`
- `stage5_fold_results.csv`
- `stage5_bootstrap_sensitivity.csv`
- `stage5_run_metadata.json`

Human report:
`docs/research/models/results/panel_direction/PANEL_DIRECTION_STAGE5_INFERENCE_REPORT.md`

The report must state the exact input file hash, row counts, comparison family, dependence settings, multiplicity correction, gate outcomes, limitations and whether any candidate clears the gate. A passing statistical gate only authorizes design of the full-system economic evaluation; it does not validate the classifier as a standalone trading strategy.

## Research-wide interpretation

The 36-comparison family is fresh relative to the Stage 4 OOS predictions, but it is not the entirety of the research history. Previously inspected EDA2 findings and the earlier Level 2 Breadth × Dispersion null result must be acknowledged separately. They are not pooled into this test or treated as independent replication.
