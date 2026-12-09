# Stage 4.1 — Instrument-level edge discovery (expanded horizons)

- Generated UTC: 2026-12-09T22:29:31.817700+00:00
- Instruments analyzed: 15
- Primary question: does an instrument's own past movement predict its own future movement?
- Tradable asset series and non-tradable markers are reported separately and never ranked in one combined list.
- Accepted research convention: spot/index proxy series are valid research representations for the asset; this is not a derivatives-arbitrage or contract-execution study.
- Commodity series remain Yahoo vendor continuous proxies under VENDOR_CONTINUOUS_ASSUMPTION.
- Price series use log returns; yield markers use changes in basis points.
- No risk statistics, cross-asset dependencies, lead/lag, regimes, significance tests or backtests are included.

## Method

- Lookbacks (usable-observation intervals): 1, 2, 3, 5, 10, 20, 40, 60, 120, 240.
- Forward horizons (usable observations after decision): 1, 5, 20, 60.
- Return autocorrelation lags: 1, 2, 3, 5, 10, 20, 40, 60, 120, 240.
- A lookback of 240 uses 241 usable closes and measures the cumulative move between the endpoints.
- Pearson/Spearman association, sign continuation and reversal rates are descriptive. No p-values are computed.
- Repeated decision labels with identical predictor and target intervals are deduplicated. Adjacent overlapping but non-identical intervals remain dependent; N is not an independent-sample count.
- BTC/ETH Monday Friday-to-Sunday return remains a separate predictor and is deduplicated by exact weekend and target intervals.
- CNYRUBF/IMOEXF volume proxies are excluded from price prediction.

## Instrument inventory

| Group | Instrument | Series | Usable closes | Return observations | First | Last |
| --- | --- | --- | ---: | ---: | --- | --- |
| tradable_asset | BRENT_FUT_YAHOO | log_return | 4746 | 4652 | 2007-07-31 | 2026-12-01 |
| tradable_asset | BTCUSDT_SPOT | log_return | 4459 | 4458 | 2014-09-18 | 2026-12-01 |
| tradable_asset | CNYRUB_TOM | log_return | 3421 | 3412 | 2013-04-16 | 2026-12-01 |
| tradable_asset | COPPER_FUT_YAHOO | log_return | 6293 | 6009 | 2000-08-31 | 2026-12-01 |
| nontradable_marker | DXY | log_return | 9406 | 9360 | 1990-01-02 | 2026-12-01 |
| tradable_asset | ETHUSDT_SPOT | log_return | 3310 | 3309 | 2017-11-10 | 2026-12-01 |
| tradable_asset | GOLD_FUT_YAHOO | log_return | 3750 | 3743 | 2012-01-04 | 2026-12-01 |
| tradable_asset | IMOEX | log_return | 7254 | 7193 | 1997-09-23 | 2026-12-01 |
| tradable_asset | NASDAQ100_INDEX | log_return | 9297 | 9296 | 1990-01-03 | 2026-12-01 |
| tradable_asset | RGBI | log_return | 5908 | 5810 | 2003-01-09 | 2026-12-01 |
| tradable_asset | SP500_INDEX | log_return | 9297 | 9296 | 1990-01-03 | 2026-12-01 |
| nontradable_marker | US10Y | yield_change_bps | 9266 | 9234 | 1990-01-03 | 2026-12-01 |
| nontradable_marker | US13W | yield_change_bps | 9257 | 9224 | 1990-01-03 | 2026-12-01 |
| nontradable_marker | US5Y | yield_change_bps | 9266 | 9234 | 1990-01-03 | 2026-12-01 |
| nontradable_marker | VIX | log_return | 9300 | 8973 | 1990-01-03 | 2026-12-01 |

## Tradable asset series

Best five descriptive configurations per instrument (N ≥ 100), sorted by absolute Spearman. Full grid is in the machine CSV.

### BRENT_FUT_YAHOO

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_log_return | 60 | 60 | 2778 | -0.2378 | -0.1683 | 0.4417 | 0.5583 |
| trailing_log_return | 240 | 60 | 2154 | -0.1946 | -0.1366 | 0.4926 | 0.5074 |
| trailing_log_return | 20 | 20 | 3385 | 0.1076 | 0.0951 | 0.5564 | 0.4436 |
| trailing_log_return | 40 | 20 | 3163 | 0.0498 | 0.0928 | 0.5264 | 0.4736 |
| trailing_log_return | 40 | 5 | 3321 | 0.0652 | 0.0797 | 0.5305 | 0.4695 |

