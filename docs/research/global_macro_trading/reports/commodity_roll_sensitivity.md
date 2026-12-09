# Commodity Continuous-Futures Sensitivity Check

- Generated UTC: 2026-12-09T21:27:45.045061+00:00
- Sample cutoff: 2026-12-01 inclusive
- Processed DB: C:\Users\Danil\Desktop\pipeline\data\gm_dataset\global_macro_processed.sqlite
- Decision panel DB: C:\Users\Danil\Desktop\pipeline\data\gm_dataset\global_macro_decision_panel.sqlite
- Source access: read-only; no production data mutated.

## What this check answers

It quantifies whether a small set of possible transition/outlier intervals materially changes (1) each commodity's daily-return distribution, (2) correlations with other assets on exactly matching return intervals, and (3) forward close-to-close labels reconstructed with the decision panel's anchor/horizon convention.

Three stress screens are kept separate: calendar-month boundary intervals; robust 8-sigma return candidates; and their union. The base sample retains every currently usable interval. None of the stress screens is treated as a confirmed roll classification or a data-cleaning recommendation.

## Instrument summary

| Instrument | Usable observations | Return intervals | Month-boundary intervals | 8σ intervals |
|---|---:|---:|---:|---:|
| BRENT_FUT_YAHOO | 4746 | 4652 | 224 | 12 |
| GOLD_FUT_YAHOO | 3750 | 3743 | 178 | 7 |
| COPPER_FUT_YAHOO | 6293 | 6009 | 289 | 4 |

## BRENT_FUT_YAHOO

### Daily return distribution

| Scenario | N | Mean | Std | Δ Std % vs base | Median | Q01 | Q05 | Q95 | Q99 | Max abs | Excluded intervals | Excluded share |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BASE_ALL_OBSERVED_INTERVALS | 4652 | 0.0004 | 0.0239 | 0.00% | 0.0008 | -0.0675 | -0.0367 | 0.0348 | 0.0652 | 0.2440 | 0 | 0.00% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 4428 | 0.0007 | 0.0235 | -1.48% | 0.0010 | -0.0648 | -0.0353 | 0.0346 | 0.0643 | 0.2440 | 224 | 4.82% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 4640 | 0.0005 | 0.0224 | -6.23% | 0.0008 | -0.0644 | -0.0359 | 0.0344 | 0.0629 | 0.1461 | 12 | 0.26% |
| UNION_STRESS | 4417 | 0.0008 | 0.0221 | -7.71% | 0.0010 | -0.0620 | -0.0349 | 0.0342 | 0.0621 | 0.1461 | 235 | 5.05% |

### Exact-interval cross-asset correlations

Correlations are paired only where the commodity return and the other instrument's return or yield-change feature have identical start and end dates. Yield changes remain in bps. Values are descriptive, not predictive.

| Other instrument | Base N | Base corr | Month N / corr | 8σ N / corr | Union N / corr |
|---|---:|---:|---:|---:|---:|
| BTCUSDT_SPOT | 2401 | 0.042 | 2326 / 0.042 | 2391 / 0.036 | 2317 / 0.036 |
| CNYRUB_TOM | 3064 | -0.161 | 2937 / -0.167 | 3055 / -0.141 | 2929 / -0.144 |
| DXY | 4647 | -0.140 | 4424 / -0.141 | 4635 / -0.166 | 4413 / -0.168 |
| ETHUSDT_SPOT | 1780 | 0.065 | 1725 / 0.069 | 1770 / 0.060 | 1716 / 0.063 |
| IMOEX | 4172 | 0.256 | 4000 / 0.265 | 4162 / 0.252 | 3991 / 0.259 |
| NASDAQ100_INDEX | 4643 | 0.186 | 4420 / 0.192 | 4631 / 0.181 | 4409 / 0.185 |
| RGBI | 4083 | 0.093 | 3916 / 0.095 | 4074 / 0.090 | 3908 / 0.091 |
| SP500_INDEX | 4643 | 0.254 | 4420 / 0.263 | 4631 / 0.247 | 4409 / 0.255 |
| US10Y | 4641 | 0.222 | 4418 / 0.224 | 4629 / 0.236 | 4407 / 0.238 |
| US13W | 4631 | 0.038 | 4408 / 0.040 | 4621 / 0.036 | 4399 / 0.038 |
| US5Y | 4641 | 0.194 | 4418 / 0.194 | 4629 / 0.207 | 4407 / 0.207 |
| VIX | 4481 | -0.173 | 4287 / -0.180 | 4469 / -0.174 | 4276 / -0.181 |

