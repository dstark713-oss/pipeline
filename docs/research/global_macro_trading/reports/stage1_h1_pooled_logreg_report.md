# H1 pooled Logistic Regression — H20 OOS challenger

**Run timestamp UTC:** 2026-12-14T22:28:17.234200+00:00
**Inference status:** FULL_FROZEN_INFERENCE

## Frozen model specification

- Fixed ten-instrument pooled inter-class universe; H20 only.
- Features: RS20_rank and RS60_rank; within-date ascending average percentile rank = (average_rank - 1) / 9.
- Binary target: realized H20 top-five membership. Entire date excluded from fitting and proper scoring when fifth/sixth realized-return cutoff is tied.
- Primary pooled Logistic Regression: L2 penalty, C=10, common coefficients, fit_intercept=True, class_weight=None.
- C=1 is run on identical folds as a descriptive regularization-sensitivity control only; it is not a challenger or Selector input.
- StandardScaler fitted only on training rows.
- Solver lbfgs; max_iter=1000; tol=1e-8. Convergence-warning folds emit no predictions.
- Monthly expanding WF; at least five calendar years and 800 eligible training dates.
- Training H20 labels must mature strictly before the first calendar day of each OOS month.
- No tuning, feature expansion, class-specific models, ticker identifiers or portfolio metrics.

## Coverage

- Complete feature/target dates: 2,533
- Monthly folds: 89; successful: 31
- OOS prediction dates: 900; instrument rows: 9,000

### Fold diagnostics