### BTCUSDT_SPOT

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_log_return | 60 | 60 | 4339 | 0.1207 | 0.1287 | 0.5305 | 0.4695 |
| trailing_log_return | 40 | 60 | 4359 | 0.1098 | 0.1074 | 0.5249 | 0.4751 |
| trailing_log_return | 240 | 60 | 4159 | 0.0947 | 0.1048 | 0.5946 | 0.4054 |
| trailing_log_return | 20 | 60 | 4379 | 0.0876 | 0.0957 | 0.5348 | 0.4652 |
| trailing_log_return | 20 | 20 | 4419 | 0.0877 | 0.0955 | 0.5313 | 0.4687 |

### CNYRUB_TOM

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_log_return | 20 | 20 | 3074 | 0.1274 | 0.2310 | 0.5711 | 0.4289 |
| trailing_log_return | 10 | 20 | 3153 | 0.0807 | 0.2065 | 0.5526 | 0.4474 |
| trailing_log_return | 5 | 20 | 3196 | 0.0492 | 0.1490 | 0.5403 | 0.4597 |
| trailing_log_return | 40 | 20 | 2934 | 0.0601 | 0.1397 | 0.5229 | 0.4771 |
| trailing_log_return | 20 | 5 | 3196 | 0.0458 | 0.1307 | 0.5484 | 0.4516 |

### COPPER_FUT_YAHOO

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_log_return | 240 | 60 | 1937 | 0.1132 | 0.1386 | 0.5817 | 0.4183 |
| trailing_log_return | 10 | 20 | 3754 | -0.0778 | -0.0628 | 0.4777 | 0.5223 |
| trailing_log_return | 60 | 20 | 3257 | -0.0404 | -0.0611 | 0.4626 | 0.5374 |
| trailing_log_return | 20 | 5 | 3881 | -0.0461 | -0.0572 | 0.4694 | 0.5306 |
| trailing_log_return | 20 | 20 | 3570 | -0.0812 | -0.0522 | 0.4708 | 0.5292 |

### ETHUSDT_SPOT

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_log_return | 20 | 20 | 3270 | 0.0885 | 0.1278 | 0.5566 | 0.4434 |
| trailing_log_return | 10 | 20 | 3280 | 0.0878 | 0.0983 | 0.5341 | 0.4659 |
| trailing_log_return | 120 | 60 | 3130 | 0.1255 | 0.0916 | 0.5163 | 0.4837 |
| trailing_log_return | 40 | 20 | 3250 | 0.0152 | 0.0626 | 0.5425 | 0.4575 |
| trailing_log_return | 20 | 5 | 3285 | 0.0685 | 0.0601 | 0.5111 | 0.4889 |

### GOLD_FUT_YAHOO

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_log_return | 240 | 60 | 2214 | 0.1801 | 0.1797 | 0.5615 | 0.4385 |
| trailing_log_return | 240 | 20 | 2414 | 0.1123 | 0.0952 | 0.5238 | 0.4762 |
| trailing_log_return | 240 | 5 | 2489 | 0.0504 | 0.0666 | 0.5356 | 0.4644 |
| trailing_log_return | 1 | 1 | 3736 | -0.0417 | -0.0617 | 0.4741 | 0.5259 |
| trailing_log_return | 240 | 1 | 2509 | 0.0194 | 0.0535 | 0.5327 | 0.4673 |

### IMOEX

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_log_return | 240 | 20 | 2145 | -0.1652 | -0.1258 | 0.4648 | 0.5352 |
| trailing_log_return | 240 | 60 | 1804 | -0.1491 | -0.0888 | 0.4817 | 0.5183 |
| trailing_log_return | 240 | 5 | 2290 | -0.0219 | -0.0781 | 0.4782 | 0.5218 |
| trailing_log_return | 120 | 60 | 3059 | -0.0179 | 0.0778 | 0.5116 | 0.4884 |
| trailing_log_return | 20 | 60 | 4771 | 0.1113 | 0.0648 | 0.5309 | 0.4691 |

