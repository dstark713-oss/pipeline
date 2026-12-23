# C9.1 — Component Construction Report

- Generated UTC: 2026-12-23T12:59:22.473538+00:00
- Input fingerprint: e370ff78c9b0f43396dcffdb0b23e006335c02fa06dc90efe3fa319be9b32e94
- Processed version: 2026-12-14-mox-working-saturday-v5
- Decision panel source version: 2026-12-14-mox-working-saturday-v5
- OLS minimum prior history: 504
- Maximum standardized-design condition number: 10000
- Estimator: expanding OLS; current interval excluded from its own estimation history.
- FACTOR excludes the intercept; RESIDUAL includes intercept and regression error.

## Construction coverage

Coverage denominator is the number of unique eligible target intervals, not all factor/target interval keys.

| Target | Eligible target intervals | Matched common intervals | Unmatched target intervals | Match rate | Invalid target rows | Removed stale common duplicates |
|---|---:|---:|---:|---:|---:|---:|
| NASDAQ100_INDEX | 9,296 | 9,068 | 228 | 97.55% | 2 | 3,968 |

Target rows: raw=13,484; eligible=13,482; decision/interval groups=13,482; decision groups missing any factor=446.
Target decision groups missing factor: SP500_INDEX=0, DXY=366, US10Y=70, US13W=84.
Target-row exclusion reasons (non-exclusive counts): feature_status_not_eligible=1, pit_status_not_eligible=0, missing_interval_endpoint=2, invalid_interval_days=2, invalid_feature_age=1, missing_or_mismatched_source_date=2, decision_not_after_interval=2, invalid_or_nonfinite_value=2, interval_length_metadata_mismatch=0, feature_age_metadata_mismatch=0.
Raw feature rows: DXY=13,484, NASDAQ100_INDEX=13,484, SP500_INDEX=13,484, US10Y=13,484, US13W=13,484
Eligible feature rows: DXY=13,426, NASDAQ100_INDEX=13,482, SP500_INDEX=13,482, US10Y=13,447, US13W=13,446

| BTCUSDT_SPOT | 4,458 | 2,390 | 2,068 | 53.61% | 9,026 | 0 |

Target rows: raw=13,484; eligible=4,458; decision/interval groups=4,458; decision groups missing any factor=2,068.
Target decision groups missing factor: SP500_INDEX=2,058, DXY=2,056, US10Y=2,059, US13W=2,067.
Target-row exclusion reasons (non-exclusive counts): feature_status_not_eligible=9,025, pit_status_not_eligible=0, missing_interval_endpoint=9,026, invalid_interval_days=9,026, invalid_feature_age=9,025, missing_or_mismatched_source_date=9,026, decision_not_after_interval=9,026, invalid_or_nonfinite_value=9,026, interval_length_metadata_mismatch=0, feature_age_metadata_mismatch=0.
Raw feature rows: BTCUSDT_SPOT=13,484, DXY=13,484, SP500_INDEX=13,484, US10Y=13,484, US13W=13,484
Eligible feature rows: BTCUSDT_SPOT=4,458, DXY=13,426, SP500_INDEX=13,482, US10Y=13,447, US13W=13,446

## Real-data OLS equivalence validation

Selected first, middle and last successful intervals for each target were independently refit with direct numpy.linalg.lstsq using only prior aligned observations. Coefficients, intercept, standardized-design condition number, FACTOR and RESIDUAL are compared.

| Target | Decision date | Interval end | Prior observations | Direct rank | Direct condition | Condition error | Max abs beta error | Intercept error | FACTOR error | RESIDUAL error |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NASDAQ100_INDEX | 1992-02-13 | 1992-02-12 | 504 | 5 | 1.9883885 | 1.33e-15 | 9.44e-16 | 4.88e-19 | 2.08e-17 | 2.08e-17 |
| NASDAQ100_INDEX | 2009-10-20 | 2009-10-19 | 4,786 | 5 | 1.4135499 | 1.55e-15 | 2.22e-15 | 1.08e-19 | 2.08e-17 | 2.08e-17 |
| NASDAQ100_INDEX | 2026-12-02 | 2026-12-01 | 9,067 | 5 | 1.3918598 | 6.66e-16 | 2.72e-15 | 2.01e-18 | 2.6e-17 | 2.6e-17 |
| BTCUSDT_SPOT | 2017-04-12 | 2017-04-11 | 504 | 5 | 1.5435045 | 6.66e-16 | 1.11e-15 | 1.08e-19 | 0 | 0 |
| BTCUSDT_SPOT | 2022-02-09 | 2022-02-08 | 1,447 | 5 | 1.5327846 | 6.66e-16 | 3.11e-15 | 1.73e-18 | 2.34e-17 | 2.34e-17 |
| BTCUSDT_SPOT | 2026-12-02 | 2026-12-01 | 2,389 | 5 | 1.5140841 | 2.22e-15 | 5.33e-15 | 2.6e-18 | 2.17e-17 | 2.17e-17 |

Validation tolerances: rtol=1e-7, atol=1e-10. Any failed checkpoint aborts the run before output files are replaced.

## Decomposition status

### NASDAQ100_INDEX

- Common intervals: 9,068
- First/last interval end: 1990-01-03 / 2026-12-01
- Successfully decomposed: 8,564
- First decomposable interval end: 1992-02-12

| Status | Rows |
|---|---:|
| INSUFFICIENT_HISTORY | 504 |
| OK | 8,564 |

### BTCUSDT_SPOT

- Common intervals: 2,390
- First/last interval end: 2014-09-18 / 2026-12-01
- Successfully decomposed: 1,886
- First decomposable interval end: 2017-04-11

| Status | Rows |
|---|---:|
| INSUFFICIENT_HISTORY | 504 |
| OK | 1,886 |

## Interpretation limits

- These are statistical components, not causal effects or trading signals.
- Rows without an eligible expanding-OLS estimate are retained with an explicit construction status and no component values.
- No generic EDA, feature selection, labels, model fitting or OOS evaluation is performed in C9.1.
- Intervals without exact common start/end dates and decision dates across the target and all four factors are excluded rather than filled or approximated.
- The target-interval match rate measures unique eligible target intervals matched by at least one complete common interval; it is not the fraction of all factor observations retained.
