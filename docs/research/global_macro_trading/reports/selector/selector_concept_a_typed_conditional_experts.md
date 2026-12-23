# Selector Concept A: Typed Conditional Expert Architecture

**Status:** independent architecture proposal; not approved implementation  
**Scope:** Global Macro Tool Selector only. This document does not specify Sizing & Portfolio or broker execution.

## 1. Design objective

The Selector evaluates the usefulness and compatibility of heterogeneous H-module outputs for a specific instrument, horizon and decision timestamp. It is not a voting system and must not collapse every input into a universal BUY/SELL score.

The current retained research outputs have different statistical meanings:

| Family | Current source | Meaning | Selector role |
|---|---|---|---|
| Alpha / Relative strength | H1 pooled inter-class RS20, H20 | Relative ranking / relative strength | Alpha evidence |
| Alpha / Relative strength | H1 rates_fx RS20, H20 | Relative ranking within rates/FX | Alpha evidence |
| State | H3-A | Probability of elevated future realized-volatility proxy relative to trailing comparable volatility | Context / conditional applicability |
| Risk | H3-B EWMA(0.94) | Continuous volatility estimate | Risk state |
| Risk | C4 EWMA-Gaussian | Marginal VaR reference/candidate based on H3-B EWMA | Risk estimate; not independent confirmation |
| Dependence | P5 | NASDAQ100–S&P500 rolling-correlation persistence | Dependence context, not directional alpha |
| State candidates | Four EDA-States local survivors | Instrument- and horizon-specific state candidates | Research-only until separately admitted |

The four EDA local survivors are not automatically working Selector inputs. Their current status is research candidates only. H3-A is not a directional forecast. P5 is not alpha. C4 and H3-B are not independent sources.

## 2. Architecture

### 2.1 Typed Evidence Layer

Validates each module output before modelling:
- point-in-time availability and decision-time eligibility;
- instrument, horizon and timestamp compatibility;
- module and contract version;
- output type and semantic unit;
- missingness, validity and module-specific quality diagnostics;
- admission status and applicability.

Invalid, late or inadmissible records are not silently imputed into the decision layer. They are marked unavailable with a reason.

### 2.2 Semantic routing

Routes inputs into four non-interchangeable channels:

1. **Alpha:** relative or directional predictive information.
2. **State:** market or instrument state probabilities and descriptors.
3. **Risk:** volatility, quantiles and tail-risk estimates.
4. **Dependence:** cross-source or cross-instrument dependence.

State, Risk and Dependence may change the applicability or reliability of Alpha evidence. They do not become directional votes merely because the downstream interface wants one number.

### 2.3 Specialist experts

**Alpha Expert — regularized conditional forecast combination**

Primary estimators: Ridge and Elastic Net. Inputs are admissible alpha forecasts, with a restricted set of interactions with State context. Weights are regularized and may be shrunk toward equal weights. Output is a relative forecast / ranking and source contributions, not an invented absolute direction.

**State Expert — probabilistic state-conditioned gating**

Primary baseline: multinomial logistic regression over available state descriptors/probabilities. Challengers: Markov-switching or HMM-based temporal state models, and a mixture-of-experts gating network. The gating model uses probability distributions rather than hard labels where possible. New latent-state models must demonstrate incremental information beyond H3-A and any separately admitted state source.

**Risk Expert — typed conditional risk estimation**

H3-B provides the continuous volatility reference. C4 provides an EWMA-Gaussian marginal VaR estimate derived from that EWMA input. Risk outputs retain their own units, horizon and uncertainty. Quantile forecasts are evaluated with quantile loss and coverage diagnostics, not alpha loss.

**Dependence Expert — redundancy and dependence diagnostics**

Primary estimators: OOS residual correlation and regularized covariance / correlation estimates. Forecast-encompassing tests and leave-one-source-out comparisons determine whether correlated sources carry unique information. Correlation alone is not grounds for deletion; low correlation alone is not evidence of usefulness.

### 2.4 Conditional Utility Engine

For source j, estimate its incremental contribution against a matched baseline:

\[
\Delta U_j = L(\mathcal{M}_{-j}) - L(\mathcal{M}_{all})
\]

where losses are computed on the same eligible OOS observations and under the relevant task-specific scoring rule. Conditional utility is evaluated against pre-specified context variables, not hindsight-defined regimes.

The engine distinguishes:
- standalone predictive value;
- conditional predictive value;
- incremental value after other admitted sources;
- stability across chronological windows;
- uncertainty of the estimated contribution.

### 2.5 Decision and abstention engine

Permitted source-level decisions:
- **ADMIT:** evidence supports incremental usefulness for the specified task/context.
- **DOWNWEIGHT:** some usefulness is supported, but uncertainty, instability or redundancy limits its contribution.
- **REJECT:** no sufficient incremental value under the registered admission criteria.
- **ABSTAIN:** insufficient evidence, invalid context, unavailable inputs or out-of-domain conditions.

Abstention is an explicit valid output, not a software failure.

## 3. Mathematical separation of tasks

