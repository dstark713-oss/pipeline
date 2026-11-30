# RC-001 Part 2: Portfolio application

Gross historical application diagnostic. This is not a forecast
validation, optimized strategy, or live allocation recommendation.

The experiment compares exclusion of the highest-RV 20/40/60/80%
of the PIT TOP50 cross-section. Excluded capital is either left in
zero-yield cash or redistributed equally among retained securities.
Formation RV window: 60 sessions. Holding/rebalance horizons: 5/20/60.
Signal is formed after close t; holdings earn returns from t+1 to t+H.
Weights remain fixed within each holding period.

Cash yield, transaction costs, and slippage are excluded.
Turnover is reported but not charged. A missing return for any held
security invalidates that portfolio day; no filling or ex-post
redistribution is performed. Path metrics are withheld if coverage
is incomplete.

## Results

|   formation_window |   holding_horizon |   excluded_top_fraction | capital_mode   |   valid_days |   calendar_days |   valid_day_coverage | path_metrics_status   |   rebalance_count |   mean_turnover |   total_turnover |
|-------------------:|------------------:|------------------------:|:---------------|-------------:|----------------:|---------------------:|:----------------------|------------------:|----------------:|-----------------:|
|                 60 |                 5 |                   nan   | baseline       |         4263 |            5485 |             0.777211 | incomplete_returns    |               975 |       0.0151143 |         14.7365  |
|                 60 |                 5 |                     0.2 | cash           |         4421 |            5485 |             0.806016 | incomplete_returns    |               975 |       0.0375121 |         36.5743  |
|                 60 |                 5 |                     0.2 | redistribute   |         4421 |            5485 |             0.806016 | incomplete_returns    |               975 |       0.0459643 |         44.8152  |
|                 60 |                 5 |                     0.4 | cash           |         4521 |            5485 |             0.824248 | incomplete_returns    |               975 |       0.043837  |         42.7411  |
|                 60 |                 5 |                     0.4 | redistribute   |         4521 |            5485 |             0.824248 | incomplete_returns    |               975 |       0.0713382 |         69.5547  |
|                 60 |                 5 |                     0.6 | cash           |         4612 |            5485 |             0.840839 | incomplete_returns    |               975 |       0.0420003 |         40.9503  |
|                 60 |                 5 |                     0.6 | redistribute   |         4612 |            5485 |             0.840839 | incomplete_returns    |               975 |       0.103596  |        101.006   |
|                 60 |                 5 |                     0.8 | cash           |         4740 |            5485 |             0.864175 | incomplete_returns    |               975 |       0.0287161 |         27.9982  |
|                 60 |                 5 |                     0.8 | redistribute   |         4740 |            5485 |             0.864175 | incomplete_returns    |               975 |       0.145913  |        142.265   |
|                 60 |                20 |                   nan   | baseline       |         3461 |            5480 |             0.631569 | incomplete_returns    |               245 |       0.0474887 |         11.6347  |
|                 60 |                20 |                     0.2 | cash           |         3770 |            5480 |             0.687956 | incomplete_returns    |               245 |       0.0940623 |         23.0453  |
|                 60 |                20 |                     0.2 | redistribute   |         3770 |            5480 |             0.687956 | incomplete_returns    |               245 |       0.115756  |         28.3602  |
|                 60 |                20 |                     0.4 | cash           |         3980 |            5480 |             0.726277 | incomplete_returns    |               245 |       0.105232  |         25.7819  |
|                 60 |                20 |                     0.4 | redistribute   |         3980 |            5480 |             0.726277 | incomplete_returns    |               245 |       0.172326  |         42.2198  |
|                 60 |                20 |                     0.6 | cash           |         4163 |            5480 |             0.759672 | incomplete_returns    |               245 |       0.0977834 |         23.9569  |
|                 60 |                20 |                     0.6 | redistribute   |         4163 |            5480 |             0.759672 | incomplete_returns    |               245 |       0.243467  |         59.6494  |
|                 60 |                20 |                     0.8 | cash           |         4511 |            5480 |             0.823175 | incomplete_returns    |               245 |       0.066008  |         16.172   |
|                 60 |                20 |                     0.8 | redistribute   |         4511 |            5480 |             0.823175 | incomplete_returns    |               245 |       0.336377  |         82.4123  |
|                 60 |                60 |                   nan   | baseline       |         2705 |            5460 |             0.495421 | incomplete_returns    |                83 |       0.112368  |          9.32658 |
|                 60 |                60 |                     0.2 | cash           |         3081 |            5460 |             0.564286 | incomplete_returns    |                83 |       0.187788  |         15.5864  |
|                 60 |                60 |                     0.2 | redistribute   |         3081 |            5460 |             0.564286 | incomplete_returns    |                83 |       0.233368  |         19.3695  |
|                 60 |                60 |                     0.4 | cash           |         3510 |            5460 |             0.642857 | incomplete_returns    |                83 |       0.200021  |         16.6017  |
|                 60 |                60 |                     0.4 | redistribute   |         3510 |            5460 |             0.642857 | incomplete_returns    |                83 |       0.332419  |         27.5908  |
|                 60 |                60 |                     0.6 | cash           |         3780 |            5460 |             0.692308 | incomplete_returns    |                83 |       0.172827  |         14.3447  |
|                 60 |                60 |                     0.6 | redistribute   |         3780 |            5460 |             0.692308 | incomplete_returns    |                83 |       0.432788  |         35.9214  |
|                 60 |                60 |                     0.8 | cash           |         4244 |            5460 |             0.777289 | incomplete_returns    |                83 |       0.1137    |          9.43713 |
|                 60 |                60 |                     0.8 | redistribute   |         4244 |            5460 |             0.777289 | incomplete_returns    |                83 |       0.579972  |         48.1377  |

## Interpretation boundary

Historical CAGR, Sharpe, and drawdown are descriptive application
outcomes. They do not establish forecasting skill, causal risk
reduction, or deployable economic value. Compare cash and redistribution
variants separately: they answer different questions about exposure
reduction versus cross-sectional composition.