### Forward-label sensitivity

Labels are reconstructed from processed closes: anchor is the last usable close strictly before decision date; H ends at the H-th usable close on/after decision date. A stress label is removed if any one-day interval inside its path is flagged. These are research labels, not executable P&L. Decision dates overlap and labels are not independent observations.

| Scenario | Horizon | Base N | Stress N | Flagged labels | Flagged share | Base mean | Stress mean | Δ mean (pp) | Base std | Stress std | Δ std % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BASE_ALL_OBSERVED_INTERVALS | 1 | 6739 | 6739 | 0 | 0.00% | -0.0001 | -0.0001 | 0.000 | 0.0248 | 0.0248 | 0.00% |
| BASE_ALL_OBSERVED_INTERVALS | 5 | 6330 | 6330 | 0 | 0.00% | 0.0020 | 0.0020 | 0.000 | 0.0529 | 0.0529 | 0.00% |
| BASE_ALL_OBSERVED_INTERVALS | 20 | 5398 | 5398 | 0 | 0.00% | 0.0088 | 0.0088 | 0.000 | 0.1082 | 0.1082 | 0.00% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 1 | 6739 | 6290 | 449 | 6.66% | -0.0001 | 0.0002 | 0.032 | 0.0248 | 0.0243 | -2.09% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 5 | 6330 | 4706 | 1624 | 25.66% | 0.0020 | 0.0030 | 0.099 | 0.0529 | 0.0484 | -8.49% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 20 | 5398 | 255 | 5143 | 95.28% | 0.0088 | 0.0094 | 0.067 | 0.1082 | 0.1039 | -3.97% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 1 | 6739 | 6725 | 14 | 0.21% | -0.0001 | -0.0000 | 0.013 | 0.0248 | 0.0235 | -5.38% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 5 | 6330 | 6260 | 70 | 1.11% | 0.0020 | 0.0021 | 0.009 | 0.0529 | 0.0479 | -9.41% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 20 | 5398 | 5223 | 175 | 3.24% | 0.0088 | 0.0077 | -0.101 | 0.1082 | 0.0916 | -15.40% |
| UNION_STRESS | 1 | 6739 | 6277 | 462 | 6.86% | -0.0001 | 0.0003 | 0.043 | 0.0248 | 0.0229 | -7.72% |
| UNION_STRESS | 5 | 6330 | 4657 | 1673 | 26.43% | 0.0020 | 0.0040 | 0.198 | 0.0529 | 0.0445 | -15.86% |
| UNION_STRESS | 20 | 5398 | 246 | 5152 | 95.44% | 0.0088 | 0.0099 | 0.118 | 0.1082 | 0.0830 | -23.33% |

### Interpretation limits

- Calendar-month boundary is only a stress proxy, not an exchange expiry date or an identified roll.
- An 8-sigma robust outlier is a sensitivity flag, not proof of a bad observation or roll.
- The stress samples deliberately remove flagged intervals only for comparison; they do not recommend deleting genuine market shocks.
- No dated-contract identity is present in the Yahoo continuous series, so this cannot validate investable contract P&L or reconstruct roll yield.
- No predictive model is fitted; this measures descriptive distribution, matched-interval correlation, and forward-label sensitivity only. Daily decision dates and forward labels overlap, so label counts are not independent sample sizes.

## GOLD_FUT_YAHOO

### Daily return distribution

| Scenario | N | Mean | Std | Δ Std % vs base | Median | Q01 | Q05 | Q95 | Q99 | Max abs | Excluded intervals | Excluded share |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BASE_ALL_OBSERVED_INTERVALS | 3743 | 0.0003 | 0.0108 | 0.00% | 0.0003 | -0.0304 | -0.0165 | 0.0168 | 0.0293 | 0.1078 | 0 | 0.00% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 3565 | 0.0001 | 0.0107 | -0.95% | 0.0002 | -0.0310 | -0.0165 | 0.0162 | 0.0284 | 0.1078 | 178 | 4.76% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 3736 | 0.0004 | 0.0103 | -4.43% | 0.0003 | -0.0288 | -0.0164 | 0.0168 | 0.0287 | 0.0559 | 7 | 0.19% |
| UNION_STRESS | 3558 | 0.0002 | 0.0102 | -5.65% | 0.0002 | -0.0288 | -0.0164 | 0.0161 | 0.0282 | 0.0559 | 185 | 4.94% |

