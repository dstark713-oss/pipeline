# H4 CNY/RUB — ARIMA first-pass design

**Status:** proposed forgotten-step recovery; not implemented or run.  
**Branch:** CNY/RUB own-series dynamics. This is a narrow return-series forecast test, not a resurrection of the closed momentum/linear-slope or Ljung–Box claims.

## Why this test remains legitimate
The authorial H4 pool explicitly listed standard ARIMA as a statistical alternative. Stage 0 permits ARIMA and its MA error component; this is not SMA/EMA price smoothing.

The Stage-4 EDA digest reports:
- CNY/RUB signed-return ACF maximum listed at lag 2: 0.0778 (small).
- Absolute-return ACF: 0.3983 at lag 1; squared-return ACF: 0.3016 at lag 1 / 0.4074 at lag 2.
This suggests much clearer magnitude/volatility persistence than signed-return persistence. It gives ARIMA a **low prior for directional skill**, but a small falsifiable test is justified because the model family was explicitly authored and omitted from the earlier H4 first pass.

The conditional sign-randomization sensitivity for the Ljung–Box Q5/Q10/Q20 family did not reject (Holm p=1 for all). Do not reinterpret ARIMA as already supported by that diagnostic. The LB test and ARIMA forecasting question are related but not identical.

## Target
- Series: CNY/RUB TOM log returns, constructed within canonical continuity segments.
- Fit on return series, not price level.
- Set d=0 initially. Do not mechanically difference a return series again; integration/differencing order requires a separate stationarity rationale.
- Forecast expected next-observation returns from ARMA(p,q), then aggregate the sequential forecast means over the next H usable observations.
- H5 primary; H20 secondary.
- Preserve the canonical PIT timestamp, stale/missing observations and continuity breaks. No bridging gaps.

## Small model family
At each refit, select by AIC **inside the training window only** from:
- ARIMA(0,0,0) with mean (reference constant-mean ARMA form);
- ARIMA(1,0,0);
- ARIMA(0,0,1);
- ARIMA(1,0,1).

No p/q grid expansion, no automatic unrestricted order search, no full-sample order selection. If convergence/parameter admissibility fails, record failure; do not silently substitute an unregistered model. The zero-return forecast remains an external benchmark.

## Validation and baselines
- Expanding chronological WF; minimum 756 usable training returns before first forecast.
- Refit every 21 usable observations; forecast recursively for H5/H20 and aggregate expected returns.
- Compare on matched OOS dates against:
  1. zero-return forecast;
  2. expanding historical mean forecast;
  3. previously tested Momentum-20 forecast;
  4. previously tested LinReg-slope-60 forecast.
- Primary loss: squared forecast error / MSE; RMSE presentation. MAE secondary.
- Paired block inference on OOS loss differences, preserving chronology and overlapping target dependence. Fixed confirmatory family: ARIMA-vs-four comparators × H5/H20 = 8 comparisons; Holm correction. Report all, including failures and coverage.
- Annual/rolling diagnostics are stability checks, not new opportunities to select the best order or regime.

## Gate
ARIMA survives only if its selected train-only algorithm demonstrates statistically supported and practically meaningful incremental OOS forecast skill against the strongest predeclared baseline, with stable chronology and adequate coverage. Otherwise close the tested ARIMA(≤1, d=0, ≤1) family. Do not reanimate via higher orders or alternate differencing after a negative result.

## Interpretation boundary
This forecasts expected CNY/RUB return. It is not volatility forecasting, not a risk module, not portfolio sizing, and not a causal explanation. Strong |r|/r² ACF cannot be cited as evidence of directional ARIMA skill.

## Pre-run items to freeze
Exact WF first/last dates and refit mechanics, block length/repetitions, minimum practical MSE improvement, and treatment of model-selection failures. No implementation or local run is authorized by this design alone.
