# Selector Concept B: Scientific-Literature Synthesis

**Status:** independent scientific concept proposal; not approved implementation  
**Scope:** Global Macro Tool Selector. The purpose is to derive a concrete model architecture from published research, not to prescribe a generic development workflow.

## 1. Problem formulation

The Selector receives heterogeneous outputs from H-modules and must determine their conditional and incremental usefulness for a particular instrument, horizon and decision timestamp.

The inputs do not estimate the same object:

- H1 pooled inter-class RS20, H20 and H1 rates_fx RS20, H20 provide relative-strength evidence.
- H3-A estimates the probability that a future realized-volatility proxy exceeds a trailing comparable volatility reference. It is not directional.
- H3-B EWMA(0.94) is a continuous volatility estimator.
- C4 EWMA-Gaussian is a marginal VaR reference/candidate built using the H3-B EWMA estimate. It is not an independent confirmation.
- P5 describes persistence in NASDAQ100–S&P500 rolling dependence. It is not directional alpha.
- Four EDA-States cells are local research survivors only; they are not automatically admitted Selector inputs.

Therefore the Selector is not one regression over a flat feature vector and not a majority vote. It is a typed conditional forecast-combination and information-selection system.

## 2. Proposed architecture

### 2.1 Alpha Expert: regularized conditional forecast combination

**Primary model:** Ridge regression with shrinkage toward equal-weight combination.  
**Secondary baseline:** Elastic Net.  
**Challengers:** smooth-transition / switching regression, Dynamic Model Averaging (DMA), and a Mixture-of-Experts gating model.

For an alpha target y at instrument i and horizon h:

\[
y_{i,t+h}=\alpha_i+\sum_{j=1}^{K}\beta_{j,i,t} f_{j,i,t}+\varepsilon_{i,t+h}
\]

The conditional coefficients may depend on a restricted context vector z_t:

\[
\beta_{j,i,t}=g_j(z_t)
\]

At the initial stage, g_j should be a regularized linear function with a small, pre-registered set of interactions. Flexible gating is a challenger, not the default.

Why Ridge first:
- estimated forecast-combination weights can be noisy;
- correlated forecasts make unconstrained weights unstable;
- shrinkage reduces variance;
- equal weights provide a strong and transparent baseline.

The Alpha Expert must preserve the relative nature of RS20. It must not manufacture an absolute directional forecast where the source only provides relative strength.

### 2.2 State Expert: probabilistic state-conditioned gating

**Primary model:** multinomial logistic regression over available state descriptors and state probabilities.  
**Challengers:** Markov-switching regression and Hidden Markov Models for temporal state dynamics; a gating network only if nonlinear state interactions are supported by sufficient OOS evidence.

For state k:

\[
P(S_t=k\mid X_t)
\]

is passed as a probability distribution, not reduced to a hard label unless a downstream test specifically requires it.

The conditional usefulness of an alpha source can then be estimated as:

\[
U_j(k)=E[L_{baseline}-L_j\mid S_t=k]
\]

H3-A and any future admitted state module may inform context. The State Expert must establish incremental value beyond the state information already present. A second state model is not justified merely because it can produce another set of labels.

### 2.3 Risk Expert: task-specific risk estimation

**Primary working inputs:** H3-B EWMA(0.94) and C4 EWMA-Gaussian marginal VaR.

Risk is not combined with alpha through a universal scalar. Risk outputs retain units, horizon, uncertainty and lineage. Quantile outputs are evaluated using quantile loss and coverage diagnostics. Volatility estimates are evaluated with volatility-appropriate loss functions and calibration / comparative tests.

Because C4 is derived from H3-B EWMA, their shared information must be explicit in the dependency graph. They must not be counted as two independent confirmations.

### 2.4 Dependence Expert: forecast redundancy and unique information

**Primary methods:** out-of-sample residual dependence, regularized covariance estimates, forecast-encompassing tests and leave-one-source-out evaluation.

The key distinction is:
- forecast correlation is descriptive;
- residual dependence describes shared errors;
- forecast encompassing asks whether one forecast contains the useful information in another;
- incremental OOS loss asks whether a source improves the combined system.

No one statistic answers all four questions.

### 2.5 Conditional Utility and Decision Engine

For source j, define incremental utility on matched OOS observations:

\[
\Delta U_j=L(\mathcal{M}_{-j})-L(\mathcal{M}_{all})
\]

Positive values indicate that inclusion reduced the registered loss, subject to uncertainty and the exact loss definition.

