# Level 1 Stage 5 — Dependence-Aware Inference & Selection Control

**Status: proposal for discussion; not approved for implementation.**  
**Date:** 2026-12-04  
**Depends on:** Stage 4 model review and existing local date-level artifacts.

## 1. Why this stage exists

Stage 4 found a promising but exploratory ranking result. The combined Ridge model for Target B had positive mean paired Top-10-lift deltas versus frozen RS 240/60 in all four chronological OOS folds at H=20 and H=60. The result has not yet been tested with serial-dependence-aware uncertainty or corrected for the many targets, horizons, model classes and feature-family comparisons examined in Stage 4.

Stage 5 asks whether the observed ranking advantage and conditional feature-family contributions are statistically robust after accounting for:
- serial dependence and overlapping forward outcomes;
- shared rolling feature histories;
- the broad Stage 4 model/target/horizon search;
- repeated comparisons across feature families.

This is an inference stage, not another model tournament.

## 2. Research questions

### Primary
Does the combined Ridge model for Target B improve date-level Top-10 lift over frozen RS 240/60 at H=20 and/or H=60, after dependence-aware inference and selection correction?

### Secondary
Which Stage 2 feature families add conditional Top-10-lift value to the combined Ridge model for the same target/horizons, measured by full-vs-ablation comparisons?

### Not in scope
- New feature engineering or new target definitions.
- Hyperparameter tuning or expanding the model menu.
- Reopening the Stage 4 nonlinear interaction tournament.
- Causal interpretation of coefficients or feature importance.
- Portfolio CAGR/Sharpe/MDD, execution, transaction costs or capacity.
- Any tuning based on the final 10% lockbox.

## 3. Frozen hypotheses and comparison sets

### 3.1 Combined model versus frozen RS

Primary endpoint: date-level Top-10 lift over the same formation-date PIT cohort.

Candidate cases of substantive interest:
- Target B, Ridge, combined ten-feature model, H=20.
- Target B, Ridge, combined ten-feature model, H=60.

Reference: frozen RS 240/60 rank scored on the identical complete-case cohort. RS remains an external comparator, not an ML input.

The selection correction must not be applied only to the two apparent winners. Stage 4 explored nine target/horizon tasks (A/B/C × 5/20/60) and two algorithms. Therefore the primary combined-vs-RS Top-10-lift hypothesis family contains all 18 combinations. The Target B H=20/H=60 estimates are reported individually with adjusted inference.

### 3.2 Conditional feature-family contribution

For every Stage 4 target/horizon/algorithm combination, retain the paired date-level comparison:
- full combined model minus model without past_returns;
- full combined model minus model without cross_security;
- full combined model minus model without risk_control;
- full combined model minus model without pit_liquidity.

Primary family-value metric: Top-10 lift. The correction family contains all 72 ablation comparisons (4 families × 9 target/horizon tasks × 2 algorithms). The Target B Ridge H=20/H=60 family deltas receive focused reporting, but not a smaller post-hoc correction family.

Pairwise nonlinear family models are not retested. Stage 4 did not show stable evidence that they add value, and reopening them would expand the search without a clear hypothesis.

## 4. Data and evaluation unit

Use existing Stage 4 local artifacts:
- `incremental_comparisons.parquet` for paired date-level deltas;
- `daily_model_metrics.parquet` for date-level metric checks and fold summaries;
- `combined_model_predictions.parquet` only if a later audit of selected names is needed.

No need to rebuild EDA2, the PIT panel, adjusted-price database, Stage 1 targets, Stage 2 features or Stage 3 baselines. Do not commit machine-readable Parquet files.

The evaluation unit is the formation date. Securities within one cross-section are already aggregated into date-level metrics; they must not be treated as independent observations. Use only the four chronological OOS folds (wf1–wf4) for confirmatory inference.

The final 10% block is excluded from confirmatory inference. Although Stage 4 called it a frozen evaluation block, its period had already been inspected in the Stage 3 baseline review. It is not a pristine independent holdout.

## 5. Dependence-aware inference

