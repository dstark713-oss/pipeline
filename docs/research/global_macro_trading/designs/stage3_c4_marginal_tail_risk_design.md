# Stage 3 / C4 — Marginal Tail Risk design

**Status:** scope and target approved by owner; model specifications are proposed by Research Agent and await owner approval. No implementation or experiment is authorized by this document until the model-spec review is complete.  
**Date:** 2026-12-16  
**Layer:** Tail Risk Layer → Marginal Tail Risk  
**Supersedes:** the original C4 jump/drift formulation as the active Stage 3 task. The original hypothesis is retained in the journal as historical motivation, not as the current estimand.

## 1. Executive definition

C4 is refactored from a descriptive/two-part jump-drift study into a predictive risk-model experiment:

> Can information available at decision time improve the out-of-sample forecast of an instrument's conditional left tail, measured by H5/H20 lower-tail VaR, with ES as a secondary severity measure, beyond existing volatility/distribution baselines?

The model must forecast a future loss quantile, not merely describe kurtosis, skewness, exceedance counts, or historical clusters. Descriptive tail statistics are diagnostics and feasibility controls, not the research deliverable.

Primary output per instrument and horizon:
- conditional 5% lower return quantile, VaR(5%);
- forecast probability calibration at the 5% tail;
- uncertainty and model status.

Secondary output:
- ES(5%), expected return conditional on being at or below VaR(5%), where the model supports a finite and estimable ES.

This is a risk forecast, not directional alpha, a portfolio strategy, or a ready-to-integrate Risk Manager module. Integration requires a later interface and utility review.

## 2. Why C4 and C5 were refactored

### C4: from jump/drift decomposition to conditional marginal tail risk

The original C4 proposed modelling small movements and rare large events separately for RGBI, CNY/RUB and IMOEX, with VIX, DXY, S&P500 and Brent as possible triggers.

The original formulation had three architectural weaknesses:

1. It described a phenomenon without a sufficiently clear downstream model target. Estimating kurtosis, skewness, event frequency and clusters would extend EDA but would not itself create a forecast or change a risk decision.
2. The external triggers had weakly specified economic transmission channels. Stage 2 subsequently killed several tested cross-market transmission hypotheses, including US rates → selected markets, cross-market volatility transmission, oil-shock branches and the P4 residual-to-RGBI specification. These results do not prove that no cross-market tail relation exists, but they make a generic VIX/DXY/S&P500/Brent trigger set unjustified.
3. The original event target was exposed to a very small number of independent episodes. For RGBI, the old EDA estimate of roughly 1.3% observations above a global 3σ threshold was concentrated heavily in one 2022 episode. That descriptive global-standard-deviation count is not an ex-ante volatility-normalized event count and cannot be reused as a model-power result.

The refactor preserves the meaningful risk question but changes the estimand: forecast the conditional left tail of each asset's future return distribution. The model may use the asset's own past only in the first cycle. No external trigger is included.

### C5: deferred, not killed

The original C5 combined joint extremes, tail dependence and “contagion”. It lacked a sufficiently narrow economic mechanism and a demonstrable forecast target that would add information beyond individual marginal tail forecasts and existing dependence measures.

Stage 2 also reduced the prior plausibility of a broad, generic cross-market transmission network. P5's NASDAQ100/S&P500 survivor is an ordinary rolling-correlation persistence result; it is not evidence of incremental joint-tail predictability. Conversely, P5's five killed pairs do not directly falsify a future joint-tail model.

C5 is therefore **deferred without a scientific verdict**. No pair map, copula, joint-tail experiment, simulation or compute budget is approved. A future C5 proposal must identify a specific economic channel, a target decision that changes, and incremental OOS information beyond marginal tail forecasts. The Tail Risk Layer remains an architectural concept with two possible modules; only Marginal Tail Risk is active.

## 3. Universe

All ten tradable research instruments are in scope. No instrument is excluded by design.

| Display name | Canonical instrument ID |
|---|---|
| IMOEX | `IMOEX` |
| BTC | `BTCUSDT_SPOT` |
| ETH | `ETHUSDT_SPOT` |
| NASDAQ100 | `NASDAQ100_INDEX` |
| S&P500 | `SP500_INDEX` |
| Copper | `COPPER_FUT_YAHOO` |
| Brent | `BRENT_FUT_YAHOO` |
| Gold | `GOLD_FUT_YAHOO` |
| RGBI | `RGBI` |
| CNY/RUB | `CNYRUB_TOM` |

