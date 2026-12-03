# RS selector 240/60 — falsification report

## Primary result
- Mean RS advantage: 0.013574 log-return units (135.74 bp per 60-session outcome).
- HAC/Newey–West: n=4010, lag=299, SE=0.003900, p=0.000501254.
- Circular block-bootstrap 95% CI (block=300): [0.005340, 0.020736].
- Median date advantage: 0.012744; positive-date share: 0.633.
- Verdict: Positive historical evidence for a modest selector advantage over random.

## Non-overlapping diagnostic
| metric | fixed_calendar_offset | hac_lag | n | mean | se | t_stat | p_value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rs_advantage_nonoverlap | 0 | 4 | 68 | 0.013304689855481677 | 0.004959054728556886 | 2.682908454078187 | 0.007298496596117742 |
- The 60-session sampled origins still share the 240-session formation history; HAC lag 4 is used for this diagnostic.

## Dependence sensitivity
| series | hac_lag | n | mean | se | t_stat | p_value | block_length | ci95_low | ci95_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full_daily | 59.0 | 4010 | 0.013573945971695648 | 0.004298244088567177 | 3.1580212040076425 | 0.0015884400367017141 | NA | NA | NA |
| full_daily | 119.0 | 4010 | 0.013573945971695648 | 0.0038857994006081145 | 3.4932184017454353 | 0.00047723602221563365 | NA | NA | NA |
| full_daily | 239.0 | 4010 | 0.013573945971695648 | 0.003954488667310768 | 3.4325413760577415 | 0.0005979526351214894 | NA | NA | NA |
| full_daily | 299.0 | 4010 | 0.013573945971695648 | 0.003900463596563118 | 3.480085286184004 | 0.0005012541893730202 | NA | NA | NA |
| full_daily_bootstrap | NA | 4010 | 0.013573945971695648 | NA | NA | NA | 60.0 | 0.004976927169531066 | 0.022288447124115787 |
| full_daily_bootstrap | NA | 4010 | 0.013573945971695648 | NA | NA | NA | 120.0 | 0.005344763099313903 | 0.020745977169046182 |
| full_daily_bootstrap | NA | 4010 | 0.013573945971695648 | NA | NA | NA | 240.0 | 0.004805032128378317 | 0.021128882565687228 |
| full_daily_bootstrap | NA | 4010 | 0.013573945971695648 | NA | NA | NA | 300.0 | 0.005339989075161627 | 0.02073586396567589 |

## Chronological periods
| period | n_lag59 | mean_lag59 | se_lag59 | t_stat_lag59 | p_value_lag59 | n_lag119 | mean_lag119 | se_lag119 | t_stat_lag119 | p_value_lag119 | n_lag239 | mean_lag239 | se_lag239 | t_stat_lag239 | p_value_lag239 | n_lag299 | mean_lag299 | se_lag299 | t_stat_lag299 | p_value_lag299 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005_2012 | 901 | 0.014362982488742626 | 0.00381389254384072 | 3.765964122911185 | 0.00016590761656921834 | 901 | 0.014362982488742626 | 0.0044396772150142325 | 3.2351411584989704 | 0.0012158260603342904 | 901 | 0.014362982488742626 | 0.005037354867345851 | 2.8512945517992434 | 0.004354161395280461 | 901 | 0.014362982488742626 | 0.005074132224491116 | 2.830628342599623 | 0.004645666856886965 |
| 2013_2019 | 1760 | 0.01902591244958834 | 0.006845339194259104 | 2.779396595211026 | 0.005445998942284799 | 1760 | 0.01902591244958834 | 0.006274099795898029 | 3.032452952378503 | 0.002425749077254837 | 1760 | 0.01902591244958834 | 0.00589392949572245 | 3.2280522635020485 | 0.001246362005578148 | 1760 | 0.01902591244958834 | 0.005684592924718445 | 3.3469261038653326 | 0.0008171298964512605 |
| 2020_2026 | 1349 | 0.005933928993971069 | 0.00847952261760864 | 0.6997951726254764 | 0.4840552299226686 | 1349 | 0.005933928993971069 | 0.007057992830084902 | 0.840738880985756 | 0.4004942336733357 | 1349 | 0.005933928993971069 | 0.007381740241549101 | 0.8038658635766083 | 0.4214744466498076 | 1349 | 0.005933928993971069 | 0.0071611002950187465 | 0.8286336944755129 | 0.4073117156634608 |

## Coverage
- calendar_dates: 5496
- valid_dates: 4010
- mean_signal_cohort: 28.227438136826784
- mean_selected_coverage: 0.9678054862842893
- mean_random_coverage: 0.9738239600997506
- mean_coverage_gap: -0.006018473815461361

## Method
- PIT TOP50 membership at formation date only; select ten highest 240-session cumulative log-return scores relative to the same-date PIT cohort median; SECID ascending breaks ties.
- Target: cumulative log adjusted-close return over the next 60 source-calendar sessions, minus the median available outcome from the same formation-date cohort.
- Random TOP10 is uniform without replacement from the signal-valid cohort. With complete outcomes, its expected mean equals the cohort mean exactly; finite-population standard error is exact. Vectorized Monte Carlo is used only when future outcomes are missing.
- HAC retains missing calendar dates; primary lag is 299 sessions, matching the 240-session formation plus 60-session outcome information span; sensitivity lags are 59/119/239/299. primary circular moving-block bootstrap uses 300-session blocks; sensitivity blocks are 60/120/240/300. The non-overlap diagnostic uses every 60th calendar date, fixed offset zero.
- Bottom-10 is a direction placebo. Name contribution and leave-one-selected-name-out estimates are concentration diagnostics. A shuffled-score TOP10 has the same distribution as uniform random TOP10 and is covered by the matched-random benchmark.

## Limits
- 240/60 was chosen after prior DM-001 inspection; this is historical walk-forward evidence, not untouched confirmation.
- Universe inference is limited to liquidity-selected PIT TOP50.
- Adjusted prices apply specified corporate-action scale adjustments, not cash-dividend reinvestment; returns are not total returns.
- Terminal disappearances and other missing outcomes remain missing, never zero-imputed; coverage asymmetry is shown.
- No costs, slippage, capacity, optimization, or live execution.
- A positive result is selector evidence, not standalone alpha or a ready-to-trade strategy.
