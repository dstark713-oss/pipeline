# Stage 3 / C4 — Marginal Tail Risk design

**Status:** FROZEN / OWNER APPROVED — scope, targets, five model specifications, POT threshold and PIT protocol approved 2026-12-16. C4.0–C4.3 implementation stages accepted after user-run PASS reports. C4.4 protocol, runner and OOS execution are complete; the user-run report is reviewed (2026-12-19). Formal protocol outcomes and the separate five-model architectural disposition are recorded in [CURRENT_STATE](../../../../llm_memory/research_agent/CURRENT_STATE.md) and [C4.4 OOS report](../reports/stage3_c4_4_oos_report.md). No C4.4 rerun is authorized by default. Owner's post-report admission decision: EWMA-Gaussian is the sole retained C4 VaR candidate; POT-GPD is KILLED for admission because matched VaR improvements are not statistically established (paired intervals cross zero; no Holm significance); Gaussian GARCH, Student-t GARCH and current QR are KILLED. This admission decision supersedes any implication that all five originally approved specifications remain active candidates.  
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

Approved own-history information:
- EWMA conditional variance and H-horizon scale;
- trailing realized variance at short and medium windows;
- downside realized variance / downside share of total realized variance;
- latest negative standardized return or recent downside shock.

All transformations are PIT. Scaling and model fitting are train-fold-only. No full-sample standardization, future information, forward-fill, synthetic observations or zero-return imputation.

The exact Quantile Regression feature definitions are fixed in §7.4 and are train-fold transformed only.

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

The current implementation and its runtime/failure statuses must be reused and audited before C4 changes. No change to its variance recursion is implied by the C4 design. The committed H3-B report records 144 unique pooled-GARCH fold fits, of which 19 failed optimization (13.2%). C4.0 must diagnose these failures before Student-t implementation; the approved Student-t challenger must not be used to conceal or bypass an unstable variance fit.

## 7. Approved model specifications

The five model specifications below are approved for staged implementation. Numerical implementation controls are now frozen in the C4.4 pre-experiment protocol using synthetic/analytical sizing and fixed numerical tolerances. They must not be tuned against OOS outcomes.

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

For multi-step VaR/ES, use conditional path simulation through the fitted GARCH recursion rather than assuming that the sum of future GARCH returns is exactly Gaussian. The original 500,000 pseudo-random path proposal is historical and was superseded for C4.4 by protocol v2: 40,960 randomized Sobol paths/origin (20 scrambled replicates × 2,048), seed 29, with the same VaR/ES precision gates. Protocol v3 changes only the Student-t inverse-CDF numerical implementation. No OOS-driven path-count or precision adjustment is allowed.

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
- fixed compact predictors: (1) `log(RV5 / RV20)`, (2) downside share of RV20, (3) latest negative return standardized by the current EWMA daily volatility;
- RV5/RV20 and downside share use only the preceding 5/20 usable returns, strictly before decision time; downside share is the sum of squared negative returns divided by total squared returns over the preceding 20 usable returns;
- the latest negative standardized return is `min(r_t, 0) / sqrt(h_t)`, where `h_t` is the causal EWMA daily variance available at decision time;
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

90th percentile is the sole approved primary threshold. No 85%/95% alternative-threshold sweep or threshold selection is permitted in this experiment.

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
- dependence-aware moving-block bootstrap by decision dates; block length and seed are frozen in the C4.0 pre-experiment note using training-only diagnostics, before any OOS comparison; the same resampled date blocks are used across compared models to preserve pairing;
- all preprocessing and model estimation occur inside each fold.

Reporting:
- per instrument × horizon × model;
- macro-average across the ten instruments with equal instrument weight as secondary only;
- forecast coverage and missing-status accounting;
- optimizer and Monte Carlo diagnostics;
- confidence intervals and multiplicity-adjusted comparisons;
- vendor continuous-series caveats.

A model cannot pass on lower average loss alone. It must also have acceptable VaR calibration and sufficient temporal/tail support. The practical-effect threshold (1%) and exact confirmatory comparison family (120 paired comparisons) are frozen in C4.4 and cannot be selected after seeing OOS.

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

