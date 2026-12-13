# H4-A2 — CNY/RUB signed-return Ljung–Box diagnostic

- Processing version: 2026-12-09-fast-pass-v4
- Instrument: CNYRUB_TOM
- Return observations: 3412
- Date range: 2013-04-16 to 2026-12-01
- Input: daily signed log returns; absolute/squared returns excluded.
- Continuity breaks preserved; segment Q statistics summed with summed degrees of freedom.
- Annual Q(20) results are descriptive only.

## Full-sample confirmatory family

| Test | N returns | Segments | Q | df | p-value | Holm p-value |
|---:|---:|---:|---:|---:|---:|---:|
| Q(5) | 3412 | 9 | 118.502 | 45 | 1.56058e-08 | 1.56058e-08 |
| Q(10) | 3412 | 9 | 215.14 | 90 | 2.99725e-12 | 8.99174e-12 |
| Q(20) | 3412 | 9 | 318.062 | 180 | 9.92499e-10 | 1.985e-09 |

## Annual stability diagnostics (Q20, unadjusted descriptive p-values)

| Year | N returns | Segments | Q | df | p-value |
|---:|---:|---:|---:|---:|---:|
| 2013 | 168 | 1 | 15.9251 | 20 | 0.721257 |
| 2014 | 248 | 1 | 92.9348 | 20 | 2.26422e-11 |
| 2015 | 250 | 1 | 15.1084 | 20 | 0.77017 |
| 2016 | 250 | 2 | 41.4966 | 40 | 0.405292 |
| 2017 | 252 | 1 | 53.9934 | 20 | 5.79789e-05 |
| 2018 | 249 | 3 | 39.3612 | 60 | 0.981901 |
| 2019 | 250 | 1 | 30.332 | 20 | 0.0646497 |
| 2020 | 250 | 1 | 23.0486 | 20 | 0.286413 |
| 2021 | 253 | 2 | 50.4893 | 40 | 0.123709 |
| 2022 | 252 | 1 | 35.5882 | 20 | 0.0171864 |
| 2023 | 254 | 1 | 24.2215 | 20 | 0.232851 |
| 2024 | 250 | 3 | 81.1779 | 60 | 0.0357063 |
| 2025 | 254 | 1 | 14.0127 | 20 | 0.829854 |
| 2026 | 232 | 1 | 26.8663 | 20 | 0.139068 |

## Interpretation boundary

A significant result rejects the joint zero-autocorrelation null at the tested lags; it does not establish predictive usefulness, stable sign, or a tradable edge. Proceed to an OOS predictor design only if the full-sample Holm family survives. This diagnostic is not a strategy and does not reopen H4-A.

The segmented Q aggregation uses a chi-square reference with summed segment degrees of freedom. Treat this as a continuity-aware approximation; annual results are descriptive and not separately confirmatory.
