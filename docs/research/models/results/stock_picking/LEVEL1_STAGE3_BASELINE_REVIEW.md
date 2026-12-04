# Level 1 Stage 3 — Baseline Review

Generated from local Stage 3 Parquet artifacts. Returns are arithmetic means of date-level cross-sectional portfolio-label summaries, expressed in basis points. Coverage is valid outcomes divided by selected names.

The random-draw percentiles describe the 250 reproducible date-wise draw sequences. They are not confidence intervals and are not independent market histories. All results are descriptive: no significance tests are performed because forward outcomes overlap.

The final_lockbox rows are reported separately and must not be used to tune features, models, or thresholds.

| block | horizon | baseline | dates | mean_relative_return_bp | mean_forward_log_return_bp | outcome_coverage_pct | rs_minus_random_relative_bp | random_draw_p05_relative_bp | random_draw_median_relative_bp | random_draw_p95_relative_bp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| history_0_50 | 5.00 | equal_weight_pit_top50 | 2748.00 | 23.11 | 4.87 | 90.74 |  |  |  |  |
| history_0_50 | 5.00 | frozen_rs_240_60_top10 | 2748.00 | 35.94 | 9.70 | 94.75 |  |  |  |  |
| history_0_50 | 5.00 | matched_random_top10 | 2748.00 | 22.65 | -3.59 | 94.98 | 13.29 | 20.16 | 22.63 | 25.01 |
| history_0_50 | 20.00 | equal_weight_pit_top50 | 2748.00 | 22.25 | 66.64 | 87.82 |  |  |  |  |
| history_0_50 | 20.00 | frozen_rs_240_60_top10 | 2748.00 | 81.46 | 78.98 | 92.44 |  |  |  |  |
| history_0_50 | 20.00 | matched_random_top10 | 2748.00 | 28.62 | 26.14 | 92.70 | 52.85 | 23.74 | 28.55 | 33.69 |
| history_0_50 | 60.00 | equal_weight_pit_top50 | 2748.00 | 0.77 | 276.99 | 83.39 |  |  |  |  |
| history_0_50 | 60.00 | frozen_rs_240_60_top10 | 2748.00 | 150.71 | 243.92 | 88.35 |  |  |  |  |
| history_0_50 | 60.00 | matched_random_top10 | 2748.00 | 21.87 | 115.08 | 88.64 | 128.84 | 12.84 | 21.67 | 32.26 |
| lockbox_90_100 | 5.00 | equal_weight_pit_top50 | 550.00 | 0.20 | -50.47 | 98.64 |  |  |  |  |
| lockbox_90_100 | 5.00 | frozen_rs_240_60_top10 | 550.00 | 3.55 | -47.13 | 98.35 |  |  |  |  |
| lockbox_90_100 | 5.00 | matched_random_top10 | 550.00 | -2.82 | -53.49 | 98.85 | 6.37 | -11.93 | -2.75 | 6.25 |
| lockbox_90_100 | 20.00 | equal_weight_pit_top50 | 550.00 | -13.59 | -166.84 | 95.64 |  |  |  |  |
| lockbox_90_100 | 20.00 | frozen_rs_240_60_top10 | 550.00 | -2.03 | -155.28 | 95.02 |  |  |  |  |
| lockbox_90_100 | 20.00 | matched_random_top10 | 550.00 | -26.73 | -179.98 | 95.88 | 24.70 | -44.21 | -26.51 | -7.83 |
| lockbox_90_100 | 60.00 | equal_weight_pit_top50 | 550.00 | -59.22 | -472.62 | 87.60 |  |  |  |  |
| lockbox_90_100 | 60.00 | frozen_rs_240_60_top10 | 550.00 | -37.97 | -451.36 | 86.00 |  |  |  |  |
| lockbox_90_100 | 60.00 | matched_random_top10 | 550.00 | -94.07 | -507.47 | 87.81 | 56.10 | -119.80 | -94.84 | -65.87 |
| oos_50_60 | 5.00 | equal_weight_pit_top50 | 549.00 | 15.13 | 29.99 | 98.71 |  |  |  |  |
| oos_50_60 | 5.00 | frozen_rs_240_60_top10 | 549.00 | 29.21 | 44.06 | 98.85 |  |  |  |  |
| oos_50_60 | 5.00 | matched_random_top10 | 549.00 | 18.43 | 33.29 | 99.30 | 10.78 | 8.67 | 18.65 | 26.63 |
| oos_50_60 | 20.00 | equal_weight_pit_top50 | 549.00 | 32.52 | 106.09 | 98.37 |  |  |  |  |
| oos_50_60 | 20.00 | frozen_rs_240_60_top10 | 549.00 | 88.46 | 162.03 | 98.74 |  |  |  |  |
| oos_50_60 | 20.00 | matched_random_top10 | 549.00 | 42.85 | 116.42 | 99.15 | 45.61 | 28.63 | 42.30 | 57.91 |
| oos_50_60 | 60.00 | equal_weight_pit_top50 | 549.00 | 39.91 | 280.16 | 97.49 |  |  |  |  |
| oos_50_60 | 60.00 | frozen_rs_240_60_top10 | 549.00 | 148.28 | 388.53 | 98.62 |  |  |  |  |
| oos_50_60 | 60.00 | matched_random_top10 | 549.00 | 51.02 | 291.26 | 98.87 | 97.26 | 23.91 | 50.97 | 79.07 |
| oos_60_70 | 5.00 | equal_weight_pit_top50 | 550.00 | 12.55 | -3.01 | 99.58 |  |  |  |  |
| oos_60_70 | 5.00 | frozen_rs_240_60_top10 | 550.00 | 27.06 | 11.51 | 99.44 |  |  |  |  |
| oos_60_70 | 5.00 | matched_random_top10 | 550.00 | 14.97 | -0.59 | 99.58 | 12.09 | 7.17 | 14.91 | 23.16 |
| oos_60_70 | 20.00 | equal_weight_pit_top50 | 550.00 | 18.50 | 5.38 | 99.40 |  |  |  |  |
| oos_60_70 | 20.00 | frozen_rs_240_60_top10 | 550.00 | 80.62 | 67.50 | 99.05 |  |  |  |  |
| oos_60_70 | 20.00 | matched_random_top10 | 550.00 | 28.88 | 15.76 | 99.40 | 51.74 | 14.28 | 29.00 | 42.48 |
| oos_60_70 | 60.00 | equal_weight_pit_top50 | 550.00 | 43.36 | 51.34 | 99.17 |  |  |  |  |
| oos_60_70 | 60.00 | frozen_rs_240_60_top10 | 550.00 | 186.17 | 194.16 | 98.36 |  |  |  |  |
| oos_60_70 | 60.00 | matched_random_top10 | 550.00 | 64.68 | 72.67 | 99.16 | 121.49 | 42.85 | 62.99 | 90.85 |
| oos_70_80 | 5.00 | equal_weight_pit_top50 | 549.00 | 24.00 | 1.84 | 97.40 |  |  |  |  |
| oos_70_80 | 5.00 | frozen_rs_240_60_top10 | 549.00 | 56.13 | 42.95 | 96.88 |  |  |  |  |
| oos_70_80 | 5.00 | matched_random_top10 | 549.00 | 23.29 | 10.12 | 97.07 | 32.83 | 13.35 | 23.37 | 32.62 |
| oos_70_80 | 20.00 | equal_weight_pit_top50 | 549.00 | 67.53 | 33.10 | 91.79 |  |  |  |  |
| oos_70_80 | 20.00 | frozen_rs_240_60_top10 | 549.00 | 160.82 | 139.55 | 90.57 |  |  |  |  |
| oos_70_80 | 20.00 | matched_random_top10 | 549.00 | 67.02 | 45.75 | 90.65 | 93.80 | 47.38 | 67.57 | 84.89 |
| oos_70_80 | 60.00 | equal_weight_pit_top50 | 549.00 | 144.70 | 172.55 | 82.00 |  |  |  |  |
| oos_70_80 | 60.00 | frozen_rs_240_60_top10 | 549.00 | 320.81 | 452.77 | 79.62 |  |  |  |  |
| oos_70_80 | 60.00 | matched_random_top10 | 549.00 | 156.00 | 287.95 | 79.45 | 164.82 | 116.05 | 155.68 | 191.90 |
| oos_80_90 | 5.00 | equal_weight_pit_top50 | 550.00 | 19.82 | 7.21 | 99.14 |  |  |  |  |
| oos_80_90 | 5.00 | frozen_rs_240_60_top10 | 550.00 | 33.31 | 20.69 | 97.37 |  |  |  |  |
| oos_80_90 | 5.00 | matched_random_top10 | 550.00 | 21.01 | 8.38 | 98.95 | 12.31 | 10.83 | 20.98 | 31.40 |
| oos_80_90 | 20.00 | equal_weight_pit_top50 | 550.00 | 30.34 | 1.24 | 98.57 |  |  |  |  |
| oos_80_90 | 20.00 | frozen_rs_240_60_top10 | 550.00 | 47.52 | 0.53 | 96.61 |  |  |  |  |
| oos_80_90 | 20.00 | matched_random_top10 | 550.00 | 38.90 | -8.08 | 98.29 | 8.62 | 15.40 | 39.04 | 58.73 |
| oos_80_90 | 60.00 | equal_weight_pit_top50 | 550.00 | 7.09 | 41.89 | 96.83 |  |  |  |  |
| oos_80_90 | 60.00 | frozen_rs_240_60_top10 | 550.00 | -23.69 | -185.93 | 94.90 |  |  |  |  |
| oos_80_90 | 60.00 | matched_random_top10 | 550.00 | -5.55 | -167.79 | 96.46 | -18.13 | -42.87 | -4.67 | 27.92 |
