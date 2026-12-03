# Layer 2 — RS TOP10 with RV60 sizing

## Portfolio comparison
          variant  valid_days  calendar_days  valid_day_coverage  path_complete  ending_wealth     cagr  annualized_volatility  max_drawdown  sharpe_zero_rf   calmar  mean_invested_weight  mean_cash_weight  mean_stale_weight  max_stale_weight  stale_exposure_days  mean_terminal_weight  terminal_exposure_days  rebalance_count  mean_one_way_turnover  total_one_way_turnover  missed_signal_rebalances
A_equal_weight_RS        5255           5255                 1.0           True       2.159877 0.037618               0.274298     -0.745632        0.274880 0.050451              1.000000          0.000000           0.015398          1.000000                  554              0.000075                       4               70               0.384911               26.943769                        18
  B_RV60_sized_RS        5255           5255                 1.0           True       1.334142 0.013921               0.107042     -0.465700        0.183014 0.029892              0.408841          0.591159           0.005593          0.408536                  406              0.000009                       2               70               0.273308               19.131540                        18

## Paired inference and random-assignment control
 mean_daily_return_difference_A_minus_B  hac_n  hac_lag   hac_se  hac_p_value  mean_diff_bootstrap_60_low  mean_diff_bootstrap_60_high  vol_diff_B_minus_A_bootstrap_60_low  vol_diff_B_minus_A_bootstrap_60_high  mean_diff_bootstrap_120_low  mean_diff_bootstrap_120_high  vol_diff_B_minus_A_bootstrap_120_low  vol_diff_B_minus_A_bootstrap_120_high  mean_daily_return_difference_B_minus_mean_C  B_minus_mean_C_hac_p_value  random_control_permutations  B_cagr_percentile_vs_C  B_volatility_percentile_vs_C  B_max_drawdown_percentile_vs_C  B_sharpe_percentile_vs_C
                               0.000221 5255.0     59.0 0.000173     0.201261                   -0.000136                     0.000543                            -0.200632                             -0.134486                    -0.000097                      0.000518                             -0.206627                              -0.131528                                    -0.000003                    0.933987                        250.0                     NaN                           NaN                             NaN                       NaN
                                    NaN    NaN      NaN      NaN          NaN                         NaN                          NaN                                  NaN                                   NaN                          NaN                           NaN                                   NaN                                    NaN                                          NaN                         NaN                          NaN                     0.5                           0.0                           0.348                     0.528

## Interpretation boundary
- A is equal-weight frozen RS TOP10; B applies RV60 quintile weights; C randomly permutes B's exact date-specific weight multiset across the same ten names.
- The missing-RV rule retains the 10% baseline weight and is counted explicitly.
- Return/risk trade-off is reviewed after seeing the results. This is exploratory decision-making, not a confirmatory pass/fail test.
- Gross adjusted-price returns exclude cash-dividend reinvestment, costs, slippage, financing and capacity effects.
- The 60-session zero-recovery terminal rule is an inferred proxy, not an official delisting feed.
- This is a user-run full-history experiment; the local source database remains outside GitHub. Interpretation is recorded in `LAYER2_REVIEW_01.md`.