### Exact-interval cross-asset correlations

Correlations are paired only where the commodity return and the other instrument's return or yield-change feature have identical start and end dates. Yield changes remain in bps. Values are descriptive, not predictive.

| Other instrument | Base N | Base corr | Month N / corr | 8σ N / corr | Union N / corr |
|---|---:|---:|---:|---:|---:|
| BTCUSDT_SPOT | 2401 | 0.102 | 2326 / 0.106 | 2396 / 0.103 | 2321 / 0.108 |
| CNYRUB_TOM | 3081 | -0.008 | 2954 / -0.014 | 3075 / 0.004 | 2948 / -0.002 |
| DXY | 3738 | -0.376 | 3561 / -0.376 | 3731 / -0.386 | 3554 / -0.386 |
| ETHUSDT_SPOT | 1779 | 0.109 | 1724 / 0.117 | 1774 / 0.109 | 1719 / 0.117 |
| IMOEX | 3362 | 0.062 | 3226 / 0.068 | 3355 / 0.041 | 3219 / 0.046 |
| NASDAQ100_INDEX | 3734 | 0.079 | 3557 / 0.093 | 3727 / 0.065 | 3550 / 0.080 |
| RGBI | 3352 | 0.048 | 3217 / 0.054 | 3345 / 0.031 | 3210 / 0.036 |
| SP500_INDEX | 3734 | 0.073 | 3557 / 0.086 | 3727 / 0.054 | 3550 / 0.066 |
| US10Y | 3734 | -0.249 | 3557 / -0.238 | 3727 / -0.259 | 3550 / -0.248 |
| US13W | 3724 | -0.091 | 3547 / -0.086 | 3718 / -0.098 | 3541 / -0.092 |
| US5Y | 3734 | -0.274 | 3557 / -0.264 | 3727 / -0.287 | 3550 / -0.278 |
| VIX | 3602 | -0.033 | 3448 / -0.043 | 3595 / -0.018 | 3441 / -0.029 |

### Forward-label sensitivity

Labels are reconstructed from processed closes: anchor is the last usable close strictly before decision date; H ends at the H-th usable close on/after decision date. A stress label is removed if any one-day interval inside its path is flagged. These are research labels, not executable P&L. Decision dates overlap and labels are not independent observations.

| Scenario | Horizon | Base N | Stress N | Flagged labels | Flagged share | Base mean | Stress mean | Δ mean (pp) | Base std | Stress std | Δ std % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BASE_ALL_OBSERVED_INTERVALS | 1 | 5424 | 5424 | 0 | 0.00% | 0.0004 | 0.0004 | 0.000 | 0.0110 | 0.0110 | 0.00% |
| BASE_ALL_OBSERVED_INTERVALS | 5 | 5389 | 5389 | 0 | 0.00% | 0.0016 | 0.0016 | 0.000 | 0.0233 | 0.0233 | 0.00% |
| BASE_ALL_OBSERVED_INTERVALS | 20 | 5240 | 5240 | 0 | 0.00% | 0.0052 | 0.0052 | 0.000 | 0.0441 | 0.0441 | 0.00% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 1 | 5424 | 5065 | 359 | 6.62% | 0.0004 | 0.0001 | -0.026 | 0.0110 | 0.0108 | -1.32% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 5 | 5389 | 4053 | 1336 | 24.79% | 0.0016 | 0.0009 | -0.068 | 0.0233 | 0.0236 | 1.29% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 20 | 5240 | 244 | 4996 | 95.34% | 0.0052 | 0.0053 | 0.006 | 0.0441 | 0.0400 | -9.13% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 1 | 5424 | 5415 | 9 | 0.17% | 0.0004 | 0.0005 | 0.008 | 0.0110 | 0.0105 | -4.32% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 5 | 5389 | 5343 | 46 | 0.85% | 0.0016 | 0.0019 | 0.033 | 0.0233 | 0.0221 | -4.93% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 20 | 5240 | 5079 | 161 | 3.07% | 0.0052 | 0.0057 | 0.045 | 0.0441 | 0.0420 | -4.58% |
| UNION_STRESS | 1 | 5424 | 5056 | 368 | 6.78% | 0.0004 | 0.0002 | -0.017 | 0.0110 | 0.0103 | -6.00% |
| UNION_STRESS | 5 | 5389 | 4014 | 1375 | 25.51% | 0.0016 | 0.0013 | -0.029 | 0.0233 | 0.0222 | -4.62% |
| UNION_STRESS | 20 | 5240 | 233 | 5007 | 95.55% | 0.0052 | 0.0067 | 0.148 | 0.0441 | 0.0382 | -13.24% |

