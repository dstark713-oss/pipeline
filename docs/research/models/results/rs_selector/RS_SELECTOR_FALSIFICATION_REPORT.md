> **SUPERSEDED FOR INFERENCE (2026-12-04):** This report records the initial run with HAC lag 59 and 60-session bootstrap blocks. Those settings do not cover dependence from the rolling 240-session formation history. Keep the point estimate as descriptive history only; do not use the reported p-values, confidence interval, non-overlapping p-value, or period p-values as confirmatory evidence. The corrected runner now uses HAC lag 299 and bootstrap blocks of 300, with predeclared sensitivities. Corrected local rerun is pending.

# RS selector 240/60 — falsification report

## Primary result
- Mean RS advantage: 0.013574 log-return units (135.74 bp per 60-session outcome).
- HAC/Newey–West: n=4010, lag=59, SE=0.004313, p=0.00164811.
- Circular block-bootstrap 95% CI: [0.004977, 0.022288].
- Median date advantage: 0.012744; positive-date share: 0.633.
- Verdict: Positive historical evidence for a modest selector advantage over random.

## Non-overlapping diagnostic
| metric | fixed_calendar_offset | n | mean | se | t_stat | p_value |
| --- | --- | --- | --- | --- | --- | --- |
| rs_advantage_nonoverlap | 0 | 68 | 0.013304689855481677 | 0.0009633411646963054 | 13.810984460189655 | 2.188205642987107e-43 |

## Chronological periods
| period | n | mean | se | t_stat | p_value |
| --- | --- | --- | --- | --- | --- |
| 2005_2012 | 901 | 0.014362982488742626 | 0.003859295123423747 | 3.721659533516215 | 0.0001979177625116916 |
| 2013_2019 | 1760 | 0.01902591244958834 | 0.006867836428139866 | 2.7702920197156553 | 0.0056006055212286035 |
| 2020_2026 | 1349 | 0.005933928993971069 | 0.00851448613810882 | 0.6969215637585234 | 0.4858518819544799 |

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
- HAC retains missing calendar dates; circular moving-block bootstrap uses 60-session blocks. The non-overlap diagnostic uses every 60th calendar date, fixed offset zero.
- Bottom-10 is a direction placebo. Name contribution and leave-one-selected-name-out estimates are concentration diagnostics. A shuffled-score TOP10 has the same distribution as uniform random TOP10 and is covered by the matched-random benchmark.

## Limits
- 240/60 was chosen after prior DM-001 inspection; this is historical walk-forward evidence, not untouched confirmation.
- Universe inference is limited to liquidity-selected PIT TOP50.
- Adjusted prices apply specified corporate-action scale adjustments, not cash-dividend reinvestment; returns are not total returns.
- Terminal disappearances and other missing outcomes remain missing, never zero-imputed; coverage asymmetry is shown.
- No costs, slippage, capacity, optimization, or live execution.
- A positive result is selector evidence, not standalone alpha or a ready-to-trade strategy.