| fold_month | oos_dates | train_dates | train_rows | train_start | train_end  | train_prevalence | status                     | n_iter | coef_rs20_rank | coef_rs60_rank | intercept    |
| ---------- | --------- | ----------- | ---------- | ----------- | ---------- | ---------------- | -------------------------- | ------ | -------------- | -------------- | ------------ |
| 2018-04    | 4         | 0           | 0          |             |            |                  | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2018-05    | 30        | 0           | 0          |             |            |                  | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2018-06    | 30        | 7           | 70         | 2018-04-27  | 2018-05-03 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2018-07    | 31        | 38          | 380        | 2018-04-27  | 2018-06-04 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2018-08    | 31        | 67          | 670        | 2018-04-27  | 2018-07-03 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2018-09    | 29        | 101         | 1010       | 2018-04-27  | 2018-08-06 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2018-10    | 31        | 126         | 1260       | 2018-04-27  | 2018-08-31 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2018-11    | 29        | 159         | 1590       | 2018-04-27  | 2018-10-04 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2018-12    | 31        | 188         | 1880       | 2018-04-27  | 2018-11-02 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2019-01    | 27        | 215         | 2150       | 2018-04-27  | 2018-11-30 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2019-02    | 27        | 247         | 2470       | 2018-04-27  | 2019-01-01 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2019-03    | 30        | 273         | 2730       | 2018-04-27  | 2019-01-31 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2019-04    | 18        | 301         | 3010       | 2018-04-27  | 2019-03-01 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2019-08    | 17        | 348         | 3480       | 2018-04-27  | 2019-04-18 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2019-09    | 29        | 348         | 3480       | 2018-04-27  | 2019-04-18 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2019-10    | 31        | 367         | 3670       | 2018-04-27  | 2019-09-02 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2019-11    | 29        | 398         | 3980       | 2018-04-27  | 2019-10-04 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2019-12    | 31        | 426         | 4260       | 2018-04-27  | 2019-11-01 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2020-01    | 29        | 457         | 4570       | 2018-04-27  | 2019-12-03 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2020-02    | 27        | 487         | 4870       | 2018-04-27  | 2020-01-02 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2020-03    | 30        | 514         | 5140       | 2018-04-27  | 2020-01-31 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2020-04    | 29        | 544         | 5440       | 2018-04-27  | 2020-03-03 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2020-05    | 28        | 573         | 5730       | 2018-04-27  | 2020-04-02 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2020-06    | 29        | 600         | 6000       | 2018-04-27  | 2020-04-30 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2020-07    | 30        | 629         | 6290       | 2018-04-27  | 2020-06-01 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2020-08    | 31        | 662         | 6620       | 2018-04-27  | 2020-07-05 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2020-09    | 29        | 691         | 6910       | 2018-04-27  | 2020-08-04 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2020-10    | 31        | 720         | 7200       | 2018-04-27  | 2020-09-02 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2020-11    | 30        | 752         | 7520       | 2018-04-27  | 2020-10-05 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2020-12    | 30        | 780         | 7800       | 2018-04-27  | 2020-11-02 | 0.5              | INSUFFICIENT_TRAIN_DATES   |        |                |                |              |
| 2021-01    | 28        | 811         | 8110       | 2018-04-27  | 2020-12-03 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2021-02    | 27        | 837         | 8370       | 2018-04-27  | 2020-12-30 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2021-03    | 30        | 864         | 8640       | 2018-04-27  | 2021-01-29 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2021-04    | 29        | 896         | 8960       | 2018-04-27  | 2021-03-03 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2021-05    | 30        | 927         | 9270       | 2018-04-27  | 2021-04-04 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2021-06    | 29        | 955         | 9550       | 2018-04-27  | 2021-05-03 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2021-07    | 30        | 984         | 9840       | 2018-04-27  | 2021-06-03 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2021-08    | 31        | 1013        | 10130      | 2018-04-27  | 2021-07-02 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2021-09    | 29        | 1045        | 10450      | 2018-04-27  | 2021-08-04 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2021-10    | 31        | 1074        | 10740      | 2018-04-27  | 2021-09-02 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2021-11    | 30        | 1105        | 11050      | 2018-04-27  | 2021-10-04 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2021-12    | 30        | 1134        | 11340      | 2018-04-27  | 2021-11-02 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2022-01    | 28        | 1165        | 11650      | 2018-04-27  | 2021-12-03 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2022-02    | 27        | 1194        | 11940      | 2018-04-27  | 2022-01-02 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2022-03    | 7         | 1217        | 12170      | 2018-04-27  | 2022-01-28 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2022-04    | 29        | 1227        | 12270      | 2018-04-27  | 2022-02-07 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2022-05    | 26        | 1255        | 12550      | 2018-04-27  | 2022-04-01 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2022-06    | 28        | 1281        | 12810      | 2018-04-27  | 2022-04-28 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2022-07    | 30        | 1311        | 13110      | 2018-04-27  | 2022-06-02 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2022-08    | 31        | 1338        | 13380      | 2018-04-27  | 2022-07-01 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2022-09    | 29        | 1371        | 13710      | 2018-04-27  | 2022-08-04 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2022-10    | 31        | 1400        | 14000      | 2018-04-27  | 2022-09-02 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2022-11    | 29        | 1431        | 14310      | 2018-04-27  | 2022-10-04 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2022-12    | 30        | 1460        | 14600      | 2018-04-27  | 2022-11-02 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2023-01    | 29        | 1489        | 14890      | 2018-04-27  | 2022-12-02 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2023-02    | 27        | 1519        | 15190      | 2018-04-27  | 2023-01-02 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2023-03    | 31        | 1546        | 15460      | 2018-04-27  | 2023-01-31 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2023-04    | 29        | 1576        | 15760      | 2018-04-27  | 2023-03-03 | 0.5              | INSUFFICIENT_TRAIN_HISTORY |        |                |                |              |
| 2023-05    | 29        | 1604        | 16040      | 2018-04-27  | 2023-03-31 | 0.5              | OK                         | 5      | 0.098364       | 0.0109908      | 2.62311e-08  |
| 2023-06    | 28        | 1635        | 16350      | 2018-04-27  | 2023-05-03 | 0.5              | OK                         | 4      | 0.0976914      | 0.00896273     | -1.68482e-08 |
| 2023-07    | 31        | 1664        | 16640      | 2018-04-27  | 2023-06-02 | 0.5              | OK                         | 5      | 0.104879       | 0.0123942      | -1.06296e-07 |
| 2023-08    | 31        | 1693        | 16930      | 2018-04-27  | 2023-07-03 | 0.5              | OK                         | 5      | 0.10147        | 0.0192133      | -1.34087e-07 |
| 2023-09    | 29        | 1725        | 17250      | 2018-04-27  | 2023-08-04 | 0.5              | OK                         | 5      | 0.110495       | 0.0137194      | -2.02047e-07 |
| 2023-10    | 31        | 1753        | 17530      | 2018-04-27  | 2023-09-01 | 0.5              | OK                         | 5      | 0.111613       | 0.0180019      | -1.06207e-07 |
| 2023-11    | 30        | 1785        | 17850      | 2018-04-27  | 2023-10-04 | 0.5              | OK                         | 5      | 0.105767       | 0.0168256      | 4.05498e-08  |
| 2023-12    | 30        | 1814        | 18140      | 2018-04-27  | 2023-11-02 | 0.5              | OK                         | 5      | 0.114004       | -0.000194454   | -4.90212e-08 |
| 2024-01    | 28        | 1843        | 18430      | 2018-04-27  | 2023-12-01 | 0.5              | OK                         | 5      | 0.124392       | 0.00987989     | -9.80695e-08 |
| 2024-02    | 27        | 1873        | 18730      | 2018-04-27  | 2024-01-01 | 0.5              | OK                         | 5      | 0.122567       | 0.0135276      | 2.31376e-07  |
| 2024-03    | 30        | 1901        | 19010      | 2018-04-27  | 2024-02-01 | 0.5              | OK                         | 6      | 0.117065       | 0.0146835      | 3.57286e-07  |
| 2024-04    | 29        | 1928        | 19280      | 2018-04-27  | 2024-03-01 | 0.5              | OK                         | 6      | 0.114451       | 0.0178888      | 5.51263e-07  |
| 2024-05    | 30        | 1959        | 19590      | 2018-04-27  | 2024-04-03 | 0.5              | OK                         | 5      | 0.126866       | 0.00697148     | -4.16425e-07 |
| 2024-06    | 30        | 1989        | 19890      | 2018-04-27  | 2024-05-03 | 0.5              | OK                         | 6      | 0.126325       | 0.00365101     | 1.77985e-07  |
| 2024-07    | 31        | 2016        | 20160      | 2018-04-27  | 2024-05-31 | 0.5              | OK                         | 6      | 0.124621       | -0.00190308    | -8.70418e-08 |
| 2024-08    | 31        | 2049        | 20490      | 2018-04-27  | 2024-07-03 | 0.5              | OK                         | 6      | 0.128093       | -0.00213451    | -1.21224e-07 |
| 2024-09    | 29        | 2082        | 20820      | 2018-04-27  | 2024-08-05 | 0.5              | OK                         | 5      | 0.114253       | 0.00490527     | 1.06969e-07  |
| 2024-10    | 31        | 2110        | 21100      | 2018-04-27  | 2024-09-02 | 0.5              | OK                         | 5      | 0.112854       | 0.010748       | 3.49371e-07  |
| 2024-11    | 30        | 2141        | 21410      | 2018-04-27  | 2024-10-04 | 0.5              | OK                         | 5      | 0.107441       | 0.0162745      | 4.16356e-07  |
| 2024-12    | 31        | 2169        | 21690      | 2018-04-27  | 2024-11-01 | 0.5              | OK                         | 5      | 0.106035       | 0.0256041      | 4.07941e-07  |
| 2025-01    | 29        | 2201        | 22010      | 2018-04-27  | 2024-12-03 | 0.5              | OK                         | 5      | 0.112453       | 0.0299399      | 9.43959e-07  |
| 2025-02    | 27        | 2231        | 22310      | 2018-04-27  | 2025-01-02 | 0.5              | OK                         | 5      | 0.110733       | 0.0114773      | 3.51483e-07  |
| 2025-03    | 31        | 2258        | 22580      | 2018-04-27  | 2025-01-31 | 0.5              | OK                         | 5      | 0.112384       | 0.00726791     | 4.02355e-08  |
| 2025-04    | 27        | 2289        | 22890      | 2018-04-27  | 2025-03-04 | 0.5              | OK                         | 5      | 0.118638       | 0.0168263      | 7.46974e-07  |
| 2025-09    | 15        | 2343        | 23430      | 2018-04-27  | 2025-04-28 | 0.5              | OK                         | 6      | 0.120905       | 0.00872794     | 4.18363e-07  |
| 2025-10    | 31        | 2343        | 23430      | 2018-04-27  | 2025-04-28 | 0.5              | OK                         | 6      | 0.120905       | 0.00872794     | 4.18363e-07  |
| 2025-11    | 30        | 2364        | 23640      | 2018-04-27  | 2025-10-06 | 0.5              | OK                         | 5      | 0.128608       | 0.0068771      | -2.63647e-07 |
| 2025-12    | 31        | 2389        | 23890      | 2018-04-27  | 2025-10-31 | 0.5              | OK                         | 6      | 0.12939        | 0.00705926     | 3.50993e-07  |
| 2026-01    | 27        | 2422        | 24220      | 2018-04-27  | 2025-12-03 | 0.5              | OK                         | 6      | 0.126956       | 0.0181376      | 4.67317e-07  |
| 2026-02    | 26        | 2449        | 24490      | 2018-04-27  | 2025-12-30 | 0.5              | OK                         | 6      | 0.122161       | 0.0212993      | 4.47295e-07  |
| 2026-03    | 30        | 2476        | 24760      | 2018-04-27  | 2026-01-30 | 0.5              | OK                         | 6      | 0.117625       | 0.0268206      | 7.12064e-07  |

