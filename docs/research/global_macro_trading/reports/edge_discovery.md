# Stage 4.1 — Instrument-level edge discovery

- Generated UTC: 2026-12-09T22:11:49.714190+00:00
- Instruments analyzed: 15
- Scope: univariate instrument behavior and self-predictability only.
- Price series use log returns; rates/yields use changes in basis points.
- No risk statistics, cross-asset correlations, cross-instrument lead/lag, regime analysis, p-values or backtests.

## Method

- Return autocorrelation: lags 1, 2, 3, 5, 10 and 20 usable observations; no crossing continuity breaks.
- Trailing cumulative movement: 1, 2, 3, 5, 10 and 20 observations versus forward horizons 1, 5 and 20.
- Price targets are converted from simple to log returns. Yield targets remain in basis points.
- Pearson/Spearman association and sign agreement/reversal are descriptive only, not significance tests.
- Repeated calendar decision labels mapping to the same predictor and target observation intervals are deduplicated before association statistics.
- Commodity targets are included only with status VENDOR_CONTINUOUS_ASSUMPTION.
- BTC/ETH Monday Friday-to-Sunday return is a separate predictor, never merged into daily returns.
- Volume proxies CNYRUBF/IMOEXF are excluded.

## Candidate momentum relationships

Compact descriptive shortlist (N >= 100), sorted by absolute Spearman correlation. Not a significance ranking.