The gate must not silently drop instruments. An instrument/horizon/model can be `INSUFFICIENT` while remaining in the report and universe. Feasibility is decided per model × instrument × horizon; insufficient POT support does not automatically block EWMA/GARCH/QR for that asset. Core data-panel or PIT defects block downstream implementation until resolved.

## 10. Stage plan

**C4.0 — Existing implementation audit and feasibility**
- inspect and test the EWMA adapter against the existing H3-B implementation;
- audit Gaussian GARCH parameter/forecast/status semantics and the recorded optimizer failure rate;
- build the local data/target feasibility report for all ten assets × H5/H20;
- calculate tail counts, independent exceedance episodes, temporal concentration, target overlap and per-model support;
- verify PIT scale construction and label-end purge rules;
- establish the simulation numerical-error budget for Gaussian/Student-t GARCH using synthetic/train-only diagnostics;
- retain the completed C4.0 feasibility report and implement the frozen C4.4 comparison family / practical-effect criterion;
- no OOS model claims.

**C4.1 — Baseline adapters**
- reuse EWMA(0.94);
- reuse Gaussian GARCH(1,1);
- implement deterministic H5/H20 VaR/ES forecast adapters and tests;
- verify fixed-path simulation numerical error and readiness checks before OOS.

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
- VaR: pinball loss and calibration; ES: one fixed Fissler–Ziegel joint VaR/ES score (lower is better), only for models with valid ES;
- multiplicity correction and temporal stability review under the pre-frozen comparison family;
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

## 12. Approval record and remaining pre-experiment freeze

Owner-approved model scope:
- all ten tradable instruments; H5/H20 cumulative future log-return targets;
- conditional lower 5% VaR as primary and ES as secondary;
- own-asset history only; no external triggers;
- reuse of existing EWMA(0.94) and pooled Gaussian GARCH(1,1);
- pooled Student-t GARCH(1,1) with shared nu>2;
- per-asset/horizon Quantile Regression with the three fixed own-history features in §7.4;
- per-asset/horizon POT-GPD with the train-only 90th-percentile threshold, empirical exceedance probability, and dependence-aware date-block bootstrap;
- conditional path simulation for multi-step Gaussian and Student-t GARCH forecasts;
- C5 remains deferred without a scientific verdict.

The model specifications and staged implementation were approved by the owner on 2026-12-16. C4.0 Data Gate was user-run and reported PASS. C4.1 EWMA-Gaussian and Gaussian GARCH adapters are committed and accepted after user-reported focused tests passed. C4.2 pooled Student-t GARCH is committed and accepted after user-reported focused tests passed on 2026-12-17. C4.3 QR/POT-GPD adapters, the max-five-worker execution engine and the single canonical C4 module assembler are committed; the user reported focused tests PASS on 2026-12-17.

C4.4 protocol is frozen and owner-approved in [stage3_c4_4_frozen_oos_protocol_v2.md](stage3_c4_4_frozen_oos_protocol_v2.md), with the Student-t numerical implementation revision in [v3](stage3_c4_4_frozen_oos_protocol_v3.md). The runner is committed in [stage3_c4_4_implementation.md](../reports/stage3_c4_4_implementation.md). The user-run OOS execution is complete; see [the report](../reports/stage3_c4_4_oos_report.md). This paragraph supersedes the earlier pre-execution gate description above.

## 12. Point-in-time parameter provenance and look-ahead controls

Every forecast is generated at the canonical decision timestamp (00:05 UTC) using only information available at that timestamp. For every training row with origin date t:

- the H5/H20 target is formed only from the canonical forward-target panel and retains its exact target-end timestamp;
- the EWMA scale s_EWMA(t,H) is computed causally from returns available at t, before the future target interval begins;
- the standardized training loss L(t,H) = -R(t,H) / s_EWMA(t,H) uses that origin-specific, already-known scale;
- a training row is eligible for a fold only if its full target interval has ended strictly before the fold's first forecast decision timestamp;
- no label whose target interval overlaps the forecast fold is admitted to training.

