# H4-A2 — CNY/RUB Ljung–Box conditional sign-randomization check

- Processing version: 2026-12-09-fast-pass-v4
- Instrument: CNYRUB_TOM
- Return observations: 3412
- Date range: 2013-04-16 to 2026-12-01
- Monte Carlo repetitions per lag: 9999
- Base seed: 29; per-lag seed = base seed + lag
- Statistic: sum of within-continuity-segment Ljung–Box Q statistics.
- Null generation: within each continuity segment, permute the observed signs across the fixed absolute-return path.
- This preserves segment-level positive/negative/zero sign counts, the complete observed magnitude path (including volatility clustering), dates, missing positions and continuity breaks.
- Validity requires signs to be exchangeable across dates within each segment, conditional on the magnitude path and segment sign counts; this is a sensitivity test, not an assumption-free bootstrap.
- Holm correction across the fixed Q(5), Q(10), Q(20) family.

## Conditional randomization results

| Test | N returns | Segments | Observed Q | Null Q 95% | Null Q 99% | Exceedances | p-value | Holm p-value |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Q(5) | 3412 | 9 | 118.502 | 209.045 | 251.692 | 7344 | 0.7345 | 1 |
| Q(10) | 3412 | 9 | 215.14 | 322.745 | 369.066 | 6804 | 0.6805 | 1 |
| Q(20) | 3412 | 9 | 318.062 | 458.246 | 509.078 | 7954 | 0.7955 | 1 |

## Interpretation and limitations

This test asks whether the observed signed-return autocorrelation statistic is unusually large relative to permutations of the observed signs within each continuity segment. It conditions on the exact absolute-return path and segment-level sign counts, retaining volatility clustering and unconditional sign imbalance while removing chronological sign ordering.

The randomization null is stronger and different from the generic null of zero autocorrelation: it assumes sign assignments are exchangeable across dates within each segment, conditional on observed magnitudes and segment sign counts. Chronological sign-magnitude dependence or other sign non-exchangeability can affect validity. Read this alongside the asymptotic segmented Ljung–Box result; do not silently substitute one null for the other.

An ordinary moving-block bootstrap of the observed signed returns would retain much of the serial dependence being tested and is not an appropriate null generator for this question. This conditional sign-randomization check is used instead.

A surviving result remains a diagnostic of serial structure, not proof of predictive OOS value or a tradable edge. No predictive model is trained here.