| Instrument | Predictor | Lookback | Target | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| VIX | trailing_log_return | 20 | forward_log_return | 20 | 854 | -0.2796 | -0.3310 | 0.3892 | 0.6108 |
| US13W | trailing_yield_change_bps | 20 | forward_yield_change_bps | 20 | 8137 | 0.2536 | 0.2826 | 0.5793 | 0.4207 |
| CNYRUB_TOM | trailing_log_return | 20 | forward_log_return | 20 | 3074 | 0.1274 | 0.2310 | 0.5711 | 0.4289 |
| US13W | trailing_yield_change_bps | 10 | forward_yield_change_bps | 20 | 8367 | 0.1606 | 0.2176 | 0.5542 | 0.4458 |
| RGBI | trailing_log_return | 1 | forward_log_return | 1 | 5716 | -0.0025 | 0.2175 | 0.5751 | 0.4249 |
| CNYRUB_TOM | trailing_log_return | 10 | forward_log_return | 20 | 3153 | 0.0807 | 0.2065 | 0.5526 | 0.4474 |
| VIX | trailing_log_return | 5 | forward_log_return | 5 | 6245 | -0.2161 | -0.2033 | 0.4384 | 0.5616 |
| VIX | trailing_log_return | 10 | forward_log_return | 5 | 4916 | -0.1731 | -0.1771 | 0.4492 | 0.5508 |
| RGBI | trailing_log_return | 2 | forward_log_return | 1 | 5627 | 0.0583 | 0.1749 | 0.5614 | 0.4386 |
| US13W | trailing_yield_change_bps | 20 | forward_yield_change_bps | 5 | 8482 | 0.1060 | 0.1716 | 0.5541 | 0.4459 |
| VIX | trailing_log_return | 3 | forward_log_return | 5 | 6816 | -0.1757 | -0.1712 | 0.4485 | 0.5515 |
| VIX | trailing_log_return | 20 | forward_log_return | 5 | 2713 | -0.1932 | -0.1692 | 0.4481 | 0.5519 |
| US13W | trailing_yield_change_bps | 5 | forward_yield_change_bps | 20 | 8482 | 0.0887 | 0.1647 | 0.5471 | 0.4529 |
| RGBI | trailing_log_return | 3 | forward_log_return | 1 | 5542 | 0.0210 | 0.1625 | 0.5610 | 0.4390 |
| RGBI | trailing_log_return | 10 | forward_log_return | 20 | 4613 | -0.0071 | 0.1624 | 0.5566 | 0.4434 |
| VIX | trailing_log_return | 10 | forward_log_return | 20 | 1962 | -0.1096 | -0.1604 | 0.4452 | 0.5548 |
| RGBI | trailing_log_return | 20 | forward_log_return | 20 | 4403 | 0.0161 | 0.1558 | 0.5629 | 0.4371 |
| CNYRUB_TOM | trailing_log_return | 5 | forward_log_return | 20 | 3196 | 0.0492 | 0.1490 | 0.5403 | 0.4597 |
| RGBI | trailing_log_return | 5 | forward_log_return | 20 | 4731 | 0.0164 | 0.1484 | 0.5570 | 0.4430 |
| VIX | trailing_log_return | 2 | forward_log_return | 5 | 7109 | -0.1481 | -0.1444 | 0.4578 | 0.5422 |
| RGBI | trailing_log_return | 3 | forward_log_return | 20 | 4783 | 0.0164 | 0.1386 | 0.5592 | 0.4408 |
| RGBI | trailing_log_return | 5 | forward_log_return | 1 | 5408 | 0.0107 | 0.1363 | 0.5521 | 0.4479 |
| RGBI | trailing_log_return | 1 | forward_log_return | 5 | 5408 | 0.0132 | 0.1363 | 0.5495 | 0.4505 |
| CNYRUB_TOM | trailing_log_return | 20 | forward_log_return | 5 | 3196 | 0.0458 | 0.1307 | 0.5484 | 0.4516 |
| RGBI | trailing_log_return | 2 | forward_log_return | 5 | 5355 | 0.0239 | 0.1293 | 0.5516 | 0.4484 |
| ETHUSDT_SPOT | trailing_log_return | 20 | forward_log_return | 20 | 3270 | 0.0885 | 0.1278 | 0.5566 | 0.4434 |
| RGBI | trailing_log_return | 2 | forward_log_return | 20 | 4811 | 0.0231 | 0.1273 | 0.5539 | 0.4461 |
| RGBI | trailing_log_return | 1 | forward_log_return | 20 | 4839 | 0.0217 | 0.1217 | 0.5519 | 0.4481 |
| US13W | trailing_yield_change_bps | 10 | forward_yield_change_bps | 5 | 8768 | 0.0453 | 0.1213 | 0.5311 | 0.4689 |
| RGBI | trailing_log_return | 3 | forward_log_return | 5 | 5305 | 0.0194 | 0.1209 | 0.5474 | 0.4526 |
| VIX | trailing_log_return | 10 | forward_log_return | 1 | 5971 | -0.1126 | -0.1185 | 0.4744 | 0.5256 |
| RGBI | trailing_log_return | 10 | forward_log_return | 1 | 5170 | 0.0225 | 0.1161 | 0.5459 | 0.4541 |
| VIX | trailing_log_return | 5 | forward_log_return | 20 | 2713 | -0.0947 | -0.1160 | 0.4681 | 0.5319 |
| CNYRUB_TOM | trailing_log_return | 3 | forward_log_return | 20 | 3214 | 0.0477 | 0.1123 | 0.5378 | 0.4622 |
| RGBI | trailing_log_return | 10 | forward_log_return | 5 | 5022 | 0.0225 | 0.1107 | 0.5356 | 0.4644 |
| RGBI | trailing_log_return | 5 | forward_log_return | 5 | 5210 | 0.0286 | 0.1106 | 0.5493 | 0.4507 |
| VIX | trailing_log_return | 3 | forward_log_return | 1 | 7992 | -0.1044 | -0.1081 | 0.4665 | 0.5335 |
| VIX | trailing_log_return | 5 | forward_log_return | 1 | 7402 | -0.1073 | -0.1079 | 0.4764 | 0.5236 |
| RGBI | trailing_log_return | 20 | forward_log_return | 5 | 4731 | -0.0069 | 0.1055 | 0.5473 | 0.4527 |
| VIX | trailing_log_return | 3 | forward_log_return | 20 | 3083 | -0.0842 | -0.1046 | 0.4597 | 0.5403 |

## Return autocorrelation

