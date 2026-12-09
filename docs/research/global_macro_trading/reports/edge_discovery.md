# Stage 4.1 — Instrument-level edge discovery

- Generated UTC: 2026-12-09T22:07:00.142004+00:00
- Instruments analyzed: 15
- Scope: univariate instrument behavior and self-predictability only.
- Price series use log returns; rates/yields use changes in basis points.
- No risk statistics, cross-asset correlations, cross-instrument lead/lag, regime analysis, p-values or backtests.

## Method

- Return autocorrelation: lags 1, 2, 3, 5, 10 and 20 usable observations; no crossing continuity breaks.
- Trailing cumulative movement: 1, 2, 3, 5, 10 and 20 observations versus forward horizons 1, 5 and 20.
- Price targets are converted from simple to log returns. Yield targets remain in basis points.
- Pearson/Spearman association and sign agreement/reversal are descriptive only, not significance tests.
- Commodity targets are included only with status VENDOR_CONTINUOUS_ASSUMPTION.
- BTC/ETH Monday Friday-to-Sunday return is a separate predictor, never merged into daily returns.
- Volume proxies CNYRUBF/IMOEXF are excluded.

## Candidate momentum relationships

Compact descriptive shortlist (N >= 100), sorted by absolute Spearman correlation. Not a significance ranking.

