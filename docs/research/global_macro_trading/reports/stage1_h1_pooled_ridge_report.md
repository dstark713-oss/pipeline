# H1 pooled Ridge — H20 OOS challenger

**Run timestamp UTC:** 2026-12-15T07:46:16.160965+00:00
**Inference status:** FULL_FROZEN_INFERENCE

## Frozen specification

- Fixed ten-instrument pooled inter-class universe; H20 only.
- Features: RS20_rank and RS60_rank; within-date ascending average percentile rank (average_rank - 1) / 9.
- Continuous target: realized H20 cumulative-return percentile rank, average ties, same [0,1] formula.
- Pooled Ridge regression, alpha=1, common coefficients; no tuning.
- StandardScaler fitted to predictors and target on training rows only; OOS predictions inverse-transformed to target rank scale.
- Monthly expanding WF; at least five calendar years and 800 eligible training dates.
- All H20 target intervals must mature strictly before the first calendar day of OOS month. Tied realized returns are retained using average target ranks.
- Paired comparison to frozen simple RS20; same common OOS dates and ranking metrics.

## Coverage

- Complete feature/target dates: 2,533
- Monthly folds: 89; successful: 31
- OOS prediction dates: 900; instrument rows: 9,000

### Fold diagnostics

| fold_month | oos_dates | train_dates | train_rows | train_start | train_end  | status                     | reason                        | coef_rs20_rank | coef_rs60_rank | intercept    |
| ---------- | --------- | ----------- | ---------- | ----------- | ---------- | -------------------------- | ----------------------------- | -------------- | -------------- | ------------ |
| 2018-04    | 4         | 0           | 0          |             |            | INSUFFICIENT_TRAIN_DATES   | 0 < 800                       |                |                |              |
| 2018-05    | 30        | 0           | 0          |             |            | INSUFFICIENT_TRAIN_DATES   | 0 < 800                       |                |                |              |
| 2018-06    | 30        | 7           | 70         | 2018-04-27  | 2018-05-03 | INSUFFICIENT_TRAIN_DATES   | 7 < 800                       |                |                |              |
| 2018-07    | 31        | 38          | 380        | 2018-04-27  | 2018-06-04 | INSUFFICIENT_TRAIN_DATES   | 38 < 800                      |                |                |              |
| 2018-08    | 31        | 67          | 670        | 2018-04-27  | 2018-07-03 | INSUFFICIENT_TRAIN_DATES   | 67 < 800                      |                |                |              |
| 2018-09    | 29        | 101         | 1010       | 2018-04-27  | 2018-08-06 | INSUFFICIENT_TRAIN_DATES   | 101 < 800                     |                |                |              |
| 2018-10    | 31        | 126         | 1260       | 2018-04-27  | 2018-08-31 | INSUFFICIENT_TRAIN_DATES   | 126 < 800                     |                |                |              |
| 2018-11    | 29        | 159         | 1590       | 2018-04-27  | 2018-10-04 | INSUFFICIENT_TRAIN_DATES   | 159 < 800                     |                |                |              |
| 2018-12    | 31        | 188         | 1880       | 2018-04-27  | 2018-11-02 | INSUFFICIENT_TRAIN_DATES   | 188 < 800                     |                |                |              |
| 2019-01    | 27        | 215         | 2150       | 2018-04-27  | 2018-11-30 | INSUFFICIENT_TRAIN_DATES   | 215 < 800                     |                |                |              |
| 2019-02    | 27        | 247         | 2470       | 2018-04-27  | 2019-01-01 | INSUFFICIENT_TRAIN_DATES   | 247 < 800                     |                |                |              |
| 2019-03    | 30        | 273         | 2730       | 2018-04-27  | 2019-01-31 | INSUFFICIENT_TRAIN_DATES   | 273 < 800                     |                |                |              |
| 2019-04    | 18        | 301         | 3010       | 2018-04-27  | 2019-03-01 | INSUFFICIENT_TRAIN_DATES   | 301 < 800                     |                |                |              |
| 2019-08    | 17        | 348         | 3480       | 2018-04-27  | 2019-04-18 | INSUFFICIENT_TRAIN_DATES   | 348 < 800                     |                |                |              |
| 2019-09    | 29        | 348         | 3480       | 2018-04-27  | 2019-04-18 | INSUFFICIENT_TRAIN_DATES   | 348 < 800                     |                |                |              |
| 2019-10    | 31        | 367         | 3670       | 2018-04-27  | 2019-09-02 | INSUFFICIENT_TRAIN_DATES   | 367 < 800                     |                |                |              |
| 2019-11    | 29        | 398         | 3980       | 2018-04-27  | 2019-10-04 | INSUFFICIENT_TRAIN_DATES   | 398 < 800                     |                |                |              |
| 2019-12    | 31        | 426         | 4260       | 2018-04-27  | 2019-11-01 | INSUFFICIENT_TRAIN_DATES   | 426 < 800                     |                |                |              |
| 2020-01    | 29        | 457         | 4570       | 2018-04-27  | 2019-12-03 | INSUFFICIENT_TRAIN_DATES   | 457 < 800                     |                |                |              |
| 2020-02    | 27        | 487         | 4870       | 2018-04-27  | 2020-01-02 | INSUFFICIENT_TRAIN_DATES   | 487 < 800                     |                |                |              |
| 2020-03    | 30        | 514         | 5140       | 2018-04-27  | 2020-01-31 | INSUFFICIENT_TRAIN_DATES   | 514 < 800                     |                |                |              |
| 2020-04    | 29        | 544         | 5440       | 2018-04-27  | 2020-03-03 | INSUFFICIENT_TRAIN_DATES   | 544 < 800                     |                |                |              |
| 2020-05    | 28        | 573         | 5730       | 2018-04-27  | 2020-04-02 | INSUFFICIENT_TRAIN_DATES   | 573 < 800                     |                |                |              |
| 2020-06    | 29        | 600         | 6000       | 2018-04-27  | 2020-04-30 | INSUFFICIENT_TRAIN_DATES   | 600 < 800                     |                |                |              |
| 2020-07    | 30        | 629         | 6290       | 2018-04-27  | 2020-06-01 | INSUFFICIENT_TRAIN_DATES   | 629 < 800                     |                |                |              |
| 2020-08    | 31        | 662         | 6620       | 2018-04-27  | 2020-07-05 | INSUFFICIENT_TRAIN_DATES   | 662 < 800                     |                |                |              |
| 2020-09    | 29        | 691         | 6910       | 2018-04-27  | 2020-08-04 | INSUFFICIENT_TRAIN_DATES   | 691 < 800                     |                |                |              |
| 2020-10    | 31        | 720         | 7200       | 2018-04-27  | 2020-09-02 | INSUFFICIENT_TRAIN_DATES   | 720 < 800                     |                |                |              |
| 2020-11    | 30        | 752         | 7520       | 2018-04-27  | 2020-10-05 | INSUFFICIENT_TRAIN_DATES   | 752 < 800                     |                |                |              |
| 2020-12    | 30        | 780         | 7800       | 2018-04-27  | 2020-11-02 | INSUFFICIENT_TRAIN_DATES   | 780 < 800                     |                |                |              |
| 2021-01    | 28        | 811         | 8110       | 2018-04-27  | 2020-12-03 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2021-02    | 27        | 837         | 8370       | 2018-04-27  | 2020-12-30 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2021-03    | 30        | 864         | 8640       | 2018-04-27  | 2021-01-29 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2021-04    | 29        | 896         | 8960       | 2018-04-27  | 2021-03-03 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2021-05    | 30        | 927         | 9270       | 2018-04-27  | 2021-04-04 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2021-06    | 29        | 955         | 9550       | 2018-04-27  | 2021-05-03 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2021-07    | 30        | 984         | 9840       | 2018-04-27  | 2021-06-03 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2021-08    | 31        | 1013        | 10130      | 2018-04-27  | 2021-07-02 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2021-09    | 29        | 1045        | 10450      | 2018-04-27  | 2021-08-04 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2021-10    | 31        | 1074        | 10740      | 2018-04-27  | 2021-09-02 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2021-11    | 30        | 1105        | 11050      | 2018-04-27  | 2021-10-04 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2021-12    | 30        | 1134        | 11340      | 2018-04-27  | 2021-11-02 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2022-01    | 28        | 1165        | 11650      | 2018-04-27  | 2021-12-03 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2022-02    | 27        | 1194        | 11940      | 2018-04-27  | 2022-01-02 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2022-03    | 7         | 1217        | 12170      | 2018-04-27  | 2022-01-28 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2022-04    | 29        | 1227        | 12270      | 2018-04-27  | 2022-02-07 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2022-05    | 26        | 1255        | 12550      | 2018-04-27  | 2022-04-01 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2022-06    | 28        | 1281        | 12810      | 2018-04-27  | 2022-04-28 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2022-07    | 30        | 1311        | 13110      | 2018-04-27  | 2022-06-02 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2022-08    | 31        | 1338        | 13380      | 2018-04-27  | 2022-07-01 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2022-09    | 29        | 1371        | 13710      | 2018-04-27  | 2022-08-04 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2022-10    | 31        | 1400        | 14000      | 2018-04-27  | 2022-09-02 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2022-11    | 29        | 1431        | 14310      | 2018-04-27  | 2022-10-04 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2022-12    | 30        | 1460        | 14600      | 2018-04-27  | 2022-11-02 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2023-01    | 29        | 1489        | 14890      | 2018-04-27  | 2022-12-02 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2023-02    | 27        | 1519        | 15190      | 2018-04-27  | 2023-01-02 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2023-03    | 31        | 1546        | 15460      | 2018-04-27  | 2023-01-31 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2023-04    | 29        | 1576        | 15760      | 2018-04-27  | 2023-03-03 | INSUFFICIENT_TRAIN_HISTORY | Less than five calendar years |                |                |              |
| 2023-05    | 29        | 1604        | 16040      | 2018-04-27  | 2023-03-31 | OK                         |                               | 0.0581947      | -0.0152779     | -2.57825e-17 |
| 2023-06    | 28        | 1635        | 16350      | 2018-04-27  | 2023-05-03 | OK                         |                               | 0.056933       | -0.0126654     | -2.64947e-17 |
| 2023-07    | 31        | 1664        | 16640      | 2018-04-27  | 2023-06-02 | OK                         |                               | 0.0627334      | -0.0119608     | -2.56268e-17 |
| 2023-08    | 31        | 1693        | 16930      | 2018-04-27  | 2023-07-03 | OK                         |                               | 0.0596168      | -0.010253      | -2.55575e-17 |
| 2023-09    | 29        | 1725        | 17250      | 2018-04-27  | 2023-08-04 | OK                         |                               | 0.0653523      | -0.0130444     | -2.36183e-17 |
| 2023-10    | 31        | 1753        | 17530      | 2018-04-27  | 2023-09-01 | OK                         |                               | 0.067255       | -0.00935255    | -2.4312e-17  |
| 2023-11    | 30        | 1785        | 17850      | 2018-04-27  | 2023-10-04 | OK                         |                               | 0.0620234      | -0.00978783    | -2.39298e-17 |
| 2023-12    | 30        | 1814        | 18140      | 2018-04-27  | 2023-11-02 | OK                         |                               | 0.0688927      | -0.0200749     | -2.45692e-17 |
| 2024-01    | 28        | 1843        | 18430      | 2018-04-27  | 2023-12-01 | OK                         |                               | 0.0741612      | -0.0129657     | -2.49985e-17 |
| 2024-02    | 27        | 1873        | 18730      | 2018-04-27  | 2024-01-01 | OK                         |                               | 0.0724808      | -0.00889222    | -2.48013e-17 |
| 2024-03    | 30        | 1901        | 19010      | 2018-04-27  | 2024-02-01 | OK                         |                               | 0.06822        | -0.00719193    | -2.47709e-17 |
| 2024-04    | 29        | 1928        | 19280      | 2018-04-27  | 2024-03-01 | OK                         |                               | 0.0682843      | -0.00334119    | -2.43999e-17 |
| 2024-05    | 30        | 1959        | 19590      | 2018-04-27  | 2024-04-03 | OK                         |                               | 0.0749422      | -0.0111875     | -2.41486e-17 |
| 2024-06    | 30        | 1989        | 19890      | 2018-04-27  | 2024-05-03 | OK                         |                               | 0.0748084      | -0.0146526     | -2.49395e-17 |
| 2024-07    | 31        | 2016        | 20160      | 2018-04-27  | 2024-05-31 | OK                         |                               | 0.0750071      | -0.0200817     | -2.59413e-17 |
| 2024-08    | 31        | 2049        | 20490      | 2018-04-27  | 2024-07-03 | OK                         |                               | 0.0759372      | -0.0211633     | -2.40457e-17 |
| 2024-09    | 29        | 2082        | 20820      | 2018-04-27  | 2024-08-05 | OK                         |                               | 0.0677101      | -0.0163452     | -2.41895e-17 |
| 2024-10    | 31        | 2110        | 21100      | 2018-04-27  | 2024-09-02 | OK                         |                               | 0.0683459      | -0.0141411     | -2.42932e-17 |
| 2024-11    | 30        | 2141        | 21410      | 2018-04-27  | 2024-10-04 | OK                         |                               | 0.0657427      | -0.0117557     | -2.43615e-17 |
| 2024-12    | 31        | 2169        | 21690      | 2018-04-27  | 2024-11-01 | OK                         |                               | 0.0648962      | -0.00720284    | -2.5313e-17  |
| 2025-01    | 29        | 2201        | 22010      | 2018-04-27  | 2024-12-03 | OK                         |                               | 0.0684653      | -0.00449011    | -2.50578e-17 |
| 2025-02    | 27        | 2231        | 22310      | 2018-04-27  | 2025-01-02 | OK                         |                               | 0.0668105      | -0.0137377     | -2.50666e-17 |
| 2025-03    | 31        | 2258        | 22580      | 2018-04-27  | 2025-01-31 | OK                         |                               | 0.0702055      | -0.0163872     | -1.93027e-17 |
| 2025-04    | 27        | 2289        | 22890      | 2018-04-27  | 2025-03-04 | OK                         |                               | 0.0739336      | -0.0103005     | -2.52687e-17 |
| 2025-09    | 15        | 2343        | 23430      | 2018-04-27  | 2025-04-28 | OK                         |                               | 0.0746049      | -0.0147065     | -2.44483e-17 |
| 2025-10    | 31        | 2343        | 23430      | 2018-04-27  | 2025-04-28 | OK                         |                               | 0.0746049      | -0.0147065     | -2.44483e-17 |
| 2025-11    | 30        | 2364        | 23640      | 2018-04-27  | 2025-10-06 | OK                         |                               | 0.0799761      | -0.016384      | -2.33371e-17 |
| 2025-12    | 31        | 2389        | 23890      | 2018-04-27  | 2025-10-31 | OK                         |                               | 0.0803806      | -0.0159303     | -2.36849e-17 |
| 2026-01    | 27        | 2422        | 24220      | 2018-04-27  | 2025-12-03 | OK                         |                               | 0.0791439      | -0.00951859    | -2.52213e-17 |
| 2026-02    | 26        | 2449        | 24490      | 2018-04-27  | 2025-12-30 | OK                         |                               | 0.0771426      | -0.00641775    | -2.49771e-17 |
| 2026-03    | 30        | 2476        | 24760      | 2018-04-27  | 2026-01-30 | OK                         |                               | 0.0754575      | -0.00313496    | -2.45206e-17 |

