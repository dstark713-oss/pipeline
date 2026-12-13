# H4-A — CNY/RUB own-series trend baseline

**Status:** approved design; implementation committed; local tests and experiment not yet runtime-verified.  
**Research track:** user H4, Stage 1.  
**Scope:** first block only. Conditional state augmentation is a later gate and is not implemented here.

## 1. Research question

Does a simple own-series trend feature contain incremental out-of-sample information about future CNY/RUB cumulative log return?

This is a directional/return-prediction question. It is not a risk-management evaluation, volatility-control design, or portfolio test. The economic intuition that high volatility during a clean directional rise may accompany larger upward moves is retained as a later hypothesis, not treated as an established result.

## 2. Two independent feature modules

The modules are deliberately separate. They are trained, evaluated, reported, and stored independently. No combined Momentum + slope model is fitted.

### A. Momentum

- Module: scripts/global_macro_research/h4_momentum.py
- Feature: sum of the last 20 usable close-to-close log returns.
- Formula: M20(t) = sum of r(t-i), i=0..19.
- The latest return used must be strictly prior to the decision date.

### B. Linear-regression slope

- Module: scripts/global_macro_research/h4_linreg_slope.py
- Feature: OLS slope of log close against integer time over the last 60 usable closes.
- The 60-close window must remain within one continuity segment.
- Slope is retained in log-return-per-observation units; no post-hoc normalization or window search.

The two feature definitions are not assumed equivalent. Their separate outputs allow either one to be reused later without carrying the other.

## 3. Target and horizons

For each decision date, target is the future cumulative close-to-close log return:

R(H,t) = sum of r(t+i), i=1..H in the ordered usable CNY/RUB observation sequence, with the actual implementation aligned to the first target close on/after the decision date.

- H20: primary horizon.
- H5 and H60: secondary horizons.

A target is invalid if any required return is missing or crosses a continuity-segment boundary. No forward fill, synthetic observations, or zero-return imputation.

## 4. Forecast models and baselines

Each feature module is tested as a separate one-dimensional OLS forecast:

future_return_H = intercept + beta × feature

No multivariate model, feature interaction, hyperparameter tuning, or OOS parameter search.

Baselines, evaluated on exactly the same OOS dates:
1. Zero-return forecast.
2. Expanding historical mean of the target, computed from eligible training observations only.

## 5. Walk-forward and leakage controls

- Canonical decision calendar from the existing decision-panel SQLite.
- Feature source close must be strictly earlier than decision_date.
- Monthly expanding walk-forward.
- Minimum 756 complete training observations.
- A training label is eligible only if its decision date is before the test month and its full forward target end date is strictly before the first test decision date.
- No scaling is needed for a one-feature OLS model; the intercept and slope are fit on the training fold only.
- Each module uses its own valid feature/target rows; results are not forced onto a shared sample if feature availability differs. Comparisons against baselines are paired within that module's own OOS dates.

## 6. Metrics and inference

Primary metric: OOS MSE. Also report RMSE, MAE, Pearson IC and directional accuracy.

Primary paired loss:
ΔMSE = MSE(trend model) − MSE(baseline). Negative values favor the trend model.

Confirmatory family: four H20 comparisons:
- Momentum vs zero.
- Momentum vs expanding mean.
- LinReg slope vs zero.
- LinReg slope vs expanding mean.

Inference:
- Circular moving-block bootstrap over the complete ordered OOS target-observation timeline; missing/invalid forecast positions remain masked rather than being compressed into adjacent observations.
- Report valid N, full timeline N and median effective bootstrap N.
- 40-observation primary block.
- 9,999 repetitions.
- Seed 29.
- Two-sided centered-bootstrap p-values and 95% percentile intervals.
- Holm correction across the fixed family of four.

H5/H60 are secondary descriptive checks and do not expand the confirmatory family. Annual metrics are chronological stability diagnostics with N; no annual p-value fishing.

## 7. Decision rule

A model is not accepted on point MSE improvement alone. Primary evidence requires:
- negative paired ΔMSE;
- 95% interval wholly below zero;
- Holm-adjusted p < 0.05;
- improvement not obviously concentrated in one isolated calendar episode.

If the sample is too short for the specified block inference, result is inconclusive rather than a pass.

A predictive result is not yet a trading strategy or proof of monetizable performance.

## 8. Later gate: conditional movement quality

Not implemented in H4-A. If at least one simple trend module survives, a separate H4-B design may test whether market-state descriptors add information beyond that trend.

Candidate concepts discussed:
- return autocorrelation;
- directional path quality / Efficiency Ratio;
- volatility regime.

The later question is whether high volatility conditional on a clean positive trend helps identify larger upward moves. This is an alpha/return-information hypothesis, not a risk-control hypothesis.

Logistic Regression with predeclared transformed and interaction features is the preferred initial nonlinear-statistical challenger. A shallow decision tree may be considered as an interpretable if-else challenger. Gradient Boosting is excluded from the current proposal. H4-B requires a separate frozen target, feature definitions, baseline, family and approval after H4-A review.

## 9. Runtime and provenance

The implementation and tests are committed. Run tests with `python -m unittest scripts.global_macro_research.tests.test_h4_trend -v`, then run `python -m scripts.global_macro_research.h4_trend`. The assistant has not executed the user's local SQLite experiment or unit tests. Do not treat commit presence as test success or a scientific result. Local machine-readable outputs are written under data/gm_dataset/h4_a/; the generated Markdown report is written under docs/research/global_macro_trading/reports/.