## Proper-scoring diagnostics

- Dates / rows: 900 / 9,000.
- LogLoss model / fold-prevalence baseline: 0.690374 / 0.693147.
- Brier model / fold-prevalence baseline: 0.248614 / 0.25.
- These diagnostics do not replace the incremental ranking gate.

## Paired ranking comparison vs frozen simple RS20

- Rank IC common dates: 900.
- Top5 common dates: 900.

| metric_label                        | n   | mean        | ci95_low     | ci95_high    | p_one_sided | minimum_coverage_pass | holm_status           |
| ----------------------------------- | --- | ----------- | ------------ | ------------ | ----------- | --------------------- | --------------------- |
| Rank IC improvement vs simple RS20  | 900 | -0.00457912 | -0.00929629  | -0.000744314 | 0.9712      | True                  | PENDING_RIDGE_RESULTS |
| Top5-All improvement vs simple RS20 | 900 | 7.93816e-06 | -0.000148608 | 0.000155361  | 0.4657      | True                  | PENDING_RIDGE_RESULTS |

Inference: circular moving-block bootstrap over the complete canonical decision calendar; block=40 calendar days; 9,999 repetitions; seed base=20261215. Holm family size is four (LogReg/Ridge x Rank IC/Top5-All). Adjustment is pending Ridge results; p-values here are interim and unadjusted.