| Instrument | Series | Lag | N pairs | Autocorrelation |
| --- | --- | ---: | ---: | ---: |
| BRENT_FUT_YAHOO | log_return | 1 | 4565 | -0.0103 |
| BRENT_FUT_YAHOO | log_return | 2 | 4488 | 0.0052 |
| BRENT_FUT_YAHOO | log_return | 3 | 4419 | -0.0287 |
| BRENT_FUT_YAHOO | log_return | 5 | 4294 | 0.0106 |
| BRENT_FUT_YAHOO | log_return | 10 | 4042 | 0.0016 |
| BRENT_FUT_YAHOO | log_return | 20 | 3698 | 0.0558 |
| BTCUSDT_SPOT | log_return | 1 | 4457 | -0.0220 |
| BTCUSDT_SPOT | log_return | 2 | 4456 | 0.0119 |
| BTCUSDT_SPOT | log_return | 3 | 4455 | 0.0113 |
| BTCUSDT_SPOT | log_return | 5 | 4453 | 0.0100 |
| BTCUSDT_SPOT | log_return | 10 | 4448 | 0.0354 |
| BTCUSDT_SPOT | log_return | 20 | 4438 | 0.0189 |
| CNYRUB_TOM | log_return | 1 | 3403 | 0.0039 |
| CNYRUB_TOM | log_return | 2 | 3394 | 0.0778 |
| CNYRUB_TOM | log_return | 3 | 3385 | 0.0132 |
| CNYRUB_TOM | log_return | 5 | 3367 | 0.0352 |
| CNYRUB_TOM | log_return | 10 | 3322 | 0.0168 |
| CNYRUB_TOM | log_return | 20 | 3232 | 0.0409 |
| COPPER_FUT_YAHOO | log_return | 1 | 5776 | -0.0514 |
| COPPER_FUT_YAHOO | log_return | 2 | 5576 | 0.0061 |
| COPPER_FUT_YAHOO | log_return | 3 | 5405 | 0.0232 |
| COPPER_FUT_YAHOO | log_return | 5 | 5121 | -0.0176 |
| COPPER_FUT_YAHOO | log_return | 10 | 4627 | 0.0029 |
| COPPER_FUT_YAHOO | log_return | 20 | 4019 | 0.0150 |
| DXY | log_return | 1 | 9314 | -0.0014 |
| DXY | log_return | 2 | 9268 | -0.0009 |
| DXY | log_return | 3 | 9222 | -0.0114 |
| DXY | log_return | 5 | 9142 | 0.0038 |
| DXY | log_return | 10 | 8947 | -0.0068 |
| DXY | log_return | 20 | 8590 | -0.0009 |
| ETHUSDT_SPOT | log_return | 1 | 3308 | -0.0381 |
| ETHUSDT_SPOT | log_return | 2 | 3307 | 0.0471 |
| ETHUSDT_SPOT | log_return | 3 | 3306 | 0.0113 |
| ETHUSDT_SPOT | log_return | 5 | 3304 | 0.0010 |
| ETHUSDT_SPOT | log_return | 10 | 3299 | 0.0371 |
| ETHUSDT_SPOT | log_return | 20 | 3289 | -0.0074 |
| GOLD_FUT_YAHOO | log_return | 1 | 3736 | -0.0417 |
| GOLD_FUT_YAHOO | log_return | 2 | 3729 | -0.0053 |
| GOLD_FUT_YAHOO | log_return | 3 | 3722 | 0.0227 |
| GOLD_FUT_YAHOO | log_return | 5 | 3708 | 0.0025 |
| GOLD_FUT_YAHOO | log_return | 10 | 3673 | 0.0215 |
| GOLD_FUT_YAHOO | log_return | 20 | 3609 | -0.0018 |
| IMOEX | log_return | 1 | 7132 | 0.0648 |
| IMOEX | log_return | 2 | 7072 | 0.0023 |
| IMOEX | log_return | 3 | 7014 | -0.0229 |
| IMOEX | log_return | 5 | 6908 | -0.0217 |
| IMOEX | log_return | 10 | 6685 | 0.0171 |
| IMOEX | log_return | 20 | 6300 | -0.0602 |
| NASDAQ100_INDEX | log_return | 1 | 9295 | -0.0557 |
| NASDAQ100_INDEX | log_return | 2 | 9294 | -0.0400 |
| NASDAQ100_INDEX | log_return | 3 | 9293 | -0.0018 |
| NASDAQ100_INDEX | log_return | 5 | 9291 | -0.0145 |
| NASDAQ100_INDEX | log_return | 10 | 9286 | -0.0015 |
| NASDAQ100_INDEX | log_return | 20 | 9276 | 0.0079 |
| RGBI | log_return | 1 | 5716 | -0.0025 |
| RGBI | log_return | 2 | 5627 | 0.0716 |
| RGBI | log_return | 3 | 5542 | -0.0447 |
| RGBI | log_return | 5 | 5408 | 0.0392 |
| RGBI | log_return | 10 | 5170 | -0.0073 |
| RGBI | log_return | 20 | 4839 | 0.0117 |
| SP500_INDEX | log_return | 1 | 9295 | -0.0795 |
| SP500_INDEX | log_return | 2 | 9294 | -0.0052 |
| SP500_INDEX | log_return | 3 | 9293 | -0.0046 |
| SP500_INDEX | log_return | 5 | 9291 | -0.0160 |
| SP500_INDEX | log_return | 10 | 9286 | 0.0101 |
| SP500_INDEX | log_return | 20 | 9276 | 0.0112 |
| US10Y | yield_change_bps | 1 | 9202 | 0.0189 |
| US10Y | yield_change_bps | 2 | 9170 | -0.0319 |
| US10Y | yield_change_bps | 3 | 9138 | -0.0118 |
| US10Y | yield_change_bps | 5 | 9074 | -0.0155 |
| US10Y | yield_change_bps | 10 | 8916 | 0.0301 |
| US10Y | yield_change_bps | 20 | 8611 | 0.0146 |
| US13W | yield_change_bps | 1 | 9191 | 0.0812 |
| US13W | yield_change_bps | 2 | 9158 | -0.0614 |
| US13W | yield_change_bps | 3 | 9125 | -0.0265 |
| US13W | yield_change_bps | 5 | 9059 | 0.0532 |
| US13W | yield_change_bps | 10 | 8896 | 0.0850 |
| US13W | yield_change_bps | 20 | 8581 | 0.0921 |
| US5Y | yield_change_bps | 1 | 9202 | 0.0119 |
| US5Y | yield_change_bps | 2 | 9170 | -0.0377 |
| US5Y | yield_change_bps | 3 | 9138 | -0.0114 |
| US5Y | yield_change_bps | 5 | 9074 | -0.0114 |
| US5Y | yield_change_bps | 10 | 8916 | 0.0326 |
| US5Y | yield_change_bps | 20 | 8611 | 0.0165 |
| VIX | log_return | 1 | 8646 | -0.0747 |
| VIX | log_return | 2 | 8319 | -0.0569 |
| VIX | log_return | 3 | 7992 | -0.0304 |
| VIX | log_return | 5 | 7402 | -0.0086 |
| VIX | log_return | 10 | 5971 | 0.0526 |
| VIX | log_return | 20 | 3482 | 0.0136 |