### Interpretation limits

- Calendar-month boundary is only a stress proxy, not an exchange expiry date or an identified roll.
- An 8-sigma robust outlier is a sensitivity flag, not proof of a bad observation or roll.
- The stress samples deliberately remove flagged intervals only for comparison; they do not recommend deleting genuine market shocks.
- No dated-contract identity is present in the Yahoo continuous series, so this cannot validate investable contract P&L or reconstruct roll yield.
- No predictive model is fitted; this measures descriptive distribution, matched-interval correlation, and forward-label sensitivity only. Daily decision dates and forward labels overlap, so label counts are not independent sample sizes.

## COPPER_FUT_YAHOO

### Daily return distribution

| Scenario | N | Mean | Std | Δ Std % vs base | Median | Q01 | Q05 | Q95 | Q99 | Max abs | Excluded intervals | Excluded share |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BASE_ALL_OBSERVED_INTERVALS | 6009 | 0.0003 | 0.0163 | 0.00% | 0.0001 | -0.0439 | -0.0252 | 0.0255 | 0.0442 | 0.2225 | 0 | 0.00% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 5720 | 0.0002 | 0.0162 | -0.11% | 0.0000 | -0.0442 | -0.0251 | 0.0255 | 0.0443 | 0.2225 | 289 | 4.81% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 6005 | 0.0003 | 0.0158 | -2.75% | 0.0001 | -0.0424 | -0.0252 | 0.0255 | 0.0439 | 0.0908 | 4 | 0.07% |
| UNION_STRESS | 5716 | 0.0003 | 0.0158 | -3.00% | 0.0000 | -0.0428 | -0.0249 | 0.0254 | 0.0441 | 0.0908 | 293 | 4.88% |

### Exact-interval cross-asset correlations

Correlations are paired only where the commodity return and the other instrument's return or yield-change feature have identical start and end dates. Yield changes remain in bps. Values are descriptive, not predictive.

| Other instrument | Base N | Base corr | Month N / corr | 8σ N / corr | Union N / corr |
|---|---:|---:|---:|---:|---:|
| BTCUSDT_SPOT | 2400 | 0.109 | 2325 / 0.111 | 2397 / 0.114 | 2322 / 0.116 |
| CNYRUB_TOM | 3079 | -0.055 | 2952 / -0.054 | 3076 / -0.061 | 2949 / -0.059 |
| DXY | 5996 | -0.275 | 5709 / -0.272 | 5992 / -0.276 | 5705 / -0.273 |
| ETHUSDT_SPOT | 1778 | 0.129 | 1723 / 0.133 | 1775 / 0.132 | 1720 / 0.137 |
| IMOEX | 5382 | 0.281 | 5157 / 0.283 | 5378 / 0.289 | 5153 / 0.291 |
| NASDAQ100_INDEX | 5991 | 0.223 | 5704 / 0.222 | 5987 / 0.225 | 5700 / 0.224 |
| RGBI | 4801 | 0.091 | 4600 / 0.094 | 4797 / 0.090 | 4596 / 0.092 |
| SP500_INDEX | 5991 | 0.290 | 5704 / 0.290 | 5987 / 0.292 | 5700 / 0.292 |
| US10Y | 5982 | 0.143 | 5695 / 0.138 | 5978 / 0.145 | 5691 / 0.140 |
| US13W | 5972 | 0.051 | 5685 / 0.053 | 5968 / 0.041 | 5681 / 0.043 |
| US5Y | 5982 | 0.115 | 5695 / 0.112 | 5978 / 0.115 | 5691 / 0.113 |
| VIX | 5825 | -0.230 | 5567 / -0.233 | 5821 / -0.227 | 5563 / -0.229 |