Conditional predictive ability is assessed with context variables known at decision time. Source admission is not based on a single point estimate: uncertainty, stability, redundancy, applicability and sample support are considered.

Decision states:
- **ADMIT:** registered evidence supports incremental value for this task and context.
- **DOWNWEIGHT:** positive evidence exists but is limited by uncertainty, instability or redundancy.
- **REJECT:** the source fails registered incremental-value criteria.
- **ABSTAIN:** insufficient evidence, unavailable or invalid input, or unsupported context.

The decision engine preserves task semantics. Alpha, State, Risk and Dependence outputs remain separate typed fields.

## 3. Literature cards

The following works support distinct components of the architecture. Their findings motivate candidate methods; they do not prove that a method will win on this project's data.

### 3.1 Forecast combination and weight uncertainty

#### 1. Wang, Hyndman, Li & Kang (2023)
**“Forecast combinations: An over 50-year review.”**  
DOI: https://doi.org/10.1016/j.ijforecast.2022.11.005

- **Question:** What forecast-combination methods have been developed, and how do their assumptions differ?
- **Data / method:** Broad literature review covering more than five decades of forecast combination research.
- **Finding:** The field spans simple averages, estimated weights, time-varying combinations, nonlinear methods and probabilistic forecast aggregation. There is no universally best combination method.
- **Limitations:** A review does not establish a winner for a particular financial dataset or target.
- **Relevance:** Defines the candidate family and supports benchmarking simple, regularized, dynamic and nonlinear combinations rather than assuming a single preferred model.

#### 2. Claeskens, Magnus, Vasnev & Wang (2016)
**“The forecast combination puzzle: A simple theoretical explanation.”**  
DOI: https://doi.org/10.1016/j.ijforecast.2015.12.005

- **Question:** Why can estimated optimal combination weights underperform simple averages?
- **Data / method:** Theoretical analysis of forecast combination when weights themselves are estimated with uncertainty.
- **Finding:** Estimation noise in weights can increase the variance and risk of the combined forecast, helping explain why equal-weight combinations can be difficult to beat.
- **Limitations:** This is not a theorem that equal weights always dominate; the result depends on the forecast and estimation setting.
- **Relevance:** Strong justification for regularization, shrinkage and an equal-weight benchmark in Alpha Expert.

#### 3. Diebold & Pauly (1990)
**“The use of prior information in forecast combination.”**  
DOI: https://doi.org/10.1016/0169-2070(90)90028-A

- **Question:** Can prior information stabilize estimated combination weights?
- **Data / method:** Forecast-combination analysis using prior information to shrink estimated weights toward equal weights.
- **Finding:** Shrinkage provides a continuum between equal weights and unrestricted estimated weights; in the studied application, strong shrinkage was useful.
- **Limitations:** The empirical example does not identify a universal shrinkage intensity.
- **Relevance:** Include shrinkage-to-equal as an explicit Alpha Expert candidate and tune it only within chronological training folds.

#### 4. Blanc & Setzer (2016)
**“When to choose the simple average in forecast combination.”**  
DOI: https://doi.org/10.1016/j.jbusres.2016.05.013

- **Question:** Under what conditions can a simple average be preferable to estimated combination weights?
- **Data / method:** Analysis of the relationship between sample size, parameter instability and forecast-combination performance.
- **Finding:** Estimated weights can lose their advantage when data are limited or the underlying process changes; simple averages can be more robust.
- **Limitations:** The results are not a ready-made threshold rule for this project's module set.
- **Relevance:** The Selector must retain simple averaging as a serious baseline and justify added weight flexibility empirically.

### 3.2 Conditional predictive ability and changing regimes

#### 5. Giacomini & White (2006)
**“Tests of Conditional Predictive Ability.”**  
DOI: https://doi.org/10.1111/j.1468-0262.2006.00718.x

- **Question:** Can one test whether a forecast is better under particular observable conditions, rather than only on average?
- **Data / method:** Conditional predictive ability tests using loss differentials and instruments measurable at the forecast origin.
- **Finding:** Forecast comparisons can be conditioned on available information, allowing the researcher to test whether relative predictive performance varies with context.
- **Limitations:** The test does not itself construct an optimal gating model or guarantee that estimated conditional weights generalize.
- **Relevance:** This is a central methodological foundation for conditional usefulness. The Selector should ask when a source adds value, not only whether it has the best unconditional average score.

#### 6. Elliott (2005)
**“Optimal Forecast Combination Under Regime Switching.”**  
DOI: https://doi.org/10.1111/j.1468-2354.2005.00361.x

