# Commodity Continuous-Futures Sensitivity Check

- Generated UTC: 2026-12-09T21:36:03.140768+00:00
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

Labels are reconstructed from processed closes: anchor is the last usable close strictly before decision date; H ends at the H-th usable close on/after decision date. A stress label is removed if any one-day interval inside its path is flagged. The report deduplicates identical start/end target paths for distribution statistics, while also showing the number of calendar decision labels that map to them. This avoids overweighting closed-market dates that reuse the same next tradable close. These are research labels, not executable P&L.

| Scenario | Horizon | Decision labels | Unique base paths | Unique stress paths | Unique flagged paths | Flagged path share | Base mean | Stress mean | Δ mean (pp) | Base std | Stress std | Δ std % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BASE_ALL_OBSERVED_INTERVALS | 1 | 6739 | 4652 | 4652 | 0 | 0.00% | 0.0004 | 0.0004 | 0.000 | 0.0239 | 0.0239 | 0.00% |
| BASE_ALL_OBSERVED_INTERVALS | 5 | 6330 | 4354 | 4354 | 0 | 0.00% | 0.0023 | 0.0023 | 0.000 | 0.0533 | 0.0533 | 0.00% |
| BASE_ALL_OBSERVED_INTERVALS | 20 | 5398 | 3723 | 3723 | 0 | 0.00% | 0.0090 | 0.0090 | 0.000 | 0.1079 | 0.1079 | 0.00% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 1 | 6739 | 4652 | 4428 | 224 | 4.82% | 0.0004 | 0.0007 | 0.026 | 0.0239 | 0.0235 | -1.48% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 5 | 6330 | 4354 | 3278 | 1076 | 24.71% | 0.0023 | 0.0030 | 0.071 | 0.0533 | 0.0493 | -7.60% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 20 | 5398 | 3723 | 202 | 3521 | 94.57% | 0.0090 | 0.0054 | -0.362 | 0.1079 | 0.1080 | 0.11% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 1 | 6739 | 4652 | 4640 | 12 | 0.26% | 0.0004 | 0.0005 | 0.008 | 0.0239 | 0.0224 | -6.23% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 5 | 6330 | 4354 | 4305 | 49 | 1.13% | 0.0023 | 0.0024 | 0.012 | 0.0533 | 0.0481 | -9.87% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 20 | 5398 | 3723 | 3603 | 120 | 3.22% | 0.0090 | 0.0079 | -0.119 | 0.1079 | 0.0910 | -15.61% |
| UNION_STRESS | 1 | 6739 | 4652 | 4417 | 235 | 5.05% | 0.0004 | 0.0008 | 0.031 | 0.0239 | 0.0221 | -7.71% |
| UNION_STRESS | 5 | 6330 | 4354 | 3244 | 1110 | 25.49% | 0.0023 | 0.0040 | 0.172 | 0.0533 | 0.0452 | -15.27% |
| UNION_STRESS | 20 | 5398 | 3723 | 193 | 3530 | 94.82% | 0.0090 | 0.0059 | -0.317 | 0.1079 | 0.0819 | -24.05% |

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

Labels are reconstructed from processed closes: anchor is the last usable close strictly before decision date; H ends at the H-th usable close on/after decision date. A stress label is removed if any one-day interval inside its path is flagged. The report deduplicates identical start/end target paths for distribution statistics, while also showing the number of calendar decision labels that map to them. This avoids overweighting closed-market dates that reuse the same next tradable close. These are research labels, not executable P&L.

