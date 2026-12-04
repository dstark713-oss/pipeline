# Level 2 — Breadth × Dispersion Regime Review

## Scope

Frozen comparison: Target B + Ridge H20 versus frozen RS 240/60, paired by OOS formation date on the same Stage 4 complete-case evaluation cohort. Only wf1–wf4 are used. Final lockbox excluded. No selector retraining, feature changes, sizing or portfolio simulation.

## Regime definition

- Breadth = trailing 20-session mean of daily positive-share minus negative-share in the PIT TOP50 cohort.
- Dispersion = trailing 20-session median of daily cross-sectional MAD of returns.
- High/low dispersion threshold = median of the previous 240 smoothed-dispersion observations; current date excluded.
- Four states: positive/negative breadth × high/low dispersion. Warm-up dates have no state.
- All returns use adjacent source-calendar sessions and the existing adjusted-price database in read-only mode.

## Sample and omnibus heterogeneity test

- OOS dates: 1904
- HAC lag: 299
- Wald chi-square(3): 2.414329
- Omnibus p-value: 0.490973
- Minimum sample gate: True (n≥100 per regime; ≥20 per regime per fold)
- Interpretation: descriptive_or_secondary_only

## Conditional regime estimates

| Regime | N | Mean Δ | Median Δ | HAC 95% CI | Raw p | Holm p (4) | Fold counts |
|---|---:|---:|---:|---:|---:|---:|---|
| positive_breadth_high_dispersion | 383 | 0.003664 | 0.004000 | [-0.013279, 0.020608] | 0.671651 | 0.671651 | {'wf1': 71, 'wf2': 104, 'wf3': 124, 'wf4': 84} |
| positive_breadth_low_dispersion | 519 | 0.014722 | 0.010204 | [-0.001631, 0.031074] | 0.0776522 | 0.155304 | {'wf1': 224, 'wf2': 139, 'wf3': 90, 'wf4': 66} |
| negative_breadth_high_dispersion | 495 | 0.016159 | 0.026000 | [0.000640, 0.031677] | 0.0412736 | 0.123821 | {'wf1': 124, 'wf2': 123, 'wf3': 80, 'wf4': 168} |
| negative_breadth_low_dispersion | 507 | 0.028469 | 0.026000 | [0.002864, 0.054075] | 0.0293194 | 0.117278 | {'wf1': 130, 'wf2': 184, 'wf3': 101, 'wf4': 92} |

## Predeclared contrasts

Contrasts are secondary and should be interpreted only when the omnibus heterogeneity test and minimum sample gate pass.
| Contrast | Estimate | HAC 95% CI | Raw p | Holm p (3) |
|---|---:|---:|---:|---:|
| breadth_positive_minus_negative | -0.013121 | [-0.032098, 0.005857] | 0.175388 | 0.526163 |
| dispersion_high_minus_low | -0.011684 | [-0.034094, 0.010726] | 0.30684 | 0.613679 |
| breadth_dispersion_interaction_did | 0.001254 | [-0.035296, 0.037803] | 0.946405 | 0.946405 |

## Moving-block bootstrap sensitivity

1000 replications per block length, sampled within each OOS fold; blocks never cross fold boundaries. Effective block counts are approximate and are not independent sample counts.
| Block | Estimand | CI low | CI high | Bootstrap mean | Share ≤ 0 | Approx. effective blocks |
|---:|---|---:|---:|---:|---:|---:|
| 120 | positive_breadth_high_dispersion | -0.017456 | 0.018065 | -0.001519 | 0.585 | 15.87 |
| 120 | positive_breadth_low_dispersion | -0.000737 | 0.025495 | 0.012117 | 0.034 | 15.87 |
| 120 | negative_breadth_high_dispersion | -0.007652 | 0.038587 | 0.017900 | 0.072 | 15.87 |
| 120 | negative_breadth_low_dispersion | 0.011012 | 0.044272 | 0.029396 | 0.002 | 15.87 |
| 120 | breadth_positive_minus_negative | -0.036208 | 0.000495 | -0.018349 | 0.970 | 15.87 |
| 120 | dispersion_high_minus_low | -0.031426 | 0.004908 | -0.012566 | 0.917 | 15.87 |
| 120 | breadth_dispersion_interaction_did | -0.038812 | 0.033997 | -0.002140 | 0.552 | 15.87 |
| 240 | positive_breadth_high_dispersion | -0.014203 | 0.008465 | -0.004072 | 0.767 | 7.93 |
| 240 | positive_breadth_low_dispersion | 0.001064 | 0.017786 | 0.009342 | 0.016 | 7.93 |
| 240 | negative_breadth_high_dispersion | 0.007066 | 0.033249 | 0.019532 | 0.002 | 7.93 |
| 240 | negative_breadth_low_dispersion | 0.021934 | 0.045303 | 0.033840 | 0.000 | 7.93 |
| 240 | breadth_positive_minus_negative | -0.034499 | -0.013125 | -0.024051 | 1.000 | 7.93 |
| 240 | dispersion_high_minus_low | -0.022474 | -0.004122 | -0.013861 | 0.999 | 7.93 |
| 240 | breadth_dispersion_interaction_did | -0.023906 | 0.024480 | 0.000895 | 0.471 | 7.93 |
| 300 | positive_breadth_high_dispersion | -0.013463 | 0.002276 | -0.006370 | 0.929 | 6.35 |
| 300 | positive_breadth_low_dispersion | 0.001093 | 0.016925 | 0.009221 | 0.013 | 6.35 |
| 300 | negative_breadth_high_dispersion | 0.014600 | 0.033308 | 0.024894 | 0.000 | 6.35 |
| 300 | negative_breadth_low_dispersion | 0.023065 | 0.035838 | 0.029599 | 0.000 | 6.35 |
| 300 | breadth_positive_minus_negative | -0.033516 | -0.017386 | -0.025821 | 1.000 | 6.35 |
| 300 | dispersion_high_minus_low | -0.016585 | -0.003348 | -0.010148 | 0.999 | 6.35 |
| 300 | breadth_dispersion_interaction_did | -0.023664 | 0.004998 | -0.010886 | 0.914 | 6.35 |

## Interpretation rules

- A significant omnibus test supports heterogeneity in Ridge-versus-RS selector advantage across the four panel states; it does not prove a causal regime effect.
- A non-significant omnibus test means no evidence that relative selector quality differs across these predeclared states; it does not prove equality.
- A positive regime mean is not evidence that the regime itself is profitable. The endpoint is a difference in cross-sectional Top-10 lift.
- Per-regime and contrast p-values are secondary; do not infer a between-regime difference by comparing separate p-values.
- This stage does not define trading rules, vetoes, exposure multipliers, sizing or a portfolio test.
