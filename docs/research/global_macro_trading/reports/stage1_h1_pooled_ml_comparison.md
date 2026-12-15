# H1 pooled ML contour — final matched OOS review (H20)

**Reviewed:** 2026-12-15  
**Status:** CLOSED — no ML challenger demonstrated incremental ranking value over frozen simple RS20.  
**Evidence basis:** User-run reports committed to repository and reviewed by assistant. Assistant did not independently execute local tests or SQLite runs.

## Frozen comparison

- Ten-instrument pooled inter-class universe; H20 only.
- Monthly expanding walk-forward, strict target-maturity purge, common OOS dates.
- 900 matched OOS decision dates for each challenger and RS20; 9,000 instrument-date rows.
- Features: within-date percentile ranks of RS20 and RS60.
- LogReg: L2, C=10, binary future H20 top-five membership.
- Ridge: alpha=1, continuous future H20 realized-return percentile rank.
- Paired circular moving-block bootstrap over canonical calendar, 40 calendar-day blocks, 9,999 replicates.
- Confirmatory family: four one-sided positive-improvement tests (LogReg/Ridge × Rank IC/Top5-All), Holm FWER.

## Paired OOS deltas vs simple RS20

| Challenger | Metric | Mean delta | 95% CI | Unadjusted one-sided p | Holm-adjusted p |
|---|---|---:|---:|---:|---:|
| LogReg | Rank IC | -0.00457912 | [-0.00929629, -0.000744314] | 0.9712 | 1.0000 |
| LogReg | Top5-All | +0.00000793816 | [-0.000148608, +0.000155361] | 0.4657 | 1.0000 |
| Ridge | Rank IC | -0.00514478 | [-0.011437, +0.000895812] | 0.9482 | 1.0000 |
| Ridge | Top5-All | +0.0000609963 | [-0.000275416, +0.000520796] | 0.3519 | 1.0000 |

Holm adjustment calculated across all four reported one-sided p-values; all adjusted values are 1.0. Both challengers fail the predeclared advancement gate: neither improves both primary ranking metrics, all Top5-All confidence intervals cross zero, and Rank IC deltas are negative for both models. LogReg's Rank IC interval is entirely below zero, indicating deterioration under this metric.

LogReg proper-scoring diagnostics were slightly better than the constant fold-prevalence baseline (LogLoss 0.690374 vs 0.693147; Brier 0.248614 vs 0.25), but that calibration/probability result did not translate into incremental ranking value and does not rescue the model-selection gate.

## Decision

- **Pooled ML contour: CLOSED / KILLED as incremental challengers under this frozen specification.**
- Do not tune C, alpha, feature set, horizon, target definition, model family or thresholds post hoc to rehabilitate these OOS results.
- Retain simple pooled RS20/H20 as the current research candidate based on its separate registered result. This is not a production signal, portfolio edge, untouched holdout or executable P&L claim.
- Next registered branch: **simple intra-class RS**, evaluated independently. Do not mix its evidence with pooled inter-class results.
- No portfolio metrics, sizing, turnover, costs or P&L in this component study.

## Source reports

- [Logistic Regression report](stage1_h1_pooled_logreg_report.md)
- [Ridge report](stage1_h1_pooled_ridge_report.md)
- [Frozen design](stage1_h1_pooled_ml_design.md)