Five context markers and volume-only proxies are not target instruments and are not included as predictors in this first cycle.

The ten assets have heterogeneous price-formation mechanisms. Therefore:
- EWMA is applied separately to each instrument's own return sequence with the already established fixed decay;
- quantile and POT models are proposed separately per instrument and horizon;
- the existing pooled GARCH structure is retained only for direct comparability with H3-B; it is not assumed to be the final best architecture for every asset;
- all outputs and verdicts are reported per instrument and horizon; pooled averages cannot conceal an instrument-level failure.

Brent, Copper and Gold retain their existing vendor-continuous source caveats. Results must not be described as verified same-contract futures returns or executable futures P&L.

## 4. Targets and horizons

The decision convention remains 00:05 UTC. Features use only fully completed observations strictly before the decision date. The exact Stage 0 decision panel, continuity rules, freshness controls and target-end timestamps remain authoritative.

For asset i and decision date t, define the cumulative future log return over the next H usable observations:

`R_{i,t,H} = Σ_{h=1..H} r_{i,t+h}`

Primary horizons: **H5 and H20**.

Primary tail probability: **α = 0.05**.

Primary target:

`q_{0.05}(R_{i,t,H} | X_{i,t})`

VaR is reported as a lower return quantile (normally negative). If a positive loss convention is used in code, the sign transformation must be explicit and consistent.

Secondary target:

`ES_{0.05} = E[R_{i,t,H} | R_{i,t,H} ≤ q_{0.05}]`

ES must not be reported as a finite value when the fitted tail implies an infinite expectation or when the estimator is not statistically usable.

No H1/H60, event-direction target, jump classifier, conditional mean target or portfolio/PnL target is added.

## 5. Information set

First cycle uses own-asset history only. No VIX, DXY, S&P500, Brent or other cross-asset trigger is admitted as a predictor.

Candidate own-history information for model proposals:
- EWMA conditional variance and H-horizon scale;
- trailing realized variance at short and medium windows;
- downside realized variance / downside share of total realized variance;
- latest negative standardized return or recent downside shock.

All transformations are PIT. Scaling and model fitting are train-fold-only. No full-sample standardization, future information, forward-fill, synthetic observations or zero-return imputation.

The exact feature list for the Quantile Regression challenger is proposed in §7.3 and requires owner approval before implementation.

## 6. Reuse of existing volatility components

### 6.1 EWMA(0.94): reuse, do not rewrite

Existing implementation:
- `scripts/global_macro_research/volatility/h3b.py`
- function `_ewma_forecast`
- fixed `EWMA_LAMBDA = 0.94`.

The implementation applies the recursion separately to the latest continuous return segment of each instrument. It uses the existing pooled initial-variance convention and forecasts cumulative H-step variance as H times the next EWMA variance because the EWMA forecast is flat in expectation.

C4 should import/reuse this implementation or extract it without changing numerical semantics. Do not tune λ, fit asset-specific λ values, or create a second EWMA implementation. Add tests only for any adapter required by the C4 interface.

For the Gaussian EWMA VaR/ES baseline, use the same H-horizon scale:
`s_EWMA(t,H) = sqrt(H × h_EWMA(t+1))`.
Gaussian 5% VaR/ES are derived from this scale. This is a baseline distributional assumption, not a claim that returns are Gaussian.

### 6.2 Existing Gaussian GARCH(1,1): retain as benchmark

Existing implementation is in `scripts/global_macro_research/volatility/h3b.py`. It uses one pooled parameter set (`omega`, `alpha`, `beta`) and a common pooled initialization, while preserving separate instrument sequences in the likelihood/filter. Its current objective is Gaussian quasi-likelihood. This is the existing Gaussian GARCH benchmark; do not silently relabel it Student-t.

The current implementation and its runtime/failure statuses must be reused and audited before C4 changes. No change to its variance recursion is implied by the C4 design. The committed H3-B report records 144 unique pooled-GARCH fold fits, of which 19 failed optimization (13.2%). C4.0 must diagnose these failures before the Student-t challenger is approved for implementation; adding a heavier-tailed likelihood must not be used to conceal or bypass an unstable variance fit.