The forward labels overlap for up to 60 sessions, while the feature set contains rolling history extending to 240 sessions. A naive IID standard error across dates would materially overstate the effective sample size.

Pre-specified primary inference:
- Estimate the mean paired date-level delta with Newey-West/HAC long-run variance.
- Use maximum lag 299 sessions, matching the conservative dependence horizon implied by the 240-session feature history plus 60-session forward outcome (minus one).
- Report the raw mean effect, HAC standard error, confidence interval and p-value.

Robustness:
- Run a moving/stationary block-bootstrap sensitivity with block lengths 120, 240 and 300 sessions.
- Preserve chronological ordering within sampled blocks. Do not resample individual securities or individual rows from a cross-section.
- Show the number of effective long blocks and acknowledge that 240/300-session blocks leave relatively few independent chunks. Bootstrap output is a sensitivity, not a magic cure for limited effective sample size.
- Report fold-specific mean deltas and leave-one-fold-out pooled estimates. Do not let one strong fold conceal deterioration elsewhere.

No claim should depend on selecting whichever lag or block length produces the smallest p-value. HAC(299) is primary; other lengths are sensitivity checks.

## 6. Multiple-comparison control

Apply Holm family-wise error correction to:
1. the 18 combined-vs-RS Top-10-lift comparisons;
2. the 72 full-vs-ablation Top-10-lift comparisons.

Report raw and adjusted p-values. Keep the two hypothesis families separate because they answer different questions. Do not promote secondary metrics (Spearman, AP, ROC-AUC, log loss) into new confirmatory claims after seeing results; report them as supporting diagnostics.

If implementation constraints make the full comparison family impossible to reproduce exactly, stop and revise the design before running inference. Do not silently narrow the family to the two selected horizons.

## 7. Decision rules

A candidate horizon is considered to have passed the predictive-inference gate only if:
1. Its mean paired Top-10-lift advantage over frozen RS is positive.
2. Its two-sided 95% HAC confidence interval under lag 299 excludes zero in the positive direction.
3. Its Holm-adjusted p-value for the 18-test primary family is below 0.05.
4. The block-bootstrap sensitivity does not reverse the estimated effect; interval width and effective block count are reported.
5. The mean paired delta is positive in at least three of four OOS folds, and the pooled estimate remains positive when any one fold is omitted.

If H=20 passes and H=60 does not, retain H=20 only; do not treat the two horizons as one combined success. The same applies in reverse.

A feature family is described as having conditional incremental value only if its full-vs-ablation Top-10-lift delta is positive, survives the 72-test Holm correction, and is not driven by one fold. Otherwise retain it as unproven, even if its raw mean is positive.

Failure to reject is not proof of no information. It means the current evidence is insufficient to promote the candidate or family.

## 8. Expected output

A human-readable report:
`docs/research/models/results/stock_picking/LEVEL1_STAGE5_INFERENCE_REVIEW.md`

It should include:
- the frozen hypotheses and complete comparison-family counts;
- raw and adjusted estimates/p-values;
- HAC and block-bootstrap confidence intervals;
- fold-level and leave-one-fold-out sensitivity;
- effective block counts and limitations;
- explicit pass / inconclusive / fail status for H=20 and H=60;
- a separate conditional-contribution table for all four feature families;
- no portfolio-performance or causal claims.

Machine-readable inference outputs remain local under `data/interim/stock_picking/inference/` and are not committed.

## 9. Handoff after Stage 5

Only if at least one Target B Ridge horizon clears the inference gate should a separate economic TOP10 portfolio design be proposed. That next design must freeze:
- selection and rebalance cadence;
- portfolio weighting and cash treatment;
- comparison against frozen RS TOP10 and matched random TOP10 controls;
- turnover and liquidity constraints;
- realistic spread, commission, slippage and capacity assumptions;
- delisting and missing-price handling.

Stage 5 itself does not establish a profitable strategy and does not authorize Level 2 market-regime or Level 3 sizing work.

## 10. Approval boundary

This document is a proposal only. No Stage 5 code, tests, inference run or portfolio simulation is authorized until the user approves the design.