| Instrument | Predictor | Lookback | Target | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| VIX | trailing_log_return | 20 | forward_log_return | 20 | 1180 | -0.2986 | -0.3523 | 0.3817 | 0.6183 |
| US13W | trailing_yield_change_bps | 20 | forward_yield_change_bps | 20 | 11825 | 0.2531 | 0.2826 | 0.5785 | 0.4215 |
| CNYRUB_TOM | trailing_log_return | 20 | forward_log_return | 20 | 4457 | 0.1004 | 0.2345 | 0.5727 | 0.4273 |
| US13W | trailing_yield_change_bps | 10 | forward_yield_change_bps | 20 | 12155 | 0.1658 | 0.2216 | 0.5538 | 0.4462 |
| CNYRUB_TOM | trailing_log_return | 10 | forward_log_return | 20 | 4576 | 0.0454 | 0.2088 | 0.5538 | 0.4462 |
| VIX | trailing_log_return | 5 | forward_log_return | 5 | 8737 | -0.2170 | -0.2073 | 0.4366 | 0.5634 |
| RGBI | trailing_log_return | 1 | forward_log_return | 1 | 8283 | -0.1301 | 0.2008 | 0.5681 | 0.4319 |
| RGBI | trailing_log_return | 2 | forward_log_return | 1 | 8168 | 0.3655 | 0.1888 | 0.5649 | 0.4351 |
| VIX | trailing_log_return | 3 | forward_log_return | 5 | 9744 | -0.1752 | -0.1757 | 0.4494 | 0.5506 |
| RGBI | trailing_log_return | 3 | forward_log_return | 1 | 8054 | 0.3510 | 0.1689 | 0.5566 | 0.4434 |
| VIX | trailing_log_return | 20 | forward_log_return | 5 | 3737 | -0.1870 | -0.1686 | 0.4470 | 0.5530 |
| VIX | trailing_log_return | 10 | forward_log_return | 5 | 6860 | -0.1632 | -0.1683 | 0.4503 | 0.5497 |
| US13W | trailing_yield_change_bps | 20 | forward_yield_change_bps | 5 | 12331 | 0.1005 | 0.1674 | 0.5531 | 0.4469 |
| VIX | trailing_log_return | 10 | forward_log_return | 20 | 2712 | -0.1106 | -0.1655 | 0.4423 | 0.5577 |
| CNYRUB_TOM | trailing_log_return | 5 | forward_log_return | 20 | 4647 | 0.0090 | 0.1592 | 0.5427 | 0.4573 |
| US13W | trailing_yield_change_bps | 5 | forward_yield_change_bps | 20 | 12328 | 0.0832 | 0.1587 | 0.5422 | 0.4578 |
| RGBI | trailing_log_return | 2 | forward_log_return | 5 | 7821 | 0.0440 | 0.1523 | 0.5591 | 0.4409 |
| RGBI | trailing_log_return | 10 | forward_log_return | 20 | 6723 | -0.1351 | 0.1493 | 0.5536 | 0.4464 |
| RGBI | trailing_log_return | 20 | forward_log_return | 20 | 6425 | -0.0706 | 0.1487 | 0.5600 | 0.4400 |
| RGBI | trailing_log_return | 1 | forward_log_return | 20 | 7059 | 0.1690 | 0.1486 | 0.5552 | 0.4448 |
| VIX | trailing_log_return | 2 | forward_log_return | 5 | 10061 | -0.1392 | -0.1454 | 0.4589 | 0.5411 |
| RGBI | trailing_log_return | 5 | forward_log_return | 1 | 7852 | 0.3302 | 0.1430 | 0.5476 | 0.4524 |
| RGBI | trailing_log_return | 3 | forward_log_return | 20 | 6975 | -0.1506 | 0.1374 | 0.5585 | 0.4415 |
| RGBI | trailing_log_return | 2 | forward_log_return | 20 | 7018 | -0.1461 | 0.1369 | 0.5611 | 0.4389 |
| RGBI | trailing_log_return | 5 | forward_log_return | 20 | 6894 | -0.1465 | 0.1354 | 0.5552 | 0.4448 |
| RGBI | trailing_log_return | 1 | forward_log_return | 5 | 7895 | 0.0242 | 0.1350 | 0.5479 | 0.4521 |
| CNYRUB_TOM | trailing_log_return | 20 | forward_log_return | 5 | 4630 | 0.0338 | 0.1309 | 0.5496 | 0.4504 |
| RGBI | trailing_log_return | 3 | forward_log_return | 5 | 7750 | 0.0336 | 0.1303 | 0.5488 | 0.4512 |
| RGBI | trailing_log_return | 10 | forward_log_return | 1 | 7522 | 0.3064 | 0.1287 | 0.5413 | 0.4587 |
| ETHUSDT_SPOT | trailing_log_return | 20 | forward_log_return | 20 | 3270 | 0.0885 | 0.1278 | 0.5566 | 0.4434 |
| VIX | trailing_log_return | 3 | forward_log_return | 1 | 11188 | -0.1094 | -0.1269 | 0.4465 | 0.5535 |
| RGBI | trailing_log_return | 20 | forward_log_return | 1 | 7045 | 0.2358 | 0.1246 | 0.5373 | 0.4627 |
| VIX | trailing_log_return | 10 | forward_log_return | 1 | 8169 | -0.1079 | -0.1233 | 0.4661 | 0.5339 |
| VIX | trailing_log_return | 3 | forward_log_return | 20 | 4459 | -0.0962 | -0.1232 | 0.4494 | 0.5506 |
| US13W | trailing_yield_change_bps | 10 | forward_yield_change_bps | 5 | 12737 | 0.0542 | 0.1222 | 0.5276 | 0.4724 |
| CNYRUB_TOM | trailing_log_return | 3 | forward_log_return | 20 | 4680 | 0.0327 | 0.1172 | 0.5353 | 0.4647 |
| RGBI | trailing_log_return | 20 | forward_log_return | 5 | 6914 | 0.0158 | 0.1160 | 0.5483 | 0.4517 |
| VIX | trailing_log_return | 5 | forward_log_return | 20 | 3737 | -0.0889 | -0.1145 | 0.4685 | 0.5315 |
| RGBI | trailing_log_return | 10 | forward_log_return | 5 | 7332 | 0.0198 | 0.1135 | 0.5359 | 0.4641 |
| VIX | trailing_log_return | 20 | forward_log_return | 1 | 4704 | -0.1254 | -0.1122 | 0.4672 | 0.5328 |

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