For each POT asset × horizon × expanding fold, and only after the admissible training rows are selected:

1. calculate u as the empirical 90th percentile of that fold's training standardized losses;
2. calculate p_u = count(L > u) / N_train from that same training sample (do not hard-code it to 0.10);
3. fit GPD maximum likelihood to the training exceedances only, estimating xi and beta;
4. compute VaR/ES from those fold-specific estimates and the contemporaneous causal EWMA scale.

The threshold, exceedance probability and GPD parameters are re-estimated at each expanding fold. No full-sample threshold, parameter, scale, predictor normalization or diagnostic result may flow into a forecast. The 90th-percentile rule is fixed ex ante; the numerical value of the threshold is train-estimated.

Dependence-aware uncertainty must preserve the chronology of decision dates. The POT bootstrap resamples date blocks and repeats the complete estimation pipeline inside each bootstrap replicate (including threshold and GPD refit); it must not bootstrap a fixed set of already-estimated exceedances as if they were independent. OOS score comparisons use paired date-block resampling with the same blocks for all models.

A GPD fit is unusable if it violates support constraints, fails convergence, has non-finite parameters/forecasts, or produces an undefined ES where ES is being evaluated. Such cases receive explicit failure/INSUFFICIENT statuses; no clipping, silent fallback or threshold substitution is allowed.

## 13. Implementation authorization and phase gates

The owner has approved the model specifications and staged implementation. This authorizes implementation work, not automatic promotion of any model.

- C4.0 is complete and owner-reviewed via the user-run PASS report. It may identify model × instrument × horizon cells as INSUFFICIENT; it may not alter the approved universe or substitute new features/models.
- C4.1 EWMA-Gaussian and Gaussian GARCH adapters are committed; user-run synthetic tests passed.
- C4.2 pooled Student-t GARCH and synthetic tests are committed; user-run focused tests passed.
- C4.3 linear Quantile Regression and POT-GPD adapters are committed. QR uses train-only feature standardization and direct pinball-loss LP estimation; POT estimates the 90th-percentile threshold, exceedance probability and GPD parameters from each fold's admissible training rows only. Numerical guards (100 QR rows; 30 POT exceedances / 60 total rows) are frozen as estimator execution minima only, not independent-event thresholds or OOS inferential pass criteria.
- C4 module architecture is committed: ten instrument tasks, maximum five worker processes, one pooled Gaussian and one pooled Student-t fit per fold, one canonical ten-instrument module contract, explicit partial/failure statuses and no Selector promotion.
- C4.3 focused synthetic tests are committed; the user reported PASS on 2026-12-17. This accepts the implementation stage but does not establish real-data forecast quality.
- C4.4 comparison and inference protocol is frozen in [stage3_c4_4_frozen_oos_protocol.md](stage3_c4_4_frozen_oos_protocol.md): 120 paired comparisons, 1% minimum improvement, paired 40-calendar-day moving-block bootstrap (9,999, seed 29), Holm FWER 5%, separate 60-check VaR underestimation calibration family, explicit coverage/tail-support gates, and fixed randomized Sobol GARCH Monte Carlo of 40,960 paths per origin (20 × 2,048), with no adaptive increase or rerun; Student-t inverse-CDF implementation is versioned in protocol v3.
- Each subsequent implementation phase must add unit/synthetic tests and a local run command. User-run execution is distinct from code committed by the agent.
- C4.4 runner, scoring, bootstrap, calibration and support gates are committed. The runner rechecks current C4.0 Data Gate PASS and defaults to readiness-only mode; full OOS required the explicit --execute-oos flag. The user has completed that OOS execution and the report has been reviewed. Do not rerun by default; the formal result and model-level architectural disposition are in CURRENT_STATE.
- Any change to target, feature set, threshold, model family, asset universe, or fold geometry requires explicit owner approval before implementation.
- No portfolio sizing, Selector admission, Risk Manager production integration or automated execution is authorized by C4 survival alone.
