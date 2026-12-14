# H4 CNY/RUB — ARIMA first-pass design

**Status:** frozen design; implementation/run not yet authorized or performed.  
**Scope:** CNY/RUB only. No expansion to other instruments or models.

## Why this test remains legitimate
The authorial H4 pool explicitly listed standard ARIMA as a statistical alternative. Stage 0 permits ARIMA and its MA error component; this is not SMA/EMA price smoothing.

Stage-4 EDA reports signed-return ACF maximum 0.0778 at lag 2, while absolute-return dependence is stronger (0.3983 at lag 1). The prior conditional sign-randomization sensitivity for Ljung–Box did not reject (Holm p=1 for Q5/Q10/Q20). This gives directional ARIMA a low prior, not a pre-emptive verdict. ARIMA is a bounded omitted candidate, not a revival of the failed trend specifications or LB evidence.

## Target and forecast
- Series: CNY/RUB TOM log returns, within canonical continuity segments.
- Fit returns, not price level; d=0. No second differencing of returns without a separate approved rationale.
- Forecast conditional mean returns recursively and aggregate forecasts over the next H usable observations.
- H5 and H20, both formally assessed; H5 is primary for interpretation, H20 is co-reported and included in multiplicity correction.
- Respect PIT timestamp, stale/missing observations and continuity breaks. No bridging gaps.

## Candidate family and selection
At each monthly refit, choose by AIC **inside the training window only** among:
- ARIMA(0,0,0) with mean;
- ARIMA(1,0,0);
- ARIMA(0,0,1);
- ARIMA(1,0,1).

No p/q expansion, unrestricted automatic search, full-sample order selection or post-result model additions. If convergence/parameter admissibility fails, record a failed forecast; do not silently substitute an unregistered model. The zero-return forecast remains a separate baseline.

## Walk-forward
- Expanding WF.
- Five years of pretraining before the first OOS forecast, consistent with the research convention. Operationally: require at least 1,260 calendar trading observations/usable daily return rows (5 × 252) in the training history, and additionally verify that actual usable count is not below this due to gaps. Do not count synthetic/forward-filled rows.
- Refit/order-select once per month, every 21 usable observations; hold selected specification and estimated parameters fixed between refits, issuing recursive forecasts from the newly observed history without parameter re-estimation.
- Forecast dates and targets must be matched across ARIMA and every comparator. Purge/segment handling follows the canonical horizon target rules.

## Baselines, including random
Compare on matched OOS forecasts against:
1. zero return;
2. expanding historical mean;
3. previously tested Momentum-20 forecast;
4. previously tested LinReg-slope-60 forecast;
5. a train-only random forecast baseline: at each origin draw H-period cumulative-return forecasts from the empirical distribution of historical H-period cumulative returns available in that training window; use 1,000 seeded draws per origin and average their squared losses. The random baseline is a sanity floor, not the benchmark expected to beat zero/mean. Report its variability and do not let its seed be selected.

ARIMA must not merely beat a deliberately noisy random predictor; its substantive comparison is against zero and expanding mean, plus the two already tested trend forecasts.

## Error and predictive association metrics
- Primary forecast-error metric: OOS MSE, with paired loss difference and relative MSE reduction versus each baseline. RMSE is presentation; MAE secondary.
- No arbitrary absolute MSE cutoff: return-series scale makes such a threshold nonportable. Practical effect is reported as percentage MSE reduction and absolute ΔMSE, with confidence interval. A tiny statistically detectable gain is not called economically/practically compelling.
- Report predictive Pearson correlation between forecast and realized H-period return (time-series predictive correlation, often loosely called predictive IC). This is a **single-series** task: cross-sectional Rank IC is not defined here, and conventional cross-sectional ICIR is not transferable. Require point estimate > +0.02 as the user's minimal directional screen; also report block-bootstrap CI and p-value. Do not interpret correlation alone as sufficient forecast value.
- Report annual IC/correlation, annual MSE and relative MSE against the same baselines.

## Paired inference and multiplicity
Primary comparison is paired date-by-date loss differential:
d_t = squared_error_ARIMA,t − squared_error_baseline,t.
Negative mean d_t favors ARIMA.

Use a circular moving-block bootstrap over the chronological matched OOS loss-differential series:
- block length = 20 usable forecast origins, matching the longer target horizon and retaining local dependence induced by overlapping H20 labels;
- 9,999 bootstrap replicates, fixed published seed;
- resample contiguous blocks, not individual dates; preserve matched pairing within each sampled date;
- report two-sided 95% CI for mean ΔMSE and one-sided p-value for improvement (mean ΔMSE < 0), with plus-one correction;
- fixed family: 5 baselines × 2 horizons = 10 one-sided tests; Holm correction across all ten. Do not drop a comparator/horizon because it looks inconvenient.
- For predictive correlation, use the same 20-observation block bootstrap and report two-sided 95% CI and p-value against zero; this is a secondary fixed metric, not an additional MSE-family test.