- **Question:** How should forecast combinations be formed when the data-generating process and useful weights vary across regimes?
- **Data / method:** Theoretical and empirical analysis of forecast combination under regime switching.
- **Finding:** Regime-dependent combinations can outperform fixed-weight combinations in settings where the regime structure is sufficiently informative.
- **Limitations:** Regime estimation can be wrong; the existence of regimes does not guarantee a benefit from switching weights.
- **Relevance:** Supports a State-conditioned Alpha Expert, while warning that state uncertainty must be propagated rather than ignored.

#### 7. Deutsch, Granger & Teräsvirta (1994)
**“The combination of forecasts using changing weights.”**  
DOI: https://doi.org/10.1016/0169-2070(94)90049-3

- **Question:** Can forecast weights change smoothly or switch as the process evolves?
- **Data / method:** Switching-regression and smooth-transition-regression approaches applied to forecast combinations.
- **Finding:** In the reported applications, changing-weight combinations reduced out-of-sample squared forecast error relative to constant linear combinations.
- **Limitations:** The applications do not establish that the same transition specification is appropriate for this project.
- **Relevance:** Smooth-transition and switching regression are suitable challengers after fixed and regularized combinations have been established.

#### 8. Raftery, Kárný & Ettler (2010)
**“Online Prediction Under Model Uncertainty via Dynamic Model Averaging: Application to a Cold Rolling Mill.”**  
DOI: https://doi.org/10.1198/TECH.2009.08104

- **Question:** How can model probabilities and coefficients adapt as the underlying process changes?
- **Data / method:** Dynamic Model Averaging, with state-space parameter evolution and time-varying model probabilities.
- **Finding:** DMA offers a principled online mechanism for adapting model weights and model inclusion probabilities.
- **Limitations:** Forgetting factors and transition assumptions require calibration; excessive adaptation can chase noise. The application is industrial rather than financial.
- **Relevance:** DMA is a later-stage candidate for dynamic Selector weights, not the initial baseline.

### 3.3 Redundancy, encompassing and risk forecasts

#### 9. Kışınbay (2007)
**“The Use of Encompassing Tests for Forecast Combinations.”**  
IMF Working Paper 07/264.  
Stable source: https://www.imf.org/external/pubs/ft/wp/2007/wp07264.pdf

- **Question:** How can one determine whether one forecast contains the useful information in another?
- **Data / method:** Forecast-encompassing tests and a forecast-combination procedure, illustrated with US macroeconomic forecasts.
- **Finding:** Encompassing tests can identify redundant forecasts and help select combinations with improved forecast performance in the studied application.
- **Limitations:** Encompassing tests do not capture every nonlinear dependency or replace OOS incremental evaluation.
- **Relevance:** Direct basis for the Dependence Expert. Correlation is not enough; the Selector must test whether a source contributes information beyond the others.

#### 10. Giacomini & Komunjer (2005)
**“Evaluation and Combination of Conditional Quantile Forecasts.”**  
DOI: https://doi.org/10.1198/073500105000000018

- **Question:** How should conditional quantile forecasts be evaluated and combined?
- **Data / method:** Conditional quantile forecast evaluation and encompassing methods.
- **Finding:** Quantile forecasts can be compared and combined using methods appropriate to conditional quantile targets.
- **Limitations:** These methods apply to quantile forecasts and should not be transferred unchanged to relative-strength forecasts or state classifications.
- **Relevance:** Supports a distinct Risk Expert contract for VaR / quantile estimates, with quantile-specific loss and calibration checks.

### 3.4 Mixture of Experts and probabilistic forecast aggregation

#### 11. Jacobs, Jordan, Nowlan & Hinton (1991)
**“Adaptive Mixtures of Local Experts.”**  
DOI: https://doi.org/10.1162/neco.1991.3.1.79

- **Question:** Can a complex task be divided among specialized experts, with a gating model assigning observations to them?
- **Data / method:** Adaptive mixture of local expert networks and a gating network.
- **Finding:** Specialized experts can learn different regions or subproblems while a gating mechanism determines their contribution.
- **Limitations:** The original work is not a financial Selector study and does not prove that neural gating is suitable for the current sample size.
- **Relevance:** Conceptual basis for specialist expert channels. In this project, the initial separation should be based on the semantic type of the input, not learned from scratch by a single neural network.

#### 12. Ranjan & Gneiting (2010)
**“Combining Probability Forecasts.”**  
DOI: https://doi.org/10.1111/j.1467-9868.2009.00726.x

