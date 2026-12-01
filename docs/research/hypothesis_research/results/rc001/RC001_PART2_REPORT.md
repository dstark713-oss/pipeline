> **Superseded output.** This report belongs to the previous implementation, which invalidated portfolio days for missing security returns and did not correctly model buy-and-hold quantities. The Part 2 code and design have since been corrected. Do not interpret the figures below as results of the current implementation. Rerun Part 2 and replace this report before drawing conclusions.

# RC-001 Part 2: Portfolio application

Gross historical application diagnostic. This is not a forecast
validation, optimized strategy, or live allocation recommendation.

The experiment compares exclusion of the highest-RV 20/40/60/80%
of the PIT TOP50 cross-section. Excluded capital is either left in
zero-yield cash or redistributed equally among retained securities.
Formation RV window: 60 sessions from full adjusted history, including warm-up. 
Holding/rebalance horizons: 5/20/60.
PIT membership gates formation eligibility only; full adjusted history 
supplies RV and holding-period returns after PIT exit.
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
|                 60 |                 5 |                   nan   | baseline       |         4902 |            5490 |             0.892896 | incomplete_returns    |              1018 |       0.0182422 |         18.5706  |
|                 60 |                 5 |                     0.2 | cash           |         4959 |            5490 |             0.903279 | incomplete_returns    |              1018 |       0.0372483 |         37.9187  |
|                 60 |                 5 |                     0.2 | redistribute   |         4959 |            5490 |             0.903279 | incomplete_returns    |              1018 |       0.0460602 |         46.8893  |
|                 60 |                 5 |                     0.4 | cash           |         4992 |            5490 |             0.90929  | incomplete_returns    |              1018 |       0.0434755 |         44.2581  |
|                 60 |                 5 |                     0.4 | redistribute   |         4992 |            5490 |             0.90929  | incomplete_returns    |              1018 |       0.0718511 |         73.1444  |
|                 60 |                 5 |                     0.6 | cash           |         5018 |            5490 |             0.914026 | incomplete_returns    |              1018 |       0.0400059 |         40.726   |
|                 60 |                 5 |                     0.6 | redistribute   |         5018 |            5490 |             0.914026 | incomplete_returns    |              1018 |       0.0996881 |        101.482   |
|                 60 |                 5 |                     0.8 | cash           |         5045 |            5490 |             0.918944 | incomplete_returns    |              1018 |       0.0275003 |         27.9953  |
|                 60 |                 5 |                     0.8 | redistribute   |         5045 |            5490 |             0.918944 | incomplete_returns    |              1018 |       0.141357  |        143.902   |
|                 60 |                20 |                   nan   | baseline       |         4655 |            5480 |             0.849453 | incomplete_returns    |               255 |       0.054687  |         13.9452  |
|                 60 |                20 |                     0.2 | cash           |         4756 |            5480 |             0.867883 | incomplete_returns    |               255 |       0.0964455 |         24.5936  |
|                 60 |                20 |                     0.2 | redistribute   |         4756 |            5480 |             0.867883 | incomplete_returns    |               255 |       0.118741  |         30.2789  |
|                 60 |                20 |                     0.4 | cash           |         4827 |            5480 |             0.880839 | incomplete_returns    |               255 |       0.103819  |         26.4738  |
|                 60 |                20 |                     0.4 | redistribute   |         4827 |            5480 |             0.880839 | incomplete_returns    |               255 |       0.171072  |         43.6234  |
|                 60 |                20 |                     0.6 | cash           |         4883 |            5480 |             0.891058 | incomplete_returns    |               255 |       0.0979814 |         24.9853  |
|                 60 |                20 |                     0.6 | redistribute   |         4883 |            5480 |             0.891058 | incomplete_returns    |               255 |       0.242936  |         61.9488  |
|                 60 |                20 |                     0.8 | cash           |         4992 |            5480 |             0.910949 | incomplete_returns    |               255 |       0.0655415 |         16.7131  |
|                 60 |                20 |                     0.8 | redistribute   |         4992 |            5480 |             0.910949 | incomplete_returns    |               255 |       0.335425  |         85.5333  |
|                 60 |                60 |                   nan   | baseline       |         4058 |            5460 |             0.743223 | incomplete_returns    |                86 |       0.12422   |         10.6829  |
|                 60 |                60 |                     0.2 | cash           |         4333 |            5460 |             0.79359  | incomplete_returns    |                86 |       0.182715  |         15.7135  |
|                 60 |                60 |                     0.2 | redistribute   |         4333 |            5460 |             0.79359  | incomplete_returns    |                86 |       0.227552  |         19.5694  |
|                 60 |                60 |                     0.4 | cash           |         4606 |            5460 |             0.84359  | incomplete_returns    |                86 |       0.199073  |         17.1202  |
|                 60 |                60 |                     0.4 | redistribute   |         4606 |            5460 |             0.84359  | incomplete_returns    |                86 |       0.331554  |         28.5137  |
|                 60 |                60 |                     0.6 | cash           |         4706 |            5460 |             0.861905 | incomplete_returns    |                86 |       0.178289  |         15.3329  |
|                 60 |                60 |                     0.6 | redistribute   |         4706 |            5460 |             0.861905 | incomplete_returns    |                86 |       0.450373  |         38.7321  |
|                 60 |                60 |                     0.8 | cash           |         5021 |            5460 |             0.919597 | incomplete_returns    |                86 |       0.110924  |          9.53943 |
|                 60 |                60 |                     0.8 | redistribute   |         5021 |            5460 |             0.919597 | incomplete_returns    |                86 |       0.562468  |         48.3722  |

## Interpretation boundary

Historical CAGR, Sharpe, and drawdown are descriptive application
outcomes. They do not establish forecasting skill, causal risk
reduction, or deployable economic value. Compare cash and redistribution
variants separately: they answer different questions about exposure
reduction versus cross-sectional composition.
