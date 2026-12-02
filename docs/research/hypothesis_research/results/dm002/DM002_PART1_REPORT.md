# DM-002 Part 1 — Daily VALUE surprise and future relative returns

Primary statistical experiment. No predictive model, portfolio simulation, or trading rule is included.

## Source and execution

- Source database: C:\Users\Danil\Desktop\pipeline\data\processed\moex_daily_adjusted.sqlite
- PIT membership: C:\Users\Danil\Desktop\pipeline\data\processed\top50\top50_membership.parquet
- Calendar: 2004-01-05 through 2026-12-01
- PIT securities: 214
- Calendar sessions: 5744

## Signal definition

Daily VALUE is summed across TQBR/EQBR. The signal is log(VALUE) relative to the preceding 60-session median and 1.4826 × MAD. At least 40 valid positive historical observations are required. The current date is excluded. Zero/non-finite MAD produces a missing signal.

## Main results

| metric                    |   horizon |         mean |       median |   valid_dates |   mean_cross_section_n |   mean_outcome_coverage |   mean_future_q1 |   mean_future_q2 |   mean_future_q3 |   mean_future_q4 |   mean_future_q5 |      hac_se |     hac_t |   p_value |     bh_q |
|:--------------------------|----------:|-------------:|-------------:|--------------:|-----------------------:|------------------------:|-----------------:|-----------------:|-----------------:|-----------------:|-----------------:|------------:|----------:|----------:|---------:|
| conditional_activity_beta |         5 | -0.000362025 | -0.000455827 |          3235 |                31.3169 |                0.99396  |       0.00093327 |       0.00143198 |       0.00193388 |       0.00244853 |      0.000677697 | 0.000207412 | -1.74544  | 0.0809088 | 0.242726 |
| conditional_activity_beta |        20 |  0.000132466 | -0.000455808 |          3155 |                31.1307 |                0.977441 |       0.00116704 |       0.00218786 |       0.00315314 |       0.00415208 |      0.00155726  | 0.000653947 |  0.202563 | 0.839477  | 0.839477 |
| conditional_activity_beta |        60 | -0.00178529  | -0.00273443  |          2915 |                30.661  |                0.935893 |       0.00169309 |       0.00179601 |       0.00281742 |       0.00538446 |      0.00209472  | 0.00144153  | -1.23847  | 0.215543  | 0.323315 |
| rank_ic                   |         5 |  0.00660108  |  0.00273673  |          5065 |                35.2484 |                0.99396  |       0.00093327 |       0.00143198 |       0.00193388 |       0.00244853 |      0.000677697 | 0.0043892   |  1.50394  | 0.132598  | 0.201736 |
| rank_ic                   |        20 |  0.0093071   |  0.0071117   |          4990 |                35.021  |                0.977441 |       0.00116704 |       0.00218786 |       0.00315314 |       0.00415208 |      0.00155726  | 0.00621872  |  1.49663  | 0.134491  | 0.201736 |
| rank_ic                   |        60 |  0.00854357  |  0.00819583  |          4756 |                34.4474 |                0.935893 |       0.00169309 |       0.00179601 |       0.00281742 |       0.00538446 |      0.00209472  | 0.00856783  |  0.997167 | 0.318683  | 0.318683 |
| q5_q1                     |         5 | -0.000255574 | -0.000882968 |          4205 |                35.3354 |                0.99396  |       0.00093327 |       0.00143198 |       0.00193388 |       0.00244853 |      0.000677697 | 0.000598503 | -0.427022 | 0.669364  | 0.91843  |
| q5_q1                     |        20 |  0.000390226 | -0.000106136 |          4175 |                35.3354 |                0.977441 |       0.00116704 |       0.00218786 |       0.00315314 |       0.00415208 |      0.00155726  | 0.00158986  |  0.245447 | 0.80611   | 0.91843  |
| q5_q1                     |        60 |  0.000401633 |  0.000972414 |          4095 |                35.3354 |                0.935893 |       0.00169309 |       0.00179601 |       0.00281742 |       0.00538446 |      0.00209472  | 0.00392177  |  0.102411 | 0.91843   | 0.91843  |

## Period diagnostics

| metric                    |   horizon |    period |         mean |   valid_dates |
|:--------------------------|----------:|----------:|-------------:|--------------:|
| conditional_activity_beta |         5 | 2005_2012 |  0.000778668 |           143 |
| conditional_activity_beta |         5 | 2013_2019 |  0.000443345 |          1635 |
| conditional_activity_beta |         5 | 2020_2026 | -0.00137774  |          1457 |
| conditional_activity_beta |        20 | 2005_2012 |  0.0040098   |           121 |
| conditional_activity_beta |        20 | 2013_2019 |  0.00302313  |          1607 |
| conditional_activity_beta |        20 | 2020_2026 | -0.00345159  |          1427 |
| conditional_activity_beta |        60 | 2005_2012 |  0.00645733  |            81 |
| conditional_activity_beta |        60 | 2013_2019 |  0.00181975  |          1487 |
| conditional_activity_beta |        60 | 2020_2026 | -0.00626068  |          1347 |
| rank_ic                   |         5 | 2005_2012 |  0.0291404   |          1668 |
| rank_ic                   |         5 | 2013_2019 |  0.0149742   |          1760 |
| rank_ic                   |         5 | 2020_2026 | -0.0253673   |          1637 |
| rank_ic                   |        20 | 2005_2012 |  0.0352277   |          1623 |
| rank_ic                   |        20 | 2013_2019 |  0.023893    |          1760 |
| rank_ic                   |        20 | 2020_2026 | -0.0328462   |          1607 |
| rank_ic                   |        60 | 2005_2012 |  0.0276981   |          1469 |
| rank_ic                   |        60 | 2013_2019 |  0.0199037   |          1760 |
| rank_ic                   |        60 | 2020_2026 | -0.022977    |          1527 |
| q5_q1                     |         5 | 2005_2012 |  0.00148892  |           808 |
| q5_q1                     |         5 | 2013_2019 |  0.00170595  |          1760 |
| q5_q1                     |         5 | 2020_2026 | -0.00322554  |          1637 |
| q5_q1                     |        20 | 2005_2012 |  0.00276323  |           808 |
| q5_q1                     |        20 | 2013_2019 |  0.00722862  |          1760 |
| q5_q1                     |        20 | 2020_2026 | -0.00829238  |          1607 |
| q5_q1                     |        60 | 2005_2012 |  0.00178016  |           808 |
| q5_q1                     |        60 | 2013_2019 |  0.00980883  |          1760 |
| q5_q1                     |        60 | 2020_2026 | -0.0111704   |          1527 |

## Interpretation boundary

The primary result is the mean daily conditional activity coefficient from cross-sectional OLS, with predictors standardized within each date and controls for past relative returns (20/60/120/240), RV60, and log trailing mean VALUE60. HAC lags are horizon minus one; BH correction is applied separately to the three-horizon family for each reported metric.

The activity cohort is defined by signal availability. Univariate statistics use this cohort; the conditional regression uses its complete-case subset for all predeclared controls. Future relative returns are centered on the median among matched outcomes in the activity cohort.

These are in-sample historical associations in a PIT TOP50 universe. Statistical significance does not establish out-of-sample predictive validity, causality, alpha, or net economic value.