- **Question:** Does combining calibrated probability forecasts preserve calibration?
- **Data / method:** Theoretical and empirical analysis of linear pools and beta-transformed linear opinion pools.
- **Finding:** A nontrivial linear pool of calibrated forecasts need not itself be calibrated; nonlinear recalibration can improve the aggregate.
- **Limitations:** The results concern probability forecasts, not arbitrary numerical predictions.
- **Relevance:** If the Selector aggregates H3-A or other probability outputs, the combined probability must be evaluated and calibrated separately.

#### 13. Gneiting & Ranjan (2013)
**“Combining Predictive Distributions.”**  
DOI: https://doi.org/10.1214/13-EJS823

- **Question:** How should full predictive distributions be combined rather than reducing each forecast to a point estimate?
- **Data / method:** Framework for linear and nonlinear pools of predictive distributions, including spread adjustment and beta-transformed pools.
- **Finding:** Distributional aggregation must account for calibration and dispersion; a pooled distribution is not automatically calibrated merely because its components are.
- **Limitations:** The method requires distributional forecasts or sufficient quantile information. A single point estimate cannot be turned into a reliable predictive distribution without additional assumptions.
- **Relevance:** Preserve distributional outputs if future H-modules provide them; do not discard uncertainty by prematurely compressing everything to a scalar.

## 4. Synthesis: architecture implied by the literature

The papers support the following concrete model hierarchy:

| Layer | Primary model | Research-supported alternatives | Purpose |
|---|---|---|---|
| Alpha Expert | Equal-weight baseline + Ridge with shrinkage | Elastic Net; smooth-transition regression; switching regression; DMA | Conditional combination of alpha forecasts |
| State Expert | Multinomial Logistic Regression over state probabilities / descriptors | Markov switching; HMM; gating network | Probabilistic context and conditional applicability |
| Risk Expert | Existing H3-B EWMA and C4 EWMA-Gaussian contracts | Separately registered risk challengers | Volatility and quantile risk, using risk-specific losses |
| Dependence Expert | OOS residual dependence + regularized covariance | Forecast encompassing; conditional dependence models | Redundancy and unique information |
| Probability aggregation | Calibrated probability pool | Beta-transformed pool | Preserve / assess calibration of state probabilities |
| Decision engine | Transparent admission rules with abstention | Calibrated probabilistic admission model | Admit, downweight, reject or abstain |

The main architectural conclusion is not “use Mixture of Experts everywhere.” It is to preserve specialized statistical tasks and use conditional combination only where outputs estimate a compatible target.

## 5. Model and data contracts

### 5.1 H-module input contract

| Field | Meaning |
|---|---|
| module_id | Stable hypothesis identifier |
| module_version | Exact producing version |
| instrument | Canonical instrument identifier |
| horizon | Forecast / target horizon |
| as_of | Timestamp represented by the estimate |
| available_at | Earliest time the result was available |
| output_type | Alpha / State / Risk / Dependence |
| estimate | Typed value, vector, probability or distribution |
| unit / scale | Explicit unit and semantic scale |
| uncertainty | Typed uncertainty object, if available |
| quality | Module-specific diagnostic fields |
| validity | Validity flag and reason |
| admission_status | Research / Candidate / Admitted / Rejected |
| provenance | Input snapshot and run lineage |

as_of and available_at are distinct. A record is eligible only if it was available by the Selector decision timestamp and satisfies the target/horizon alignment rules.

### 5.2 Selector output contract

One output record per instrument × horizon × decision timestamp:

| Field | Meaning |
|---|---|
| decision_timestamp | Time of decision |
| instrument, horizon | Scope |
| alpha_estimate | Relative or directional estimate, only when supported |
| state_distribution | State probabilities / descriptors |
| risk_estimate | Typed risk estimate, unit and horizon |
| dependence_structure | Relevant dependence diagnostics |
| source_contributions | Incremental utility estimates by task |
| source_weights | Weights within a named combination only |
| source_decisions | Admit / Downweight / Reject / Abstain per source |
| confidence / uncertainty | Typed uncertainty, not a generic confidence number |
| explanation | Machine-readable reasons |
| model_version | Selector version |
| input_lineage | Exact input IDs and versions |

Alpha weights are not portfolio weights. Selector does not produce final target allocations.

## 6. Test sequence derived from the methods

### T0. Contract, PIT and lineage validation
Validate schema, availability timestamps, horizon alignment, version lineage, missingness and admission status. Reject leakage before statistical testing.