## Instrument series

| Instrument | Series | Usable closes | Returns | First return | Last return |
| --- | --- | ---: | ---: | --- | --- |
| BRENT_FUT_YAHOO | log_return | 4746 | 4652 | 2007-07-31 | 2026-12-01 |
| BTCUSDT_SPOT | log_return | 4459 | 4458 | 2014-09-18 | 2026-12-01 |
| CNYRUB_TOM | log_return | 3421 | 3412 | 2013-04-16 | 2026-12-01 |
| COPPER_FUT_YAHOO | log_return | 6293 | 6009 | 2000-08-31 | 2026-12-01 |
| DXY | log_return | 9406 | 9360 | 1990-01-02 | 2026-12-01 |
| ETHUSDT_SPOT | log_return | 3310 | 3309 | 2017-11-10 | 2026-12-01 |
| GOLD_FUT_YAHOO | log_return | 3750 | 3743 | 2012-01-04 | 2026-12-01 |
| IMOEX | log_return | 7254 | 7193 | 1997-09-23 | 2026-12-01 |
| NASDAQ100_INDEX | log_return | 9297 | 9296 | 1990-01-03 | 2026-12-01 |
| RGBI | log_return | 5908 | 5810 | 2003-01-09 | 2026-12-01 |
| SP500_INDEX | log_return | 9297 | 9296 | 1990-01-03 | 2026-12-01 |
| US10Y | yield_change_bps | 9266 | 9234 | 1990-01-03 | 2026-12-01 |
| US13W | yield_change_bps | 9257 | 9224 | 1990-01-03 | 2026-12-01 |
| US5Y | yield_change_bps | 9266 | 9234 | 1990-01-03 | 2026-12-01 |
| VIX | log_return | 9300 | 8973 | 1990-01-03 | 2026-12-01 |

## Interpretation boundary

- These are exploratory candidates, not validated edges or causal findings.
- The full historical sample has been viewed; this is not independent holdout evidence.
- Commodity results rely on VENDOR_CONTINUOUS_ASSUMPTION, not verified same-contract returns or executable futures P&L.
- Risk, cross-asset dependence, lead/lag and regimes belong to later modules.

## Machine outputs

- data/gm_dataset/edge_discovery/edge_autocorrelation.csv
- data/gm_dataset/edge_discovery/edge_momentum_forward.csv
- data/gm_dataset/edge_discovery/edge_instrument_universe.csv