## Paired ranking comparison vs frozen simple RS20

- Rank IC dates: 900; Top5 common dates: 900.

| metric_label                        | n   | mean        | ci95_low     | ci95_high   | p_one_sided | minimum_coverage_pass | holm_status                   |
| ----------------------------------- | --- | ----------- | ------------ | ----------- | ----------- | --------------------- | ----------------------------- |
| Rank IC improvement vs simple RS20  | 900 | -0.00514478 | -0.011437    | 0.000895812 | 0.9482      | True                  | PENDING_LOGREG_RIDGE_COMBINED |
| Top5-All improvement vs simple RS20 | 900 | 6.09963e-05 | -0.000275416 | 0.000520796 | 0.3519      | True                  | PENDING_LOGREG_RIDGE_COMBINED |

Inference: circular moving-block bootstrap over the complete canonical decision calendar; block=40 calendar days; 9,999 repetitions; seed base=20261225. Holm family size four covers LogReg/Ridge × Rank IC/Top5-All; adjustment is pending the combined final comparison. p-values shown here are interim, unadjusted.

### Annual diagnostics

| year | rank_ic_dates | top5_common_dates | mean_rank_ic_ridge | mean_rank_ic_rs20 | mean_rank_ic_delta | mean_top5_all_ridge | mean_top5_all_rs20 | mean_top5_all_delta |
| ---- | ------------- | ----------------- | ------------------ | ----------------- | ------------------ | ------------------- | ------------------ | ------------------- |
| 2023 | 239           | 239               | 0.185242           | 0.190668          | -0.00542665        | 0.0084614           | 0.00840627         | 5.51324e-05         |
| 2024 | 357           | 357               | 0.0137             | 0.0196418         | -0.00594177        | 0.00153838          | 0.00129144         | 0.000246937         |
| 2025 | 221           | 221               | 0.205375           | 0.21064           | -0.00526532        | 0.0144881           | 0.0146982          | -0.000210119        |
| 2026 | 83            | 83                | 0.0368748          | 0.0374589         | -0.000584155       | 0.010279            | 0.010279           | 0                   |

## Interpretation boundary

This is an OOS model-component comparison, not an untouched holdout, portfolio backtest or executable P&L. Ridge advances only if paired improvement over simple RS20 is positive for both Rank IC and Top5-All, both two-sided 95% CI lower bounds exceed zero, both one-sided p-values survive Holm correction across the four registered ML tests, and temporal/class/instrument diagnostics do not reveal material instability. The final Holm correction and three-way matched-date comparison are performed after LogReg and Ridge results are available.

No Sharpe, Sortino, CAGR, MDD, equity curve, turnover, sizing, execution costs or portfolio weights are calculated.

Files: feature_target_panel.csv, oos_predictions.csv, daily_metrics.csv, fold_diagnostics.csv, annual_metrics.csv, inference.csv, run_metadata.json.

Commit presence does not imply local tests or SQLite execution have run.