### T1. Individual source evaluation
Evaluate each source using the scoring rule appropriate to its target:
- Alpha: relative-ranking / forecast loss appropriate to the exact RS target.
- State: proper probability scores, discrimination and calibration.
- Risk: volatility-appropriate loss, quantile loss and coverage diagnostics.
- Dependence: dependence diagnostics with explicit interpretation.

### T2. Combination baselines
Compare each source alone, equal weights, Ridge, Elastic Net and shrinkage toward equal weights. Use identical eligible OOS observations.

### T3. Conditional predictive ability
Apply the logic of Giacomini–White to test whether relative loss changes with pre-specified information available at forecast time. Avoid post-hoc regime definitions.

### T4. Incremental information and redundancy
Use leave-one-source-out and leave-one-family-out comparisons, forecast-encompassing tests, matched OOS loss differences and OOS residual dependence. Correlation is a diagnostic, not an admission criterion by itself.

### T5. Dynamic and nonlinear challengers
Only if T2–T4 reveal stable conditional patterns that static regularized models fail to capture, test switching regression, smooth-transition models, DMA and Mixture of Experts. Complexity must be justified by incremental OOS performance.

### T6. Robustness and calibration
Use nested chronological walk-forward evaluation, train-only preprocessing, matched periods, ablations, calibration checks, weight stability, missing-input tests and explicit abstention analysis. All hyperparameter selection and calibration occur inside training folds.

### T7. Admission decision
Compare the candidate Selector against:
- standalone H-module baselines;
- equal-weight combination;
- fixed / static regularized weights;
- historical-quality-only selection;
- ablated Selector variants.

Only chronologically generated OOS predictions from H-modules may be used for meta-model training. In-sample fitted predictions are prohibited.

## 7. What the literature does not justify

- It does not justify one universal neural network for Alpha, State, Risk and Dependence.
- It does not justify assuming dynamic weights are better than static weights.
- It does not justify treating correlated sources as independent confirmations.
- It does not justify treating H3-A, H3-B, C4 or P5 as directional forecasts.
- It does not justify automatically admitting the four EDA local survivors.
- It does not establish investment utility from statistical forecast improvement alone.
- It does not establish that any proposed Selector model will outperform on this project's data.

CAGR, MDD, Buy & Hold and portfolio-level performance metrics remain outside this pre-Selector hypothesis gate, consistent with the project's separation of research validation from downstream portfolio evaluation.

## 8. Final scientific position

The proposed scientific architecture is a **Typed Conditional Forecast-Combination System**:

1. regularized Alpha Expert with shrinkage as the initial combination model;
2. probabilistic State Expert for context-conditioned applicability;
3. separate Risk Expert with quantile-appropriate scoring and explicit H3-B/C4 dependency;
4. Dependence Expert using OOS residual structure and forecast encompassing;
5. conditional incremental-utility evaluation;
6. transparent decision and abstention layer;
7. DMA, switching regression and Mixture of Experts as challengers only after evidence of stable conditional structure.

The literature supports this model hierarchy as a defensible research design. It does not pre-judge empirical winners. The final architecture must be selected by chronological OOS evidence.

## 9. Bibliography and source links

1. Wang et al. (2023): https://doi.org/10.1016/j.ijforecast.2022.11.005
2. Claeskens et al. (2016): https://doi.org/10.1016/j.ijforecast.2015.12.005
3. Diebold & Pauly (1990): https://doi.org/10.1016/0169-2070(90)90028-A
4. Blanc & Setzer (2016): https://doi.org/10.1016/j.jbusres.2016.05.013
5. Giacomini & White (2006): https://doi.org/10.1111/j.1468-0262.2006.00718.x
6. Elliott (2005): https://doi.org/10.1111/j.1468-2354.2005.00361.x
7. Deutsch et al. (1994): https://doi.org/10.1016/0169-2070(94)90049-3
8. Raftery et al. (2010): https://doi.org/10.1198/TECH.2009.08104
9. Kışınbay (2007): https://www.imf.org/external/pubs/ft/wp/2007/wp07264.pdf
10. Giacomini & Komunjer (2005): https://doi.org/10.1198/073500105000000018
11. Jacobs et al. (1991): https://doi.org/10.1162/neco.1991.3.1.79
12. Ranjan & Gneiting (2010): https://doi.org/10.1111/j.1467-9868.2009.00726.x
13. Gneiting & Ranjan (2013): https://doi.org/10.1214/13-EJS823

## 10. Status

This is the scientific-literature concept for independent comparison with Concept A, the Qwen concept and the owner's independently authored concept. It is a research proposal, not an implementation approval. No Selector model is implemented or empirically admitted by this document.