## 7. Proposed model specifications — owner approval required

The following model families are proposals, not approved implementation instructions yet. Their inclusion in this design document does not authorize coding. Owner approval is required for the exact specifications and any unresolved numerical choices.

### 7.1 Model A — EWMA-Gaussian baseline

- Reuse H3-B EWMA(0.94) without tuning.
- Assume Gaussian standardized innovations only for translating forecast scale into VaR/ES.
- Output H5/H20 VaR(5%) and ES(5%).
- Purpose: simple volatility-scaled distribution baseline.

This model is not expected to solve heavy tails. It establishes how much the tail-specific challengers add beyond a standard scale forecast.

### 7.2 Model B — Gaussian GARCH(1,1) baseline

- Reuse the current H3-B pooled Gaussian GARCH(1,1) variance fit.
- Translate its conditional variance path into H5/H20 return-distribution forecasts under Gaussian innovations.
- Preserve the existing pooled parameterization and separate asset sequences.
- Record optimizer failures as missing forecasts with explicit statuses; never silently replace them with EWMA values.

For multi-step VaR/ES, the proposed implementation is conditional path simulation using the fitted Gaussian GARCH recursion, rather than assuming that a sum of future GARCH returns is exactly Gaussian with variance equal to the sum of expected variances. This is more faithful to the conditional heteroskedastic process. Simulation size, variance-reduction method and Monte Carlo error gate must be frozen before implementation.

### 7.3 Model C — Student-t GARCH(1,1) challenger

Purpose: isolate whether a heavy-tailed innovation distribution improves conditional left-tail forecasts while retaining the existing GARCH variance dynamics.

Proposed specification:
- same GARCH(1,1) variance recursion as the current implementation;
- same pooled architecture and instrument-sequence separation as Gaussian H3-B;
- one shared `omega`, `alpha`, `beta`, common pooled initialization and one shared degrees-of-freedom parameter `nu`;
- standardized Student-t innovations with `nu > 2`, scaled to unit variance:
  `z = t_nu × sqrt((nu - 2) / nu)`;
- estimate `nu` jointly with variance parameters using the pooled Student-t log-likelihood; do not estimate `nu` from OOS data;
- use the same train windows, fold boundaries and asset weighting as the Gaussian GARCH benchmark;
- generate H5/H20 cumulative return distributions using conditional GARCH-t path simulation; derive VaR(5%) and ES(5%) from simulated paths.

This is a controlled distributional challenger, not a new GARCH architecture. A single shared `nu` is deliberately conservative and directly comparable to the existing pooled GARCH. If it fails, do not silently introduce per-asset `nu` or asset-specific GARCH parameters; that would be a new model family requiring a separate proposal.

Implementation safeguards:
- enforce `nu > 2` so innovation variance exists;
- report boundary estimates and optimizer convergence;
- use deterministic simulation streams and common random numbers where applicable;
- quantify Monte Carlo error around the 5% quantile and ES;
- keep numerical simulation error distinct from statistical uncertainty.

### 7.4 Model D — Conditional Quantile Regression challenger

Purpose: predict the H-horizon left quantile directly, without assuming a Gaussian or Student-t parametric tail.

Proposed specification:
- one model per instrument and horizon (20 model instances in total);
- target is the standardized H-horizon loss:
  `L_{i,t,H} = -R_{i,t,H} / s_EWMA(i,t,H)`;
- estimate the conditional 95th percentile of loss, equivalent to the lower 5th percentile of return;
- linear Quantile Regression, no cross-asset predictors and no pooled common slope assumption;
- proposed compact predictors: (1) log(RV5/RV20), (2) downside share of RV20, (3) latest negative return standardized by the current EWMA daily volatility;
- standardize predictors using training data only;
- no feature search, no rolling-window sweep and no hyperparameter tuning against OOS;
- transform the predicted standardized loss quantile back using the contemporaneous EWMA H-horizon scale.

Primary output is VaR(5%). Quantile Regression does not automatically produce a valid ES forecast. ES must not be fabricated by averaging arbitrary fitted quantiles. If ES is required from this model, a separately specified joint VaR/ES estimator is needed and must be approved as a distinct model extension.