Alpha combination is estimated only against an alpha-appropriate target and loss. State probabilities are assessed with proper classification/probability scores and calibration. Risk quantiles use quantile scoring and coverage diagnostics. Dependence is assessed through dependence diagnostics and incremental-information tests.

A generic conditional alpha combination may be written:

\[
y_{i,t+h}=\alpha_i+\sum_j \beta_{j,i,t} f_{j,i,t}+\epsilon_{i,t+h},
\qquad \beta_{j,i,t}=g_j(z_t)
\]

where all forecasts and context variables must be available at decision time t. The initial g functions should be restricted and regularized; flexible nonlinear gating is a challenger, not the default.

## 4. Input contract

Each H-module record must provide:

| Field | Requirement |
|---|---|
| module_id | Stable hypothesis identifier |
| module_version | Exact producing version |
| instrument | Canonical instrument identifier |
| horizon | Forecast / target horizon |
| as_of | Timestamp represented by the estimate |
| available_at | Earliest timestamp the output was available to Selector |
| output_type | Alpha, State, Risk or Dependence |
| estimate | Typed value or structured estimate |
| unit / scale | Explicit semantic unit and scale |
| uncertainty | Optional uncertainty object, with type identified |
| quality | Module-specific diagnostics; never an opaque universal score |
| validity | Valid / invalid plus reason |
| admission_status | Research / Candidate / Admitted / Rejected |
| provenance | Input snapshot / run identifier and lineage |

as_of and available_at are distinct. Eligibility is determined by available_at <= decision_timestamp, together with the relevant target and horizon rules.

## 5. Output contract

Selector emits one structured record per instrument × horizon × decision timestamp:

| Field | Meaning |
|---|---|
| decision_timestamp | Timestamp of the Selector decision |
| instrument, horizon | Decision scope |
| alpha_estimate | Relative or directional estimate, only if supported by input type |
| state_distribution | State probabilities / descriptors, if available |
| risk_estimate | Typed risk estimate with unit and horizon |
| dependence_structure | Relevant dependence diagnostics |
| source_contributions | Task-specific incremental contribution estimates |
| source_weights | Weights only within a named task/model; never universal influence weights |
| source_decisions | Admit / Downweight / Reject / Abstain per source |
| confidence / uncertainty | Typed uncertainty of the relevant output |
| explanation | Machine-readable reasons and diagnostics |
| model_version | Selector version |
| input_lineage | Exact input record identifiers and versions |

No downstream consumer may interpret Alpha weights as portfolio weights. Selector does not produce final portfolio allocation.

## 6. Model candidates and hierarchy

| Component | Primary baseline | Challenger(s) |
|---|---|---|
| Alpha combination | Equal weights; Ridge | Elastic Net; shrinkage combination |
| State gating | Multinomial Logistic Regression | Markov switching / HMM; Mixture of Experts |
| Risk | H3-B EWMA; C4 EWMA-Gaussian | Alternative risk models only through separately registered research |
| Dependence | OOS residual correlation; shrinkage covariance | Forecast encompassing; conditional dependence models |
| Dynamic model weighting | Static regularized weights | Dynamic Model Averaging; switching regression |
| Decision | Transparent thresholds / abstention | Calibrated probabilistic admission model |

Transformers, LSTMs, reinforcement learning and a single end-to-end network are not baseline candidates. They require a separate justification and a demonstrated need.

## 7. Test order

1. **Contract and PIT audit:** schema, lineage, timestamps, horizon alignment, missingness and admission status.
2. **Individual module evaluation:** task-specific OOS metrics and calibration.
3. **Static combination baselines:** standalone sources, equal weights, Ridge, Elastic Net and shrinkage-to-equal.
4. **Conditional predictive ability:** test whether relative performance varies with information available at decision time.
5. **Incremental information / redundancy:** leave-one-source-out, leave-one-family-out, encompassing, OOS residual dependence.
6. **Dynamic weighting challengers:** DMA, switching regression and gating networks only if static models leave a demonstrable conditional pattern.
7. **Robustness:** nested chronological walk-forward, matched periods, ablations, calibration, regime stability, missing-input behaviour and abstention.
8. **Admission gate:** compare against standalone, equal-weight, static-weight and historical-quality baselines on untouched OOS evaluation.

All meta-model training uses only chronologically generated OOS predictions from H-modules. No in-sample fitted predictions may enter meta-training. Preprocessing, feature selection, calibration and hyperparameter selection are fitted inside each training fold.

## 8. Architectural principles

- Preserve semantic type throughout the pipeline.
- Treat dependence as dependence, not directional confirmation.
- Treat state as context, not alpha.
- Treat VaR and volatility as risk, not alpha.
- Do not infer absolute direction from relative strength.
- Do not admit research candidates automatically.
- Prefer regularized, interpretable baselines under limited effective sample size.
- Require demonstrated incremental value before adding complexity.
- Allow abstention when evidence is inadequate.

## 9. Status

This is an independent proposed Selector concept for comparison with the scientific-literature concept, the Qwen concept and the owner's independently authored concept. It is not an implementation specification or an approved final architecture.