| Scenario | Horizon | Decision labels | Unique base paths | Unique stress paths | Unique flagged paths | Flagged path share | Base mean | Stress mean | Δ mean (pp) | Base std | Stress std | Δ std % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BASE_ALL_OBSERVED_INTERVALS | 1 | 5424 | 3743 | 3743 | 0 | 0.00% | 0.0003 | 0.0003 | 0.000 | 0.0108 | 0.0108 | 0.00% |
| BASE_ALL_OBSERVED_INTERVALS | 5 | 5389 | 3715 | 3715 | 0 | 0.00% | 0.0014 | 0.0014 | 0.000 | 0.0234 | 0.0234 | 0.00% |
| BASE_ALL_OBSERVED_INTERVALS | 20 | 5240 | 3614 | 3614 | 0 | 0.00% | 0.0051 | 0.0051 | 0.000 | 0.0440 | 0.0440 | 0.00% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 1 | 5424 | 3743 | 3565 | 178 | 4.76% | 0.0003 | 0.0001 | -0.016 | 0.0108 | 0.0107 | -0.95% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 5 | 5389 | 3715 | 2833 | 882 | 23.74% | 0.0014 | 0.0009 | -0.054 | 0.0234 | 0.0237 | 1.12% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 20 | 5240 | 3614 | 190 | 3424 | 94.74% | 0.0051 | 0.0039 | -0.117 | 0.0440 | 0.0399 | -9.28% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 1 | 5424 | 3743 | 3736 | 7 | 0.19% | 0.0003 | 0.0004 | 0.007 | 0.0108 | 0.0103 | -4.43% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 5 | 5389 | 3715 | 3683 | 32 | 0.86% | 0.0014 | 0.0018 | 0.038 | 0.0234 | 0.0221 | -5.54% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 20 | 5240 | 3614 | 3502 | 112 | 3.10% | 0.0051 | 0.0057 | 0.056 | 0.0440 | 0.0421 | -4.41% |
| UNION_STRESS | 1 | 5424 | 3743 | 3558 | 185 | 4.94% | 0.0003 | 0.0002 | -0.009 | 0.0108 | 0.0102 | -5.65% |
| UNION_STRESS | 5 | 5389 | 3715 | 2806 | 909 | 24.47% | 0.0014 | 0.0013 | -0.012 | 0.0234 | 0.0222 | -5.42% |
| UNION_STRESS | 20 | 5240 | 3614 | 181 | 3433 | 94.99% | 0.0051 | 0.0059 | 0.079 | 0.0440 | 0.0374 | -14.95% |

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

Labels are reconstructed from processed closes: anchor is the last usable close strictly before decision date; H ends at the H-th usable close on/after decision date. A stress label is removed if any one-day interval inside its path is flagged. The report deduplicates identical start/end target paths for distribution statistics, while also showing the number of calendar decision labels that map to them. This avoids overweighting closed-market dates that reuse the same next tradable close. These are research labels, not executable P&L.

| Scenario | Horizon | Decision labels | Unique base paths | Unique stress paths | Unique flagged paths | Flagged path share | Base mean | Stress mean | Δ mean (pp) | Base std | Stress std | Δ std % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BASE_ALL_OBSERVED_INTERVALS | 1 | 8622 | 6009 | 6009 | 0 | 0.00% | 0.0003 | 0.0003 | 0.000 | 0.0163 | 0.0163 | 0.00% |
| BASE_ALL_OBSERVED_INTERVALS | 5 | 7576 | 5256 | 5256 | 0 | 0.00% | 0.0011 | 0.0011 | 0.000 | 0.0342 | 0.0342 | 0.00% |
| BASE_ALL_OBSERVED_INTERVALS | 20 | 5873 | 4060 | 4060 | 0 | 0.00% | 0.0043 | 0.0043 | 0.000 | 0.0628 | 0.0628 | 0.00% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 1 | 8622 | 6009 | 5720 | 289 | 4.81% | 0.0003 | 0.0002 | -0.005 | 0.0163 | 0.0162 | -0.11% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 5 | 7576 | 5256 | 4014 | 1242 | 23.63% | 0.0011 | 0.0011 | -0.000 | 0.0342 | 0.0334 | -2.41% |
| CALENDAR_MONTH_BOUNDARY_STRESS | 20 | 5873 | 4060 | 222 | 3838 | 94.53% | 0.0043 | -0.0002 | -0.446 | 0.0628 | 0.0570 | -9.21% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 1 | 8622 | 6009 | 6005 | 4 | 0.07% | 0.0003 | 0.0003 | 0.005 | 0.0163 | 0.0158 | -2.75% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 5 | 7576 | 5256 | 5238 | 18 | 0.34% | 0.0011 | 0.0014 | 0.034 | 0.0342 | 0.0329 | -3.78% |
| ROBUST_8SIGMA_OUTLIER_STRESS | 20 | 5873 | 4060 | 4011 | 49 | 1.21% | 0.0043 | 0.0054 | 0.110 | 0.0628 | 0.0609 | -3.04% |
| UNION_STRESS | 1 | 8622 | 6009 | 5716 | 293 | 4.88% | 0.0003 | 0.0003 | -0.000 | 0.0163 | 0.0158 | -3.00% |
| UNION_STRESS | 5 | 7576 | 5256 | 4002 | 1254 | 23.86% | 0.0011 | 0.0012 | 0.014 | 0.0342 | 0.0326 | -4.82% |
| UNION_STRESS | 20 | 5873 | 4060 | 218 | 3842 | 94.63% | 0.0043 | 0.0000 | -0.424 | 0.0628 | 0.0555 | -11.60% |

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