### 7.5 Model E — Conditional EVT / Peaks Over Threshold (POT) challenger

POT is a tail-distribution estimator, not a neural/generative model. It models the distribution of observations beyond a high threshold and extrapolates farther into the tail.

Proposed direct H-horizon construction:
1. Use the same H5/H20 cumulative return target and EWMA scale as Model D.
2. Convert each training target to a standardized loss:
   `L = -R_H / s_EWMA,H`.
3. Within each training fold and separately for each asset/horizon, set threshold `u` to the 90th percentile of the training standardized-loss distribution. This makes the initial exceedance probability approximately 10%, allowing estimation of the 5% quantile within the fitted tail.
4. For exceedances `Y = L - u | L > u`, fit a Generalized Pareto Distribution (GPD) by maximum likelihood, estimating shape `xi` and scale `beta > 0`.
5. Let `p_u` be the empirical training exceedance probability. For `alpha = 0.05`, estimate the standardized loss quantile:
   - if `xi != 0`: `q_alpha = u + (beta/xi) × ((p_u/alpha)^xi - 1)`;
   - if `xi -> 0`: `q_alpha = u + beta × log(p_u/alpha)`.
6. Convert to return VaR: `VaR_0.05 = -s_EWMA,H × q_alpha`.
7. If `xi < 1`, the corresponding standardized loss ES is:
   `ES_loss = (q_alpha + beta - xi × u) / (1 - xi)`.
   Convert to return ES by multiplying by `-s_EWMA,H`. If `xi >= 1`, the theoretical ES is infinite and must be marked unavailable, not clipped.

Important dependence issue:
- H5/H20 rolling targets overlap by construction. Exceedances are therefore serially clustered and cannot be treated as independent observations for uncertainty or power.
- POT point estimation may use the full PIT training target panel to estimate the marginal tail, but inference must use a dependence-aware block bootstrap on decision dates.
- The feasibility gate must report raw exceedance counts, independent exceedance-cluster counts under a predeclared runs diagnostic, temporal concentration, threshold stability and bootstrap uncertainty.
- The runs diagnostic is a power/independence diagnostic; it must not silently replace the marginal target distribution with cluster maxima.
- If the effective number of tail episodes is inadequate, POT returns `INSUFFICIENT`. It must not be rescued by lowering the threshold after inspecting OOS performance.

Threshold sensitivity at 85%/95% may be shown as a predeclared diagnostic only; it cannot select a better threshold post hoc or rescue a failed 90% primary specification.

POT outputs VaR and, when `xi < 1` and numerically stable, ES. POT is not assumed to be superior merely because it is an EVT method.

## 8. Evaluation and inference

Primary VaR scoring:
- quantile / pinball loss at `tau=0.05`;
- empirical exceedance frequency versus the nominal 5%;
- unconditional and conditional coverage / exceedance-independence diagnostics;
- temporal calibration by OOS subperiod;
- paired OOS comparison on identical asset/date rows.

Secondary ES scoring:
- a proper joint VaR/ES scoring rule (Fissler–Ziegel family);
- ES calibration and tail severity diagnostics;
- no ES verdict when the estimator is theoretically undefined or the number of tail episodes is inadequate.

Walk-forward:
- monthly expanding training as primary;
- use the canonical decision panel and 00:05 UTC PIT convention;
- a training row is admissible only when its full H5/H20 target interval ends strictly before the forecast fold begins;
- matched OOS dates across models;
- overlapping H20 labels are not treated as independent;
- dependence-aware moving-block bootstrap by decision dates; proposed primary block length 40 calendar days, subject to explicit confirmation in the frozen implementation spec;
- all preprocessing and model estimation occur inside each fold.

Reporting:
- per instrument × horizon × model;
- macro-average across the ten instruments with equal instrument weight as secondary only;
- forecast coverage and missing-status accounting;
- optimizer and Monte Carlo diagnostics;
- confidence intervals and multiplicity-adjusted comparisons;
- vendor continuous-series caveats.