### NASDAQ100_INDEX

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_log_return | 60 | 60 | 9177 | 0.0464 | -0.0702 | 0.5815 | 0.4185 |
| trailing_log_return | 5 | 5 | 9287 | -0.0739 | -0.0613 | 0.4950 | 0.5050 |
| trailing_log_return | 2 | 5 | 9290 | -0.0704 | -0.0474 | 0.4986 | 0.5014 |
| trailing_log_return | 3 | 5 | 9289 | -0.0651 | -0.0460 | 0.5047 | 0.4953 |
| trailing_log_return | 40 | 60 | 9197 | 0.0425 | -0.0453 | 0.5677 | 0.4323 |

### RGBI

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_log_return | 1 | 1 | 5716 | -0.0025 | 0.2175 | 0.5751 | 0.4249 |
| trailing_log_return | 2 | 1 | 5627 | 0.0583 | 0.1749 | 0.5614 | 0.4386 |
| trailing_log_return | 3 | 1 | 5542 | 0.0210 | 0.1625 | 0.5610 | 0.4390 |
| trailing_log_return | 10 | 20 | 4613 | -0.0071 | 0.1624 | 0.5566 | 0.4434 |
| trailing_log_return | 20 | 20 | 4403 | 0.0161 | 0.1558 | 0.5629 | 0.4371 |

### SP500_INDEX

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_log_return | 5 | 5 | 9287 | -0.0868 | -0.0894 | 0.4882 | 0.5118 |
| trailing_log_return | 3 | 5 | 9289 | -0.0792 | -0.0727 | 0.4922 | 0.5078 |
| trailing_log_return | 40 | 20 | 9237 | -0.0679 | -0.0682 | 0.5451 | 0.4549 |
| trailing_log_return | 20 | 20 | 9257 | -0.0586 | -0.0637 | 0.5304 | 0.4696 |
| trailing_log_return | 2 | 5 | 9290 | -0.0737 | -0.0606 | 0.4921 | 0.5079 |


## Non-tradable markers

Best five descriptive configurations per instrument (N ≥ 100), sorted by absolute Spearman. Full grid is in the machine CSV.

### DXY

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_log_return | 240 | 60 | 5607 | -0.2184 | -0.1798 | 0.4544 | 0.5456 |
| trailing_log_return | 20 | 20 | 8051 | 0.0576 | 0.0710 | 0.5232 | 0.4768 |
| trailing_log_return | 40 | 20 | 7623 | 0.0517 | 0.0681 | 0.5158 | 0.4842 |
| trailing_log_return | 240 | 20 | 5847 | -0.1024 | -0.0584 | 0.5087 | 0.4913 |
| trailing_log_return | 60 | 20 | 7296 | 0.0467 | 0.0573 | 0.5228 | 0.4772 |

### US10Y

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_yield_change_bps | 120 | 60 | 5894 | -0.0658 | -0.0690 | 0.4855 | 0.5145 |
| trailing_yield_change_bps | 3 | 5 | 9010 | -0.0484 | -0.0398 | 0.4923 | 0.5077 |
| trailing_yield_change_bps | 2 | 5 | 9042 | -0.0479 | -0.0388 | 0.4907 | 0.5093 |
| trailing_yield_change_bps | 10 | 60 | 7654 | 0.0191 | 0.0376 | 0.5095 | 0.4905 |
| trailing_yield_change_bps | 40 | 20 | 7820 | 0.0083 | 0.0373 | 0.5207 | 0.4793 |

### US13W

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_yield_change_bps | 120 | 60 | 5705 | 0.5224 | 0.5707 | 0.6742 | 0.3258 |
| trailing_yield_change_bps | 60 | 60 | 6725 | 0.5254 | 0.5425 | 0.6554 | 0.3446 |
| trailing_yield_change_bps | 40 | 60 | 7065 | 0.5051 | 0.5186 | 0.6481 | 0.3519 |
| trailing_yield_change_bps | 240 | 60 | 4739 | 0.4663 | 0.5133 | 0.6469 | 0.3531 |
| trailing_yield_change_bps | 120 | 20 | 6385 | 0.3959 | 0.4604 | 0.6346 | 0.3654 |