Why this bootstrap: H5/H20 errors are serially dependent and targets overlap. IID standard errors or shuffling individual dates would pretend the time series is ten thousand independent coin flips. Blocks preserve short-run chronological dependence. A 20-origin block is transparent and tied to the longest forecast horizon; sensitivity at 10 and 40 may be reported, but the frozen decision uses 20. This does not guarantee validity under arbitrarily long regime dependence, so annual diagnostics remain mandatory.

## Annual/regime robustness
Do not demand every year pass. Isolated bad years or a pattern such as good-good-bad-good-good are compatible with regime-dependent usefulness.

Report per-year:
- OOS count/coverage;
- ARIMA and comparator MSE, relative MSE improvement;
- predictive correlation;
- selected ARIMA orders and fit-failure rate.

Reject as unstable if there is a clear persistent monotonic deterioration in relative error/predictive association across successive years, especially when the latest years are consistently worse; isolated failures are not a veto. Describe the sequence and quantify trend (e.g. Kendall trend statistic as a diagnostic), but do not convert a small number of calendar years into a brittle universal pass/fail p-value. Missing/failed forecasts must remain visible and coverage must be compared.

## Gate and interpretation
A credible survival requires:
- adjusted p < 0.05 for improvement over zero and expanding-mean baselines (Holm-adjusted within the fixed ten-test family);
- predictive correlation point estimate > 0.02, with its bootstrap uncertainty reported;
- meaningful relative MSE improvement rather than a negligible edge;
- no clear monotonic degradation in annual robustness;
- transparent coverage and failure rate.

If only the random baseline is beaten, or only one weak comparator is beaten, the result does not survive. If error improves but correlation fails, report forecast calibration/error benefit without directional-skill claim and classify at most conditional pending interpretation. If point estimate meets thresholds but CI includes zero, it does not pass inferential gate.

This is a forecast of CNY/RUB expected return. Not volatility forecasting, risk module, portfolio sizing or causal explanation. No higher-order ARIMA or alternate differencing revival after a negative result.

## Frozen by user on 2026-12-14
Expanding WF; monthly refit; five-year pretraining; H5/H20; block-bootstrap inference delegated to research architect; minimum practical effect judged from forecast error and confidence interval, without arbitrary absolute MSE threshold; predictive IC screen >0.02; p-value gate <0.05; random baseline required; annual stability allows isolated bad years but rejects clear monotonic deterioration.

## Implementation and execution

Implementation entry point: python -m scripts.global_macro_research.h4_arima_cnyrub

Unit tests: python -m unittest scripts.global_macro_research.tests.test_h4_arima_cnyrub -v

The implementation reuses the already-tested H4-A Momentum-20 and LinReg-slope-60 modules as matched OOS comparators. It adds a train-only empirical random forecast baseline (1,000 draws per origin; expected squared loss). The fixed MSE family is five baselines × two horizons = ten paired tests, with one-sided improvement p-values and Holm correction. Predictive time-series correlation is tested with a separate two-horizon Holm family. Annual ICIR is the descriptive mean/std ratio of annual predictive correlations; it is not cross-sectional ICIR.

The bootstrap is a paired circular moving-block bootstrap over the complete ordered forecast-origin timeline. Missing forecasts remain masked in place rather than compressing time. Primary block length 20, 9,999 repetitions, fixed seed 20261214. MSE improvement p-values are one-sided and Holm-adjusted across the ten baseline/horizon tests. Predictive-IC p-values are two-sided and Holm-adjusted across H5/H20. The annual monotonic-degradation diagnostic uses Kendall tau for both the annual ARIMA/best-of-zero-and-expanding-mean MSE ratio and annual predictive IC; it flags only sustained deterioration (at least five annual observations, tau >= 0.6 for error ratio or tau <= -0.6 for IC, plus worsening endpoints), not isolated bad years.

Code:
- scripts/global_macro_research/h4_arima_cnyrub.py
- scripts/global_macro_research/tests/test_h4_arima_cnyrub.py

Run outputs are local and are not committed by the experiment:
- machine-readable: data/gm_dataset/h4_arima_cnyrub/
- review report: docs/research/global_macro_trading/reports/stage1_h4_cnyrub_arima_report.md

Runtime status: code and synthetic unit tests are committed. The assistant has not run the local unit tests or the user's SQLite experiment. Commit presence is not runtime verification.
