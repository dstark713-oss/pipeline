# Stage 3 / C4.4 — Frozen OOS comparison and inference protocol

**Status:** FROZEN / OWNER APPROVED  
**Approval date:** 2026-12-17  

> **Superseded for C4.4 execution compute settings:** see `stage3_c4_4_frozen_oos_protocol_v2.md` (2026-12-18). All non-compute statistical rules remain in force; v2 replaces only the GARCH simulation method and path budget.
**Scope:** Pre-experiment protocol for C4 Marginal Tail Risk. This document authorizes the OOS experiment only after implementation readiness checks; it does not itself execute the experiment or promote a model to Selector.

## 1. Research question and immutable scope

Determine whether any of the three challenger models provides a reliable OOS forecast of the conditional lower 5% return quantile beyond both approved distributional baselines.

- Universe: all ten tradable instruments — IMOEX, BTC, ETH, NASDAQ100, S&P500, Copper, Brent, Gold, RGBI, CNY/RUB.
- Horizons: H5 and H20 cumulative future log returns.
- Primary target: conditional lower 5% return quantile (VaR 5%).
- Secondary target: ES 5%, only where the model emits a valid finite estimate.
- Information set: own-asset history only. No cross-asset predictors, context markers, external triggers or added features.
- Five candidate models remain exactly those frozen in the parent C4 design: EWMA-Gaussian, Gaussian GARCH(1,1), pooled Student-t GARCH(1,1), per-asset/horizon Quantile Regression, and per-asset/horizon POT-GPD.
- No strategy, PnL, portfolio sizing, Selector promotion or production Risk Manager integration.

The ten instrument tasks continue to produce one canonical `C4_MARGINAL_TAIL_RISK` module. The fixed ten-instrument registry and all model/horizon status slots remain present.

## 2. Expanding walk-forward and PIT rules

- Monthly expanding folds.
- At each fold, all fitted model parameters and train transformations use only admissible training rows.
- A training row is admissible only when both `decision_date < fold_start` and `target_end_close_date < fold_start`.
- Full target-end purge is mandatory for H5 and H20.
- Fold-fitted parameters are frozen for the following monthly OOS fold.
- Causal own-history inputs, including EWMA state/scale and QR origin features, may update at each decision origin using only observations available by that origin.
- No full-sample scaling, threshold estimation, parameter refit on OOS targets, imputation, forward-fill or synthetic returns.
- Model comparisons use matched OOS origins for each pair. Coverage and failure rates are always reported; a model cannot gain an advantage by silently omitting difficult origins.

The existing Stage 0 decision panel, 00:05 UTC convention, source freshness and continuity rules remain authoritative.

## 3. Primary VaR score

Use positive loss convention (L_{t,H}=-R_{t,H}). Each model's lower 5% return VaR is converted to the corresponding 95th percentile loss forecast.

Primary score: quantile pinball loss at (	au=0.95):

`rho_tau(u) = u * (tau - 1[u < 0])`

Lower mean OOS pinball loss is better. The score is computed on matched OOS origins.

Also report, without substituting them for the primary score:
- empirical VaR exceedance frequency;
- exceedance count and temporal clustering;
- average exceedance magnitude;
- forecast coverage and model failure/insufficiency rates.

A model that produces an excessively conservative VaR may have fewer breaches, but its overprediction is penalized by pinball loss.

## 4. Secondary VaR/ES score

For models with finite ES forecasts, use the FZ0 joint VaR/ES score on positive losses:

`S_FZ0(v,e;L) = 1[L>v]*(L-v)/(alpha*e) + v/e + log(e) - 1`

where `alpha=0.05`, `v` is VaR and `e` is ES. Lower is better.

- EWMA-Gaussian, Gaussian GARCH, Student-t GARCH and POT-GPD participate when ES is finite and valid.
- QR does not estimate ES and is excluded from FZ0; its ES field remains `NOT_ESTIMATED_BY_QR`.
- POT with `xi >= 1` has no finite ES; its VaR remains eligible for the primary pinball comparison, while ES is marked unavailable.
- FZ0 is secondary and cannot rescue a challenger that fails the primary VaR criteria.

## 5. Registered challenger comparisons and multiplicity

Three challengers:
1. Student-t GARCH;
2. Quantile Regression;
3. POT-GPD.

Each challenger is compared against both baselines:
- EWMA-Gaussian;
- Gaussian GARCH.

For 10 instruments × 2 horizons, this creates a fixed confirmatory family of **120 paired comparisons**:

`3 challengers × 2 baselines × 10 instruments × 2 horizons = 120`

For each comparison, relative pinball improvement is:

`(Score_baseline - Score_challenger) / Score_baseline`

Positive values favor the challenger.

Apply Holm FWER correction at 5% across all 120 registered comparisons. The family does not shrink when a comparison is insufficient; an untestable comparison receives adjusted p=1 for family accounting.

## 6. Dependence-aware inference

Use paired moving-block bootstrap on the OOS loss-difference series:

- block length: 40 calendar days;
- replications: 9,999;
- seed: 29;
- no circular wrap between the end and beginning of the OOS sample;
- resample the same time blocks for the paired baseline/challenger observations;
- calculate confidence intervals and one-sided empirical p-values for the pinball-loss improvement.

At least 30 non-overlapping 40-calendar-day OOS blocks must be available for an inferential verdict. These blocks are a minimum temporal-support condition, not a claim that blocks are statistically independent. The bootstrap is used to account for serial dependence; it does not make the underlying market process stationary.

If the bootstrap statistic cannot be estimated under the frozen rules, the comparison is `INSUFFICIENT`. No post-hoc block-length search is allowed.