### US5Y

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_yield_change_bps | 240 | 60 | 5048 | 0.1395 | 0.1328 | 0.5496 | 0.4504 |
| trailing_yield_change_bps | 240 | 20 | 5248 | 0.0903 | 0.1002 | 0.5504 | 0.4496 |
| trailing_yield_change_bps | 20 | 60 | 7494 | 0.0769 | 0.0846 | 0.5247 | 0.4753 |
| trailing_yield_change_bps | 40 | 20 | 7820 | 0.0761 | 0.0838 | 0.5270 | 0.4730 |
| trailing_yield_change_bps | 10 | 60 | 7654 | 0.0637 | 0.0759 | 0.5265 | 0.4735 |

### VIX

| Predictor | Lookback | Horizon | N | Pearson | Spearman | Agree | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| trailing_log_return | 20 | 20 | 854 | -0.2796 | -0.3310 | 0.3892 | 0.6108 |
| trailing_log_return | 5 | 5 | 6245 | -0.2161 | -0.2033 | 0.4384 | 0.5616 |
| trailing_log_return | 10 | 5 | 4916 | -0.1731 | -0.1771 | 0.4492 | 0.5508 |
| trailing_log_return | 3 | 5 | 6816 | -0.1757 | -0.1712 | 0.4485 | 0.5515 |
| trailing_log_return | 20 | 5 | 2713 | -0.1932 | -0.1692 | 0.4481 | 0.5519 |

## Return autocorrelation

Autocorrelation of log returns (assets) or basis-point changes (yield markers).

