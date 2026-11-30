# RC-001 Part 1: Statistical association of past and future realized volatility

Test whether past realized volatility relates to future realized volatility within the PIT TOP50 cross-section. This is a regularity test only, not forecast-model validation or economic/exposure analysis.

- Source: `data/processed/top50/top50_panel.parquet`, adjusted close and `bar_available`.
- Returns: log returns between adjacent panel sessions only, both bars available and positive. No fill or gap bridging.
- Universe: PIT membership on formation date; future data after exiting TOP50 remain eligible where valid.
- Past RV: square root of sum of squared returns over L sessions ending at t. Future RV: square root of sum of squared returns t+1 through t+H.
- Formation windows L={20,60,120}; horizons H={5,20,60}; nine combinations.
- Primary metric: daily cross-sectional Spearman correlation of log past RV and log future RV; average daily IC and BH correction across nine combinations.
- Supporting descriptive analysis: past-RV quintiles each date, future RV mean/median and fraction of observations in top future-RV quintile.
- Period diagnostics: 2005–2012, 2013–2019, 2020–2026 (partial).
- Inference: circular moving-block bootstrap over the daily IC calendar series (2,000 replicates, block length 20 sessions); report 95% intervals.
- Interpret as supportive only if positive association survives BH correction and is not confined to a single combination/period. This is not a forecast deployment gate.

No ML/GARCH/ARIMA, exposure rule, drawdown, portfolio, trading or economic-value analysis. Cross-sectional ranking association is distinct from within-instrument temporal forecasting and may reflect common market shocks.