A model cannot pass on lower average loss alone. It must also have acceptable VaR calibration and no evidence that the result is driven by one isolated historical episode. The practical effect threshold / MDE and exact confirmatory comparison family must be frozen before the experiment, not selected after seeing OOS.

## 9. Feasibility gate before model implementation

The first executable stage is a bounded feasibility gate, not a descriptive EDA deliverable. For all ten assets and both horizons it must establish:

- valid target coverage and exact target-end dates;
- train/OOS row counts under the proposed monthly expanding geometry;
- PIT EWMA scale availability;
- empirical 5% and 10% tail counts in training periods;
- number and temporal concentration of independent tail episodes;
- overlap-induced dependence diagnostics;
- expected parameter uncertainty for per-asset Quantile Regression and POT;
- GARCH optimizer failure history from H3-B;
- expected Monte Carlo cost and quantile numerical error for Gaussian and Student-t GARCH;
- whether all ten instruments can support the same evaluation protocol.

The gate must not silently drop instruments. An instrument/horizon can be `INSUFFICIENT` while remaining in the report and universe.

No model is implemented if the gate shows that the available history cannot support its target with defensible uncertainty.

## 10. Stage plan

**C4.0 — Existing implementation audit and feasibility**
- inspect and test the EWMA adapter against the existing H3-B implementation;
- audit Gaussian GARCH parameter/forecast/status semantics and the recorded optimizer failure rate;
- build only the local data/target feasibility report for all ten assets × H5/H20;
- estimate tail episode counts, target overlap and expected POT/QR support;
- no model fitting beyond diagnostics, no OOS claims.

**C4.1 — Baseline adapters**
- reuse EWMA(0.94);
- reuse Gaussian GARCH(1,1);
- implement deterministic H5/H20 VaR/ES forecast adapters and tests;
- verify simulation numerical error before OOS.

**C4.2 — Student-t GARCH**
- implement the shared-`nu` Student-t likelihood and fit diagnostics;
- unit/synthetic tests for standardized t variance, likelihood, recursion and quantile/ES;
- compare Gaussian and Student-t paths on matched folds.

**C4.3 — Direct tail challengers**
- implement per-asset/horizon Quantile Regression;
- implement per-asset/horizon POT-GPD;
- tests for thresholding, GPD quantile/ES formulas, support constraints, `xi >= 1`, overlap-aware bootstrap and insufficient-data statuses.

**C4.4 — OOS experiment**
- monthly expanding WF, PIT/purge, matched predictions;
- VaR primary scoring/calibration; ES secondary scoring;
- multiplicity correction and temporal stability review;
- user-run local tests and experiment; assistant reviews committed reports and artifacts. No claim of execution until results are observed.

**C4.5 — Owner decision and integration contract**
- model-by-model and asset-by-asset SURVIVED/KILLED/INSUFFICIENT verdicts;
- determine whether any forecast is useful enough for a later Risk Manager interface;
- no portfolio sizing, MDD changes, Selector integration or automated execution in C4.

## 11. Explicit exclusions

- No VIX/DXY/S&P500/Brent triggers or any other external predictors in this cycle.
- No joint-tail dependence, copulas, contagion or pairwise tail maps (C5 deferred).
- No HMM, transformer, PPO or generative crisis synthesis.
- No jump classifier, Hawkes/self-exciting process, event-direction model or drift model in the current C4 target.
- No strategy, Sharpe/PnL, portfolio backtest, position sizing or MDD optimization.
- No automatic promotion to Tail Risk Layer production status.

## 12. Approval boundary

Owner-approved scope:
- all ten tradable instruments;
- H5/H20 cumulative future return targets;
- conditional 5% left VaR as primary and ES as secondary;
- own-asset history only; no external triggers;
- reuse existing EWMA(0.94);
- retain Gaussian GARCH as baseline and add a Student-t GARCH variation;
- no active C5 work.

Awaiting owner approval:
- exact Student-t GARCH pooled likelihood and shared-`nu` parameterization;
- Quantile Regression feature list and per-asset/horizon fitting;
- POT threshold, GPD estimation and overlap-aware inference details;
- GARCH path-simulation size / variance reduction;
- exact MDE, confirmatory family and final promotion criteria.

No code or experiment may begin until the pending model specification is approved. This document records the proposed design and approved scope; it is not a frozen implementation contract.
