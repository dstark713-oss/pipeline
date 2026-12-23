# C9.1 — Component Construction Report

- Generated UTC: 2026-12-23T12:48:51.971073+00:00
- Input fingerprint: e370ff78c9b0f43396dcffdb0b23e006335c02fa06dc90efe3fa319be9b32e94
- Processed version: 2026-12-14-mox-working-saturday-v5
- Decision panel source version: 2026-12-14-mox-working-saturday-v5
- OLS minimum prior history: 504
- Maximum standardized-design condition number: 10000
- Estimator: expanding OLS; current interval excluded from its own estimation history.
- FACTOR excludes the intercept; RESIDUAL includes intercept and regression error.

## Construction coverage

| Target | Complete common intervals | Removed stale duplicates | Unmatched/invalid groups |
|---|---:|---:|---:|
| NASDAQ100_INDEX | 9068 | 3968 | 801 |

Raw feature rows: DXY=13484, NASDAQ100_INDEX=13484, SP500_INDEX=13484, US10Y=13484, US13W=13484
Eligible feature rows: DXY=13426, NASDAQ100_INDEX=13482, SP500_INDEX=13482, US10Y=13447, US13W=13446

| BTCUSDT_SPOT | 2390 | 0 | 13501 |

Raw feature rows: BTCUSDT_SPOT=13484, DXY=13484, SP500_INDEX=13484, US10Y=13484, US13W=13484
Eligible feature rows: BTCUSDT_SPOT=4458, DXY=13426, SP500_INDEX=13482, US10Y=13447, US13W=13446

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
- Intervals without exact common start/end dates across the target and all four factors are excluded rather than filled or approximated.