## 7. Practical-effect and model verdict rules

A challenger for one instrument × horizon receives `SURVIVED` only if **all** conditions hold against **both** baselines:

1. OOS pinball loss is lower.
2. Relative improvement is at least 1% against each baseline.
3. The paired bootstrap confidence interval supports positive improvement against each baseline.
4. Holm-adjusted one-sided p-value is below 0.05 in both comparisons.
5. The challenger passes the VaR underestimation calibration gate in §8.
6. Coverage, temporal-support and numerical-validity requirements are met.

`KILLED`: data and forecast support are sufficient, but one or more required survival conditions fail.

`INSUFFICIENT`: insufficient OOS coverage, temporal support, tail support, numerical validity or an unestimable inference statistic prevents a scientific verdict.

The verdict is local to instrument × horizon × model. No averaging across instruments may hide local failures. A survivor is an OOS marginal-tail forecasting result only, not proof of economic value or Selector utility.

## 8. VaR underestimation calibration

For each challenger × instrument × horizon, calculate the empirical frequency of realized losses exceeding forecast VaR. The nominal rate is 5%.

The danger-side calibration failure is systematic underestimation of tail risk: breach frequency materially above 5%.

- Estimate a dependence-aware interval for the breach frequency using the same 40-calendar-day moving-block framework.
- Use a one-sided test for breach frequency above 5%.
- Apply Holm FWER 5% across the fixed family of 60 challenger calibration checks (3 × 10 × 2).
- A statistically confirmed excess breach rate after correction fails the calibration gate.
- Excessively conservative forecasts are not automatically killed by calibration; their cost is captured by pinball loss.

## 9. Tail-support and coverage gates

The C4.3 numerical fit guards are retained as **optimizer/estimator execution minima only**:
- QR: at least 100 complete training rows.
- POT: at least 60 finite training losses and at least 30 training threshold exceedances.

These counts do not represent independent episodes, do not establish inferential sufficiency and are not OOS pass criteria.

For an OOS model verdict:
- at least 80% of otherwise admissible OOS origins must have valid forecasts for the model;
- at least 30 realized VaR exceedances must be observed in the evaluated OOS series;
- at least 30 non-overlapping 40-calendar-day temporal blocks must be available;
- for a POT-specific `SURVIVED` verdict, at least 20 distinct OOS VaR-exceedance clusters must be observed.

Exceedance clusters are formed chronologically. Two exceedances belong to the same cluster when fewer than H subsequent usable observations without an exceedance separate them; H is the evaluated horizon (5 or 20). Cluster counts are reported for every model and horizon. Overlapping H5/H20 outcomes are not treated as independent events.

If these support requirements are not met, report `INSUFFICIENT`; do not lower thresholds after inspecting OOS results.

## 10. GARCH Monte Carlo contract — fixed before any run

The simulation path count is fixed at **500,000 paths per origin** for both Gaussian GARCH and Student-t GARCH.

- Exactly 20 batches of 25,000 paths.
- Common simulated paths produce H5 and H20 cumulative returns.
- Deterministic per-origin seed derived from the fixed base seed 29, instrument ID and decision date, following the existing C4 seed contract.
- No adaptive increase, no retry with a larger path count, and no selective rerun of difficult origins.
- 100,000 paths and 1,000,000 paths are not permitted alternatives in this experiment.
- Batch dispersion is a numerical Monte Carlo error diagnostic, not a statistical confidence interval for the true VaR/ES.
- Target numerical tolerances: VaR Monte Carlo SE no greater than 1% of the origin's forecast EWMA H-horizon scale; ES Monte Carlo SE no greater than 2% of that scale.
- If the fixed 500,000-path estimate fails either applicable tolerance or yields an unstable/non-finite batch diagnostic, the relevant forecast is marked `INSUFFICIENT_MC_PRECISION`. It is not rerun with more paths.

The 500,000-path count is an owner-approved compute contract, not a mathematical guarantee of precision for every conditional GARCH path distribution. The realized batch diagnostic determines whether a specific forecast meets the fixed tolerance. No OOS result may be used to change the path count or tolerances.

## 11. Pre-run readiness checks

Before the OOS experiment is launched, perform only deterministic implementation/readiness checks that do not inspect OOS model performance:

1. Verify the runner uses exactly 500,000 paths / 20 batches / 25,000 per batch for both GARCH families.
2. Verify deterministic origin seeds and common H5/H20 paths.
3. Verify batch Monte Carlo SE calculation and the fixed precision-failure status.
4. Verify the 120-comparison and 60-calibration family registries are complete and stable.
5. Verify paired moving-block resampling, 40-calendar-day blocks, no circular wrap, seed 29 and 9,999 replications.
6. Verify Holm correction retains insufficient comparisons in the registered family.
7. Verify VaR/ES sign conventions, pinball and FZ0 score implementations on synthetic data.
8. Verify OOS coverage, exceedance, cluster and status accounting.
9. Verify all C4.3 test suites remain passing after any integration changes.

These are implementation checks, not permission to inspect OOS performance and tune the protocol.

## 12. Execution boundary and next step

**Authorized:** implement the C4.4 runner, scoring, bootstrap, calibration, support gates and report assembly strictly under this frozen protocol.

**Not yet performed:** no C4.4 OOS run, no real-data model comparison, no statistical verdict, no Selector promotion.

After implementation, user-run tests and review of the frozen runner are required before the separate OOS execution command is issued. Any change to this protocol requires explicit owner approval and a new versioned design; no silent post-hoc adjustment is permitted.
