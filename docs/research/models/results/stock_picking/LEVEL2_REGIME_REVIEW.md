# Level 2 — Breadth × Dispersion Regime Review

## Scope

This is a regime-validation study. It does not compare Ridge, RS, ML selectors, Top-10 lift, or portfolio P&L.
Outcome: equal-weight mean forward simple return of the PIT TOP50 constituents fixed at each formation date. A date/horizon is retained only at ≥80% valid constituent price coverage. No missing return is imputed.
Regime labels use trailing PIT breadth and dispersion only; the dispersion threshold uses the previous 240 valid smoothed observations and excludes the current date.

## Primary test: equality of forward returns across four regimes

| Horizon | N dates | Wald χ²(3) | Raw p | Holm p (3) | Min N gate |
|---:|---:|---:|---:|---:|:---:|
| 5 sessions | 4912 | 3.217166 | 0.359339 | 0.918818 | True |
| 20 sessions | 4868 | 1.449474 | 0.69398 | 0.918818 | True |
| 60 sessions | 4772 | 3.614017 | 0.306273 | 0.918818 | True |

## Regime-conditional forward returns

### 5-session forward return

| Regime | N | Mean | Median | HAC 95% CI | p vs 0 | Holm p (4) | Mean coverage |
|---|---:|---:|---:|---:|---:|---:|---:|
| positive_breadth_high_dispersion | 884 | 0.004152 | 0.004314 | [-0.000718, 0.009022] | 0.0947392 | 0.335809 | 0.969 |
| positive_breadth_low_dispersion | 1332 | 0.002679 | 0.004082 | [-0.000359, 0.005717] | 0.0839523 | 0.335809 | 0.983 |
| negative_breadth_high_dispersion | 1434 | -0.001173 | 0.000820 | [-0.006036, 0.003689] | 0.636267 | 1 | 0.972 |
| negative_breadth_low_dispersion | 1262 | 0.000581 | 0.001884 | [-0.002797, 0.003959] | 0.736027 | 1 | 0.980 |

Pairwise differences (a minus b), Holm-adjusted within the six contrasts for this horizon:

| Regime A | Regime B | Difference | HAC 95% CI | Raw p | Holm p (6) |
|---|---|---:|---:|---:|---:|
| positive_breadth_high_dispersion | positive_breadth_low_dispersion | 0.001473 | [-0.003152, 0.006097] | 0.532456 | 1 |
| positive_breadth_high_dispersion | negative_breadth_high_dispersion | 0.005325 | [-0.001613, 0.012264] | 0.132522 | 0.795129 |
| positive_breadth_high_dispersion | negative_breadth_low_dispersion | 0.003571 | [-0.001755, 0.008897] | 0.188803 | 0.944016 |
| positive_breadth_low_dispersion | negative_breadth_high_dispersion | 0.003852 | [-0.002406, 0.010110] | 0.227613 | 0.944016 |
| positive_breadth_low_dispersion | negative_breadth_low_dispersion | 0.002098 | [-0.001069, 0.005265] | 0.194172 | 0.944016 |
| negative_breadth_high_dispersion | negative_breadth_low_dispersion | -0.001754 | [-0.007719, 0.004211] | 0.564311 | 1 |

### 20-session forward return

| Regime | N | Mean | Median | HAC 95% CI | p vs 0 | Holm p (4) | Mean coverage |
|---|---:|---:|---:|---:|---:|---:|---:|
| positive_breadth_high_dispersion | 874 | 0.007561 | 0.011740 | [-0.005235, 0.020356] | 0.246821 | 0.601755 | 0.962 |
| positive_breadth_low_dispersion | 1332 | 0.009228 | 0.009947 | [-0.003219, 0.021674] | 0.146198 | 0.584791 | 0.980 |
| negative_breadth_high_dispersion | 1400 | -0.004928 | 0.002664 | [-0.025148, 0.015292] | 0.632874 | 0.632874 | 0.969 |
| negative_breadth_low_dispersion | 1262 | 0.008379 | 0.006545 | [-0.004452, 0.021210] | 0.200585 | 0.601755 | 0.977 |