| Group | Instrument | Series | Lag | N pairs | Autocorrelation |
| --- | --- | --- | ---: | ---: | ---: |
| tradable_asset | BRENT_FUT_YAHOO | log_return | 1 | 4565 | -0.0103 |
| tradable_asset | BRENT_FUT_YAHOO | log_return | 2 | 4488 | 0.0052 |
| tradable_asset | BRENT_FUT_YAHOO | log_return | 3 | 4419 | -0.0287 |
| tradable_asset | BRENT_FUT_YAHOO | log_return | 5 | 4294 | 0.0106 |
| tradable_asset | BRENT_FUT_YAHOO | log_return | 10 | 4042 | 0.0016 |
| tradable_asset | BRENT_FUT_YAHOO | log_return | 20 | 3698 | 0.0558 |
| tradable_asset | BRENT_FUT_YAHOO | log_return | 40 | 3371 | 0.0215 |
| tradable_asset | BRENT_FUT_YAHOO | log_return | 60 | 3156 | -0.0129 |
| tradable_asset | BRENT_FUT_YAHOO | log_return | 120 | 2773 | 0.0147 |
| tradable_asset | BRENT_FUT_YAHOO | log_return | 240 | 2331 | 0.0021 |
| tradable_asset | BTCUSDT_SPOT | log_return | 1 | 4457 | -0.0220 |
| tradable_asset | BTCUSDT_SPOT | log_return | 2 | 4456 | 0.0119 |
| tradable_asset | BTCUSDT_SPOT | log_return | 3 | 4455 | 0.0113 |
| tradable_asset | BTCUSDT_SPOT | log_return | 5 | 4453 | 0.0100 |
| tradable_asset | BTCUSDT_SPOT | log_return | 10 | 4448 | 0.0354 |
| tradable_asset | BTCUSDT_SPOT | log_return | 20 | 4438 | 0.0189 |
| tradable_asset | BTCUSDT_SPOT | log_return | 40 | 4418 | 0.0043 |
| tradable_asset | BTCUSDT_SPOT | log_return | 60 | 4398 | -0.0159 |
| tradable_asset | BTCUSDT_SPOT | log_return | 120 | 4338 | 0.0010 |
| tradable_asset | BTCUSDT_SPOT | log_return | 240 | 4218 | 0.0421 |
| tradable_asset | CNYRUB_TOM | log_return | 1 | 3403 | 0.0039 |
| tradable_asset | CNYRUB_TOM | log_return | 2 | 3394 | 0.0778 |
| tradable_asset | CNYRUB_TOM | log_return | 3 | 3385 | 0.0132 |
| tradable_asset | CNYRUB_TOM | log_return | 5 | 3367 | 0.0352 |
| tradable_asset | CNYRUB_TOM | log_return | 10 | 3322 | 0.0168 |
| tradable_asset | CNYRUB_TOM | log_return | 20 | 3232 | 0.0409 |
| tradable_asset | CNYRUB_TOM | log_return | 40 | 3067 | 0.0367 |
| tradable_asset | CNYRUB_TOM | log_return | 60 | 2927 | 0.0122 |
| tradable_asset | CNYRUB_TOM | log_return | 120 | 2507 | 0.0136 |
| tradable_asset | CNYRUB_TOM | log_return | 240 | 1874 | -0.0027 |
| tradable_asset | COPPER_FUT_YAHOO | log_return | 1 | 5776 | -0.0514 |
| tradable_asset | COPPER_FUT_YAHOO | log_return | 2 | 5576 | 0.0061 |
| tradable_asset | COPPER_FUT_YAHOO | log_return | 3 | 5405 | 0.0232 |
| tradable_asset | COPPER_FUT_YAHOO | log_return | 5 | 5121 | -0.0176 |
| tradable_asset | COPPER_FUT_YAHOO | log_return | 10 | 4627 | 0.0029 |
| tradable_asset | COPPER_FUT_YAHOO | log_return | 20 | 4019 | 0.0150 |
| tradable_asset | COPPER_FUT_YAHOO | log_return | 40 | 3558 | 0.0195 |
| tradable_asset | COPPER_FUT_YAHOO | log_return | 60 | 3372 | -0.0161 |
| tradable_asset | COPPER_FUT_YAHOO | log_return | 120 | 3011 | 0.0400 |
| tradable_asset | COPPER_FUT_YAHOO | log_return | 240 | 2291 | 0.0188 |
| nontradable_marker | DXY | log_return | 1 | 9314 | -0.0014 |
| nontradable_marker | DXY | log_return | 2 | 9268 | -0.0009 |
| nontradable_marker | DXY | log_return | 3 | 9222 | -0.0114 |
| nontradable_marker | DXY | log_return | 5 | 9142 | 0.0038 |
| nontradable_marker | DXY | log_return | 10 | 8947 | -0.0068 |
| nontradable_marker | DXY | log_return | 20 | 8590 | -0.0009 |
| nontradable_marker | DXY | log_return | 40 | 8027 | 0.0005 |
| nontradable_marker | DXY | log_return | 60 | 7603 | -0.0065 |
| nontradable_marker | DXY | log_return | 120 | 6896 | 0.0378 |
| nontradable_marker | DXY | log_return | 240 | 5961 | -0.0163 |
| tradable_asset | ETHUSDT_SPOT | log_return | 1 | 3308 | -0.0381 |
| tradable_asset | ETHUSDT_SPOT | log_return | 2 | 3307 | 0.0471 |
| tradable_asset | ETHUSDT_SPOT | log_return | 3 | 3306 | 0.0113 |
| tradable_asset | ETHUSDT_SPOT | log_return | 5 | 3304 | 0.0010 |
| tradable_asset | ETHUSDT_SPOT | log_return | 10 | 3299 | 0.0371 |
| tradable_asset | ETHUSDT_SPOT | log_return | 20 | 3289 | -0.0074 |
| tradable_asset | ETHUSDT_SPOT | log_return | 40 | 3269 | 0.0033 |
| tradable_asset | ETHUSDT_SPOT | log_return | 60 | 3249 | -0.0262 |
| tradable_asset | ETHUSDT_SPOT | log_return | 120 | 3189 | 0.0258 |
| tradable_asset | ETHUSDT_SPOT | log_return | 240 | 3069 | 0.0122 |
| tradable_asset | GOLD_FUT_YAHOO | log_return | 1 | 3736 | -0.0417 |
| tradable_asset | GOLD_FUT_YAHOO | log_return | 2 | 3729 | -0.0053 |
| tradable_asset | GOLD_FUT_YAHOO | log_return | 3 | 3722 | 0.0227 |
| tradable_asset | GOLD_FUT_YAHOO | log_return | 5 | 3708 | 0.0025 |
| tradable_asset | GOLD_FUT_YAHOO | log_return | 10 | 3673 | 0.0215 |
| tradable_asset | GOLD_FUT_YAHOO | log_return | 20 | 3609 | -0.0018 |
| tradable_asset | GOLD_FUT_YAHOO | log_return | 40 | 3509 | -0.0179 |
| tradable_asset | GOLD_FUT_YAHOO | log_return | 60 | 3409 | -0.0296 |
| tradable_asset | GOLD_FUT_YAHOO | log_return | 120 | 3109 | 0.0333 |
| tradable_asset | GOLD_FUT_YAHOO | log_return | 240 | 2509 | 0.0180 |
| tradable_asset | IMOEX | log_return | 1 | 7132 | 0.0648 |
| tradable_asset | IMOEX | log_return | 2 | 7072 | 0.0023 |
| tradable_asset | IMOEX | log_return | 3 | 7014 | -0.0229 |
| tradable_asset | IMOEX | log_return | 5 | 6908 | -0.0217 |
| tradable_asset | IMOEX | log_return | 10 | 6685 | 0.0171 |
| tradable_asset | IMOEX | log_return | 20 | 6300 | -0.0602 |
| tradable_asset | IMOEX | log_return | 40 | 5686 | -0.0051 |
| tradable_asset | IMOEX | log_return | 60 | 5199 | 0.0090 |
| tradable_asset | IMOEX | log_return | 120 | 3943 | -0.0101 |
| tradable_asset | IMOEX | log_return | 240 | 2332 | -0.0102 |
| tradable_asset | NASDAQ100_INDEX | log_return | 1 | 9295 | -0.0557 |
| tradable_asset | NASDAQ100_INDEX | log_return | 2 | 9294 | -0.0400 |
| tradable_asset | NASDAQ100_INDEX | log_return | 3 | 9293 | -0.0018 |
| tradable_asset | NASDAQ100_INDEX | log_return | 5 | 9291 | -0.0145 |
| tradable_asset | NASDAQ100_INDEX | log_return | 10 | 9286 | -0.0015 |
| tradable_asset | NASDAQ100_INDEX | log_return | 20 | 9276 | 0.0079 |
| tradable_asset | NASDAQ100_INDEX | log_return | 40 | 9256 | -0.0145 |
| tradable_asset | NASDAQ100_INDEX | log_return | 60 | 9236 | 0.0195 |
| tradable_asset | NASDAQ100_INDEX | log_return | 120 | 9176 | 0.0160 |
| tradable_asset | NASDAQ100_INDEX | log_return | 240 | 9056 | -0.0034 |
| tradable_asset | RGBI | log_return | 1 | 5716 | -0.0025 |
| tradable_asset | RGBI | log_return | 2 | 5627 | 0.0716 |
| tradable_asset | RGBI | log_return | 3 | 5542 | -0.0447 |
| tradable_asset | RGBI | log_return | 5 | 5408 | 0.0392 |
| tradable_asset | RGBI | log_return | 10 | 5170 | -0.0073 |
| tradable_asset | RGBI | log_return | 20 | 4839 | 0.0117 |
| tradable_asset | RGBI | log_return | 40 | 4384 | -0.0255 |
| tradable_asset | RGBI | log_return | 60 | 4052 | -0.0098 |
| tradable_asset | RGBI | log_return | 120 | 3227 | 0.0166 |
| tradable_asset | RGBI | log_return | 240 | 2128 | -0.0002 |
| tradable_asset | SP500_INDEX | log_return | 1 | 9295 | -0.0795 |
| tradable_asset | SP500_INDEX | log_return | 2 | 9294 | -0.0052 |
| tradable_asset | SP500_INDEX | log_return | 3 | 9293 | -0.0046 |
| tradable_asset | SP500_INDEX | log_return | 5 | 9291 | -0.0160 |
| tradable_asset | SP500_INDEX | log_return | 10 | 9286 | 0.0101 |
| tradable_asset | SP500_INDEX | log_return | 20 | 9276 | 0.0112 |
| tradable_asset | SP500_INDEX | log_return | 40 | 9256 | -0.0041 |
| tradable_asset | SP500_INDEX | log_return | 60 | 9236 | -0.0011 |
| tradable_asset | SP500_INDEX | log_return | 120 | 9176 | -0.0035 |
| tradable_asset | SP500_INDEX | log_return | 240 | 9056 | 0.0018 |
| nontradable_marker | US10Y | yield_change_bps | 1 | 9202 | 0.0189 |
| nontradable_marker | US10Y | yield_change_bps | 2 | 9170 | -0.0319 |
| nontradable_marker | US10Y | yield_change_bps | 3 | 9138 | -0.0118 |
| nontradable_marker | US10Y | yield_change_bps | 5 | 9074 | -0.0155 |
| nontradable_marker | US10Y | yield_change_bps | 10 | 8916 | 0.0301 |
| nontradable_marker | US10Y | yield_change_bps | 20 | 8611 | 0.0146 |
| nontradable_marker | US10Y | yield_change_bps | 40 | 8164 | 0.0009 |
| nontradable_marker | US10Y | yield_change_bps | 60 | 7803 | -0.0089 |
| nontradable_marker | US10Y | yield_change_bps | 120 | 6838 | 0.0034 |
| nontradable_marker | US10Y | yield_change_bps | 240 | 5353 | 0.0028 |
| nontradable_marker | US13W | yield_change_bps | 1 | 9191 | 0.0812 |
| nontradable_marker | US13W | yield_change_bps | 2 | 9158 | -0.0614 |
| nontradable_marker | US13W | yield_change_bps | 3 | 9125 | -0.0265 |
| nontradable_marker | US13W | yield_change_bps | 5 | 9059 | 0.0532 |
| nontradable_marker | US13W | yield_change_bps | 10 | 8896 | 0.0850 |
| nontradable_marker | US13W | yield_change_bps | 20 | 8581 | 0.0921 |
| nontradable_marker | US13W | yield_change_bps | 40 | 8114 | 0.0054 |
| nontradable_marker | US13W | yield_change_bps | 60 | 7733 | 0.0007 |
| nontradable_marker | US13W | yield_change_bps | 120 | 6708 | 0.0403 |
| nontradable_marker | US13W | yield_change_bps | 240 | 5103 | -0.0272 |
| nontradable_marker | US5Y | yield_change_bps | 1 | 9202 | 0.0119 |
| nontradable_marker | US5Y | yield_change_bps | 2 | 9170 | -0.0377 |
| nontradable_marker | US5Y | yield_change_bps | 3 | 9138 | -0.0114 |
| nontradable_marker | US5Y | yield_change_bps | 5 | 9074 | -0.0114 |
| nontradable_marker | US5Y | yield_change_bps | 10 | 8916 | 0.0326 |
| nontradable_marker | US5Y | yield_change_bps | 20 | 8611 | 0.0165 |
| nontradable_marker | US5Y | yield_change_bps | 40 | 8164 | 0.0130 |
| nontradable_marker | US5Y | yield_change_bps | 60 | 7803 | -0.0144 |
| nontradable_marker | US5Y | yield_change_bps | 120 | 6838 | 0.0075 |
| nontradable_marker | US5Y | yield_change_bps | 240 | 5353 | 0.0167 |
| nontradable_marker | VIX | log_return | 1 | 8646 | -0.0747 |
| nontradable_marker | VIX | log_return | 2 | 8319 | -0.0569 |
| nontradable_marker | VIX | log_return | 3 | 7992 | -0.0304 |
| nontradable_marker | VIX | log_return | 5 | 7402 | -0.0086 |
| nontradable_marker | VIX | log_return | 10 | 5971 | 0.0526 |
| nontradable_marker | VIX | log_return | 20 | 3482 | 0.0136 |
| nontradable_marker | VIX | log_return | 40 | 776 | 0.0473 |
| nontradable_marker | VIX | log_return | 60 | 57 | -0.1157 |
| nontradable_marker | VIX | log_return | 120 | 0 |  |
| nontradable_marker | VIX | log_return | 240 | 0 |  |

## Interpretation boundary

- This is an exploratory map of own-series predictability, not a validated trading edge or causal result.
- The full historical sample has been viewed; this is not independent holdout evidence.
- Cash/index/spot series are intentionally accepted as research proxies for the corresponding tradable asset. No futures-vs-spot equivalence or derivatives arbitrage is being claimed.
- Commodity results rely on VENDOR_CONTINUOUS_ASSUMPTION; their vendor roll construction is not verified.
- Adjacent overlapping lookback/target intervals induce dependence. The reported N is a count of unique interval pairs, not independent observations.
- Markers are not trading targets in this module. Their own-series persistence is reported separately; using markers to predict assets belongs to cross-asset/lead-lag modules.

## Machine outputs

- data/gm_dataset/edge_discovery/edge_autocorrelation.csv
- data/gm_dataset/edge_discovery/edge_momentum_forward.csv
- data/gm_dataset/edge_discovery/edge_instrument_universe.csv
