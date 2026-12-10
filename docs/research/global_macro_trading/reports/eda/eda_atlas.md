# Global Macro EDA — Data Atlas

Generated UTC: 2026-12-10T13:46:35.826589+00:00

- Processing version: 2026-12-09-fast-pass-v4
- Instruments: 17
- Six descriptive modules run concurrently; inner numeric operations are vectorized.
- This is characterization/model-design context, not a hypothesis sweep, validated edge, causal analysis or strategy.
- Fundamental/information-structure features excluded. Close availability is upstream panel responsibility; not re-audited here.

## Universe

| Instrument | Group | Series | N returns/changes | First | Last |
|---|---|---|---:|---|---|
| BRENT_FUT_YAHOO | asset | log_return | 4652 | 2007-07-31 | 2026-12-01 |
| BTCUSDT_SPOT | asset | log_return | 4458 | 2014-09-18 | 2026-12-01 |
| CNYRUB_TOM | asset | log_return | 3412 | 2013-04-16 | 2026-12-01 |
| COPPER_FUT_YAHOO | asset | log_return | 6009 | 2000-08-31 | 2026-12-01 |
| DXY | marker | log_return | 9360 | 1990-01-02 | 2026-12-01 |
| ETHUSDT_SPOT | asset | log_return | 3309 | 2017-11-10 | 2026-12-01 |
| GOLD_FUT_YAHOO | asset | log_return | 3743 | 2012-01-04 | 2026-12-01 |
| IMOEX | asset | log_return | 7193 | 1997-09-23 | 2026-12-01 |
| NASDAQ100_INDEX | asset | log_return | 9296 | 1990-01-03 | 2026-12-01 |
| RGBI | asset | log_return | 5810 | 2003-01-09 | 2026-12-01 |
| SP500_INDEX | asset | log_return | 9296 | 1990-01-03 | 2026-12-01 |
| US10Y | marker | yield_change_bps | 9234 | 1990-01-03 | 2026-12-01 |
| US13W | marker | yield_change_bps | 9224 | 1990-01-03 | 2026-12-01 |
| US5Y | marker | yield_change_bps | 9234 | 1990-01-03 | 2026-12-01 |
| VIX | marker | log_return | 8973 | 1990-01-03 | 2026-12-01 |

## Descriptive implications for model design

- 13 series with excess kurtosis above 3: examine robust/quantile objectives and tail-aware evaluation; don't assume Gaussian errors.
- 6 series with |skew| above 0.75: consider asymmetric loss/conditional tail treatment.
- 11 series flagged for absolute-return dependence (ACF >0.15 at lag 1/5/20): volatility-state or conditional-risk models may be relevant; this is not directional alpha.
- 29 rolling-volatility summaries have coefficient of variation >0.5: investigate state-dependent normalization/adaptation, with walk-forward validation.
- Pearson/Spearman divergence in matched cross-asset relationships motivates checking nonlinear transforms/conditional models, not causal interpretation.
- Descriptive lead-lag patterns can motivate a small Stage-5 hypothesis set only after availability, dependence, multiple testing and time-split controls.
- State-conditioned differences are retrospective full-sample summaries; state thresholds must be recalibrated inside training folds.

## Module outputs

| Module | CSV | Contents |
|---|---|---|
| Distribution | distribution.csv | Quantiles, skew, kurtosis, tail frequency |
| Temporal | temporal.csv; rolling_states.csv | Half-sample comparison and segment-aware rolling mean/volatility |
| Dependence | dependence.csv | Return, absolute-return and squared-return ACF |
| Cross asset | cross_asset.csv | Exact start/end interval matched Pearson/Spearman and conditional association |
| Lead/lag | lead_lag.csv | Directional lag maps, segment-safe over common dates |
| Regimes | volatility_states.csv | Return distributions by rolling-volatility state |

## Boundaries and caveats

- No p-values, multiple-testing correction, holdout, causality claims, fitted models, trading signals, backtests or P&L.
- Return series are constructed only within processed continuity segments; rolling windows and autocorrelation do not bridge masked/broken chains.
- Cross-asset matches require identical return start/end intervals and never forward-fill stale closes. This does not certify intraday close ordering; that is the upstream decision-panel timing convention.
- Lead/lag lags are successive common observed dates, not universal exchange sessions or calendar-day durations.
- Regime cutoffs use full-sample quantiles for descriptive visualization only; not deployable PIT thresholds.
- Commodity continuous series retain VENDOR_CONTINUOUS_ASSUMPTION, not verified same-contract returns.
- Overlapping rolling windows are dependent; window counts are not independent samples.
- CNYRUBF/IMOEXF volume proxies excluded from price-return blocks.

## Artifacts

- data/gm_dataset/eda/distribution.csv
- data/gm_dataset/eda/temporal.csv
- data/gm_dataset/eda/rolling_states.csv
- data/gm_dataset/eda/dependence.csv
- data/gm_dataset/eda/cross_asset.csv
- data/gm_dataset/eda/lead_lag.csv
- data/gm_dataset/eda/volatility_states.csv