Pairwise differences (a minus b), Holm-adjusted within the six contrasts for this horizon:

| Regime A | Regime B | Difference | HAC 95% CI | Raw p | Holm p (6) |
|---|---|---:|---:|---:|---:|
| positive_breadth_high_dispersion | positive_breadth_low_dispersion | -0.001667 | [-0.015943, 0.012608] | 0.818955 | 1 |
| positive_breadth_high_dispersion | negative_breadth_high_dispersion | 0.012488 | [-0.010665, 0.035642] | 0.290445 | 1 |
| positive_breadth_high_dispersion | negative_breadth_low_dispersion | -0.000818 | [-0.017144, 0.015508] | 0.921742 | 1 |
| positive_breadth_low_dispersion | negative_breadth_high_dispersion | 0.014156 | [-0.009918, 0.038229] | 0.249127 | 1 |
| positive_breadth_low_dispersion | negative_breadth_low_dispersion | 0.000849 | [-0.011320, 0.013018] | 0.891263 | 1 |
| negative_breadth_high_dispersion | negative_breadth_low_dispersion | -0.013307 | [-0.035933, 0.009319] | 0.24903 | 1 |

### 60-session forward return

| Regime | N | Mean | Median | HAC 95% CI | p vs 0 | Holm p (4) | Mean coverage |
|---|---:|---:|---:|---:|---:|---:|---:|
| positive_breadth_high_dispersion | 855 | 0.019472 | 0.012548 | [-0.009543, 0.048486] | 0.188398 | 0.376797 | 0.958 |
| positive_breadth_low_dispersion | 1319 | 0.031792 | 0.031948 | [-0.005442, 0.069026] | 0.0942304 | 0.282691 | 0.972 |
| negative_breadth_high_dispersion | 1346 | -0.015498 | -0.000441 | [-0.061475, 0.030479] | 0.508815 | 0.508815 | 0.958 |
| negative_breadth_low_dispersion | 1252 | 0.028725 | 0.036872 | [-0.001029, 0.058478] | 0.0584697 | 0.233879 | 0.965 |

Pairwise differences (a minus b), Holm-adjusted within the six contrasts for this horizon:

| Regime A | Regime B | Difference | HAC 95% CI | Raw p | Holm p (6) |
|---|---|---:|---:|---:|---:|
| positive_breadth_high_dispersion | positive_breadth_low_dispersion | -0.012320 | [-0.045232, 0.020591] | 0.463125 | 1 |
| positive_breadth_high_dispersion | negative_breadth_high_dispersion | 0.034970 | [-0.005232, 0.075171] | 0.0882137 | 0.411561 |
| positive_breadth_high_dispersion | negative_breadth_low_dispersion | -0.009253 | [-0.040929, 0.022423] | 0.566955 | 1 |
| positive_breadth_low_dispersion | negative_breadth_high_dispersion | 0.047290 | [-0.004932, 0.099512] | 0.0759218 | 0.411561 |
| positive_breadth_low_dispersion | negative_breadth_low_dispersion | 0.003067 | [-0.022141, 0.028275] | 0.811503 | 1 |
| negative_breadth_high_dispersion | negative_breadth_low_dispersion | -0.044223 | [-0.091818, 0.003372] | 0.0685934 | 0.411561 |

## Coverage diagnostics

| Horizon | Dates with valid outcome | Mean coverage | Minimum coverage |
|---:|---:|---:|---:|
| 5 | 4912 | 0.977 | 0.800 |
| 20 | 4868 | 0.973 | 0.800 |
| 60 | 4772 | 0.964 | 0.800 |

## Interpretation rules

- The omnibus test asks whether the four regimes have equal subsequent cross-sectional mean returns at the stated horizon.
- A significant omnibus test establishes that at least one regime mean differs; pairwise contrasts identify supported differences.
- A regime mean's significance against zero is not evidence that it differs from another regime.
- Results are conditional associations, not causal effects or automatically profitable trading rules.
- No selector comparison, sizing rule, or portfolio test is part of Level 2.
