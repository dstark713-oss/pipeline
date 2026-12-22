# H6 M3 — Continuous Factor State report

## Run

- Run UTC: 2026-12-22T21:03:59.030236+00:00
- Code commit: fc9c7c9da11dfdd65b7f30a24a66f4c8e1177c8e
- Decision rows: 13484
- Monthly expanding folds: 443
- PCA components: fixed at 8 for every valid M3 fold
- Observed valid-fold component range: [8, 8]
- Minimum adjacent-fold mean loading cosine: 0.7124254583890958
- Observed minimum adjacent-fold principal cosine: 0.036341323388280104
- L2 ridge quantile alpha: 1.0
- Minimum complete training observations per period: 400
- Minimum approved adjacent-fold factor subspace cosine: 0.5
- Quantiles: 0.25, 0.5, 0.75
- Confirmatory hypotheses: 20/20
- Fit records: 8860; fitted: 2114

## Stability and local gates

- Profiles passing stability gates: 0/20
- Distinct instruments: 0/10
- Horizons represented: none
- OOD is reported as a diagnostic; no post-hoc OOD-share cutoff is imposed.
- Local statistical confirmation and M3 family verdict remain pending the fixed Holm(140) calculation.

## Confirmatory inference

| Instrument | Horizon | Status | N | HAC lag | Joint p-value |
|---|---:|---|---:|---:|---:|
| BRENT_FUT_YAHOO | H5 | TESTED | 2445 | 4 | 0.00457728 |
| BRENT_FUT_YAHOO | H20 | TESTED | 2428 | 19 | 0.111566 |
| BTCUSDT_SPOT | H5 | TESTED | 2452 | 4 | 0.00319945 |
| BTCUSDT_SPOT | H20 | TESTED | 2452 | 19 | 0.0122243 |
| CNYRUB_TOM | H5 | TESTED | 2452 | 4 | 0.00527903 |
| CNYRUB_TOM | H20 | TESTED | 2452 | 19 | 0.0590491 |
| COPPER_FUT_YAHOO | H5 | TESTED | 2438 | 4 | 0.0936158 |
| COPPER_FUT_YAHOO | H20 | TESTED | 2375 | 19 | 0.388841 |
| ETHUSDT_SPOT | H5 | TESTED | 2452 | 4 | 0.00177197 |
| ETHUSDT_SPOT | H20 | TESTED | 2452 | 19 | 0.00450486 |
| GOLD_FUT_YAHOO | H5 | TESTED | 2445 | 4 | 0.0863373 |
| GOLD_FUT_YAHOO | H20 | TESTED | 2396 | 19 | 0.00636784 |
| IMOEX | H5 | TESTED | 2452 | 4 | 0.564051 |
| IMOEX | H20 | TESTED | 2452 | 19 | 0.210344 |
| NASDAQ100_INDEX | H5 | TESTED | 2452 | 4 | 0.0178041 |
| NASDAQ100_INDEX | H20 | TESTED | 2452 | 19 | 0.466053 |
| RGBI | H5 | TESTED | 2446 | 4 | 3.12412e-05 |
| RGBI | H20 | TESTED | 2428 | 19 | 0.00965196 |
| SP500_INDEX | H5 | TESTED | 2452 | 4 | 0.0183486 |
| SP500_INDEX | H20 | TESTED | 2452 | 19 | 0.464562 |

## Stability detail

| Instrument | Horizon | Stable | Support periods | OOS N | Coverage | 2024 degradation | OOD share |
|---|---:|---:|---:|---:|---:|---:|---:|
| BRENT_FUT_YAHOO | H5 | FAIL | 3/4 | 2288 | 0.1701 | 0.0242 | 0.8294 |
| BRENT_FUT_YAHOO | H20 | FAIL | 3/4 | 2197 | 0.1633 | 0.0743 | 0.8349 |
| BTCUSDT_SPOT | H5 | FAIL | 4/4 | 2305 | 0.1713 | -0.0028 | 0.8287 |
| BTCUSDT_SPOT | H20 | FAIL | 4/4 | 2261 | 0.1681 | -0.0393 | 0.8319 |
| CNYRUB_TOM | H5 | FAIL | 3/4 | 2294 | 0.1705 | 0.0905 | 0.8295 |
| CNYRUB_TOM | H20 | FAIL | 3/4 | 2222 | 0.1652 | 0.0718 | 0.8348 |
| COPPER_FUT_YAHOO | H5 | FAIL | 3/4 | 2281 | 0.1695 | 0.0077 | 0.8294 |
| COPPER_FUT_YAHOO | H20 | FAIL | 3/4 | 2154 | 0.1601 | 0.0091 | 0.8369 |
| ETHUSDT_SPOT | H5 | FAIL | 4/4 | 2305 | 0.1713 | 0.0070 | 0.8287 |
| ETHUSDT_SPOT | H20 | FAIL | 4/4 | 2261 | 0.1681 | -0.0386 | 0.8319 |
| GOLD_FUT_YAHOO | H5 | FAIL | 3/4 | 2288 | 0.1701 | 0.0009 | 0.8294 |
| GOLD_FUT_YAHOO | H20 | FAIL | 3/4 | 2170 | 0.1613 | 0.0325 | 0.8369 |
| IMOEX | H5 | FAIL | 3/4 | 2294 | 0.1705 | 0.0323 | 0.8295 |
| IMOEX | H20 | FAIL | 3/4 | 2222 | 0.1652 | 0.1206 | 0.8348 |
| NASDAQ100_INDEX | H5 | FAIL | 3/4 | 2295 | 0.1706 | 0.0227 | 0.8294 |
| NASDAQ100_INDEX | H20 | FAIL | 3/4 | 2221 | 0.1651 | 0.1532 | 0.8349 |
| RGBI | H5 | FAIL | 3/4 | 2288 | 0.1701 | 0.0017 | 0.8295 |
| RGBI | H20 | FAIL | 3/4 | 2198 | 0.1634 | 0.0320 | 0.8348 |
| SP500_INDEX | H5 | FAIL | 3/4 | 2295 | 0.1706 | 0.0143 | 0.8294 |
| SP500_INDEX | H20 | FAIL | 3/4 | 2221 | 0.1651 | 0.0838 | 0.8349 |

## Interpretation boundary

M3 is a continuous conditional-association challenger. It does not emit a directional forecast, trading signal, volatility forecast, VaR/ES, portfolio weight, or Selector input.
The q25/q50/q75 surfaces are descriptive conditional profiles. The 20 joint tests concern the mean cumulative-return association with continuous factor scores and use HAC lag H-1.
No final branch verdict is assigned before raw p-values from EDA (40), HMM-A (40), HMM-B (40), and M3 (20) are combined in the registered Holm family of 140.
