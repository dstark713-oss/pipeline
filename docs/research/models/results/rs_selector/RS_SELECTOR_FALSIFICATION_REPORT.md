> **PROVISIONAL, NOT ACCEPTED (2026-12-04):** This run used HAC lag 299 and 300-session bootstrap blocks, but subsequent code review found that the HAC lag-covariance terms were normalized by the number of available lagged pairs rather than by the number of valid observations in the sample mean. The HAC standard error and p-values below are therefore provisional and must be recalculated with the corrected runner. The bootstrap is unaffected by this specific defect; its 300-session 95% interval remains positive. Do not advance to Layer 2 until the corrected report is pushed and reviewed.

# RS selector 240/60 — falsification report

## Primary result
- Mean RS advantage: 0.013574 log-return units (135.74 bp per 60-session outcome).
- HAC/Newey–West: n=4010, lag=299, SE=0.003893, p=0.000489443.
- Circular block-bootstrap 95% CI (block=300): [0.005340, 0.020736].
- Median date advantage: 0.012744; positive-date share: 0.633.
- Verdict: Positive historical evidence for a modest selector advantage over random.

## Non-overlapping diagnostic
| metric | fixed_calendar_offset | hac_lag | n | mean | se | t_stat | p_value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rs_advantage_nonoverlap | 0 | 4 | 68 | 0.013304689855481677 | 0.004885778140002765 | 2.723146543750787 | 0.006466336772535285 |
- The 60-session sampled origins still share the 240-session formation history; HAC lag 4 is used for this diagnostic.

## Dependence sensitivity
| series | hac_lag | n | mean | se | t_stat | p_value | block_length | ci95_low | ci95_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full_daily | 59.0 | 4010 | 0.013573945971695648 | 0.004312947036659636 | 3.1472554279749807 | 0.0016481091866736195 | NA | NA | NA |
| full_daily | 119.0 | 4010 | 0.013573945971695648 | 0.003869851177267302 | 3.5076144662702244 | 0.00045214378906423443 | NA | NA | NA |
| full_daily | 239.0 | 4010 | 0.013573945971695648 | 0.003957237578053191 | 3.4301569476082627 | 0.000603232219588959 | NA | NA | NA |
| full_daily | 299.0 | 4010 | 0.013573945971695648 | 0.0038933224131672516 | 3.486468504583242 | 0.0004894430124042611 | NA | NA | NA |
| full_daily_bootstrap | NA | 4010 | 0.013573945971695648 | NA | NA | NA | 60.0 | 0.004976927169531066 | 0.022288447124115787 |
| full_daily_bootstrap | NA | 4010 | 0.013573945971695648 | NA | NA | NA | 120.0 | 0.005344763099313903 | 0.020745977169046182 |
| full_daily_bootstrap | NA | 4010 | 0.013573945971695648 | NA | NA | NA | 240.0 | 0.004805032128378317 | 0.021128882565687228 |
| full_daily_bootstrap | NA | 4010 | 0.013573945971695648 | NA | NA | NA | 300.0 | 0.005339989075161627 | 0.02073586396567589 |

## Chronological periods
| period | n_lag59 | mean_lag59 | se_lag59 | t_stat_lag59 | p_value_lag59 | n_lag119 | mean_lag119 | se_lag119 | t_stat_lag119 | p_value_lag119 | n_lag239 | mean_lag239 | se_lag239 | t_stat_lag239 | p_value_lag239 | n_lag299 | mean_lag299 | se_lag299 | t_stat_lag299 | p_value_lag299 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005_2012 | 901 | 0.014362982488742626 | 0.003859295123423747 | 3.721659533516215 | 0.0001979177625116916 | 901 | 0.014362982488742626 | 0.004555878519613082 | 3.152626310580914 | 0.0016180880057363547 | 901 | 0.014362982488742626 | 0.005290960147349822 | 2.71462685197825 | 0.006635048412370505 | 901 | 0.014362982488742626 | 0.005286987546785164 | 2.7166666010923866 | 0.006594299739286537 |
| 2013_2019 | 1760 | 0.01902591244958834 | 0.006867836428139866 | 2.7702920197156553 | 0.0056006055212286035 | 1760 | 0.01902591244958834 | 0.006254265299094559 | 3.0420699378299085 | 0.002349572964575373 | 1760 | 0.01902591244958834 | 0.0058662664063905785 | 3.243274534695857 | 0.0011816429228167212 | 1760 | 0.01902591244958834 | 0.005627093298758384 | 3.381126176419787 | 0.0007218938547102409 |
| 2020_2026 | 1349 | 0.005933928993971069 | 0.00851448613810882 | 0.6969215637585234 | 0.4858518819544799 | 1349 | 0.005933928993971069 | 0.006930389771799115 | 0.8562186528263089 | 0.391876846978912 | 1349 | 0.005933928993971069 | 0.0073611726718206295 | 0.8061119142995783 | 0.42017832240989883 | 1349 | 0.005933928993971069 | 0.007027159020916018 | 0.8444278799311359 | 0.3984303484461157 |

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