### C=1 regularization sensitivity control

- Dates with both configurations: 900.
- Mean / median cross-sectional score-rank correlation (C=1 vs C=10): 1 / 1.
- Dates with unique Top-5 cutoffs for both: 900.
- Mean Top-5 overlap / Jaccard: 5 / 1.
- Descriptive sensitivity only; not a second candidate or an extra confirmatory test.

### Annual diagnostics

| year | rank_ic_dates | top5_common_dates | mean_rank_ic_logreg | mean_rank_ic_rs20 | mean_rank_ic_delta | mean_top5_all_logreg | mean_top5_all_rs20 | mean_top5_all_delta | mean_top5_bottom_logreg | mean_top5_bottom_rs20 | mean_top5_bottom_delta | mean_top5_future_top_half_hit_rate |
| ---- | ------------- | ----------------- | ------------------- | ----------------- | ------------------ | -------------------- | ------------------ | ------------------- | ----------------------- | --------------------- | ---------------------- | ---------------------------------- |
| 2023 | 239           | 239               | 0.188234            | 0.190668          | -0.00243439        | 0.00855624           | 0.00840627         | 0.000149969         | 0.0171125               | 0.0168125             | 0.000299939            | 0.567364                           |
| 2024 | 357           | 357               | 0.0135303           | 0.0196418         | -0.00611154        | 0.00125303           | 0.00129144         | -3.84102e-05        | 0.00250606              | 0.00258288            | -7.68203e-05           | 0.522129                           |
| 2025 | 221           | 221               | 0.210311            | 0.21064           | -0.000329083       | 0.0148432            | 0.0146982          | 0.000144991         | 0.0296864               | 0.0293964             | 0.000289983            | 0.564706                           |
| 2026 | 83            | 83                | 0.0219788           | 0.0374589         | -0.0154801         | 0.00971235           | 0.010279           | -0.000566615        | 0.0194247               | 0.0205579             | -0.00113323            | 0.46988                            |