### Forward-label sensitivity

Labels are reconstructed from processed closes: anchor is the last usable close strictly before decision date; H ends at the H-th usable close on/after decision date. A stress label is removed if any one-day interval inside its path is flagged. These are research labels, not executable P&L. Decision dates overlap and labels are not independent observations.

| Scenario | Horizon | Base N | Stress N | Flagged labels | Flagged share | Base mean | Stress mean | Δ mean (pp) | Base std | Stress std | Δ std % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BASE_ALL_OBSERVED_INTERVALS | 1 | 8622 | 8622 | 0 | 0.00% | 0.0003 | 0.0003 | 0.000 | 0.0161 | 0.0161 | 0.00% |
| BASE_ALL_OBSERVED_INTERVALS | 5 | 7576 | 7576 | 0 | 0.00% | 0.0009 | 0.0009 | 0.000 | 0.0343 | 0.0343 | 0.00% |
| BASE_ALL_OBSERVED_INTERVALS | 20 | 5873 | 5873 | 0 | 0.00% | 0.0043 | 0.0043 | 0.000 | 0.0629 | 0.0629 | 0.00% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 1 | 8622 | 8054 | 568 | 6.59% | 0.0003 | 0.0002 | -0.010 | 0.0161 | 0.0161 | -0.18% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 5 | 7576 | 5717 | 1859 | 24.54% | 0.0009 | 0.0011 | 0.018 | 0.0343 | 0.0332 | -3.21% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 20 | 5873 | 289 | 5584 | 95.08% | 0.0043 | 0.0008 | -0.344 | 0.0629 | 0.0551 | -12.34% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 1 | 8622 | 8618 | 4 | 0.05% | 0.0003 | 0.0004 | 0.003 | 0.0161 | 0.0158 | -1.94% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 5 | 7576 | 7550 | 26 | 0.34% | 0.0009 | 0.0013 | 0.036 | 0.0343 | 0.0329 | -4.05% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 20 | 5873 | 5804 | 69 | 1.17% | 0.0043 | 0.0053 | 0.102 | 0.0629 | 0.0611 | -2.86% |
| UNION_STRESS | 1 | 8622 | 8050 | 572 | 6.63% | 0.0003 | 0.0003 | -0.006 | 0.0161 | 0.0158 | -2.26% |
| UNION_STRESS | 5 | 7576 | 5701 | 1875 | 24.75% | 0.0009 | 0.0013 | 0.031 | 0.0343 | 0.0323 | -5.71% |
| UNION_STRESS | 20 | 5873 | 285 | 5588 | 95.15% | 0.0043 | 0.0010 | -0.325 | 0.0629 | 0.0539 | -14.27% |

### Interpretation limits

- Calendar-month boundary is only a stress proxy, not an exchange expiry date or an identified roll.
- An 8-sigma robust outlier is a sensitivity flag, not proof of a bad observation or roll.
- The stress samples deliberately remove flagged intervals only for comparison; they do not recommend deleting genuine market shocks.
- No dated-contract identity is present in the Yahoo continuous series, so this cannot validate investable contract P&L or reconstruct roll yield.
- No predictive model is fitted; this measures descriptive distribution, matched-interval correlation, and forward-label sensitivity only. Daily decision dates and forward labels overlap, so label counts are not independent sample sizes.

## Decision rule

Do not remove genuine market shocks because they are statistically influential. If the stress screens barely move distribution summaries, matched-interval dependence and forward-label statistics, the continuous series can be retained for exploratory macro EDA with an explicit vendor-roll caveat. If sensitivity is material, quarantine only the affected interval class for the affected analysis, not the entire instrument, and keep both base/stress results visible. Neither outcome validates the Yahoo series for actual futures P&L; that still requires dated-contract identity, expiry/roll construction and execution-cost treatment.

## Important distinction

This report does not determine whether Yahoo's BZ=F/GC=F/HG=F series is front-month, volume-selected or back-adjusted. It is an impact test under transparent exclusion scenarios, not a reconstruction of the continuous contract methodology.