### Instrument selection diagnostics

| instrument_id    | asset_label | asset_class | oos_dates | unique_cutoff_dates | top5_selection_frequency_diagnostic |
| ---------------- | ----------- | ----------- | --------- | ------------------- | ----------------------------------- |
| IMOEX            | IMOEX       | Equities    | 900       | 900                 | 0.532222                            |
| BTCUSDT_SPOT     | BTC         | Crypto      | 900       | 900                 | 0.505556                            |
| ETHUSDT_SPOT     | ETH         | Crypto      | 900       | 900                 | 0.358889                            |
| NASDAQ100_INDEX  | NASDAQ100   | Equities    | 900       | 900                 | 0.592222                            |
| SP500_INDEX      | SP500       | Equities    | 900       | 900                 | 0.615556                            |
| COPPER_FUT_YAHOO | COPPER      | Commodities | 900       | 900                 | 0.516667                            |
| BRENT_FUT_YAHOO  | BRENT       | Commodities | 900       | 900                 | 0.441111                            |
| GOLD_FUT_YAHOO   | GOLD        | Commodities | 900       | 900                 | 0.648889                            |
| RGBI             | RGBI        | Singleton   | 900       | 900                 | 0.322222                            |
| CNYRUB_TOM       | CNYRUB      | Singleton   | 900       | 900                 | 0.466667                            |

### Class-level selection diagnostics

| asset_class | instruments | mean_top5_selection_frequency | min_top5_selection_frequency | max_top5_selection_frequency |
| ----------- | ----------- | ----------------------------- | ---------------------------- | ---------------------------- |
| Commodities | 3           | 0.535556                      | 0.441111                     | 0.648889                     |
| Crypto      | 2           | 0.432222                      | 0.358889                     | 0.505556                     |
| Equities    | 3           | 0.58                          | 0.532222                     | 0.615556                     |
| Singleton   | 2           | 0.394444                      | 0.322222                     | 0.466667                     |

## Interpretation boundary

This is an OOS model-component evaluation, not an untouched holdout, portfolio backtest or executable P&L. Advancement requires positive paired improvement in both Rank IC and Top5-All, lower bounds of both two-sided 95% CIs above zero, Holm-adjusted one-sided p<0.05 across the full four-test family after Ridge is run, and no severe temporal/class/instrument instability.

No Sharpe, Sortino, CAGR, MDD, equity curve, turnover, sizing, execution costs or portfolio weights are calculated.

Files: feature_target_panel.csv, oos_predictions.csv, daily_metrics.csv, fold_diagnostics.csv, annual_metrics.csv, instrument_diagnostics.csv, class_diagnostics.csv, sensitivity_daily.csv, sensitivity_summary.json, inference.csv, proper_scoring.json, run_metadata.json.

Committing code does not imply local tests or SQLite execution have run.
