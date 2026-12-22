# C9 — Factor / Residual Decomposition

**Status:** DRAFT_FOR_OWNER_REVIEW  
**Concept:** owner-approved 2026-12-23  
**Implementation/OOS:** not authorized  
**Stage:** Global Macro C9

## 1. Research question and scope

C9 tests whether target returns can be decomposed into a common-factor contribution and a residual contribution, and whether the two newly derived components contain distinct, stable information about their own future accumulated direction.

Initial targets:
- NASDAQ100
- BTC

Initial common-factor candidates:
- S&P 500
- DXY
- US10Y
- US13W

Four separate streams:
1. NASDAQ100 FACTOR
2. NASDAQ100 RESIDUAL
3. BTC FACTOR
4. BTC RESIDUAL

S&P 500 is a factor input, not a third target. Relative Strength is not the decomposition mechanism and must not be used to select between NASDAQ100 and BTC.

The downstream motivation is to test whether common and asset-specific dynamics offer distinct information that could eventually alter the assessment of NASDAQ100 or BTC in a future Selector. C9 does not implement a Selector, establish causality, create a trading signal or authorize portfolio integration.

## 2. Research foundation: what is explicitly not repeated

The processed Global Macro database, canonical PIT decision panel, Stage 0 data foundation and Stage 4 descriptive EDA are complete and closed.

C9 reuses those assets. It does **not** repeat:
- ingestion or source downloading;
- generic data cleaning or data-quality audit;
- calendar reconstruction or decision-panel rebuilding;
- broad EDA on the original instruments;
- generic feature discovery over the original market universe.

The earlier draft was rejected because it put generic data processing and EDA back at the front of the project, as if the foundation did not exist. That sequence was wrong.

The only new transformation is the construction of the C9 factor/residual estimands from the existing PIT panel. The only new EDA is a targeted characterization of those derived components, and it happens **after** construction and validation. This EDA is necessary because the component series are new objects; the original Stage 4 atlas cannot describe properties introduced by the decomposition.

## 3. Decomposition concept

For target (i), let (r_{i,t}) be its one-period return and (X_t) the aligned factor vector.

[
r_{i,t}=F_{i,t}+arepsilon_{i,t}
]
[
F_{i,t}=widehat{eta}_{i,t-1}^{T}X_t,qquad
arepsilon_{i,t}=r_{i,t}-F_{i,t}
]

The exposure vector used for interval (t) is estimated only from eligible observations strictly before (t). The two targets are estimated independently. No pooled target regression is implied.

This is a statistical attribution under a registered factor basis, not causal identification. RESIDUAL means “not explained by this factor specification”, not “pure alpha”.

The following details remain open for specification approval:
- exact transformation and source field for each series;
- whether an intercept is included and whether it belongs to FACTOR, RESIDUAL or a separately reported drift term;
- minimum expanding estimation history;
- rank/collinearity checks and behavior when a fit is unavailable.

The identity (r=F+arepsilon) must hold exactly under the final intercept convention. No rolling-window fallback, shrinkage estimator, reduced factor set or silent model substitution is permitted unless separately approved.

## 4. Input transformations and PIT contract

Proposed natural transformations, pending owner approval:
- NASDAQ100 and BTC: one-period log returns;
- S&P 500 and DXY: one-period log returns;
- US10Y and US13W: first differences in basis points, not log returns.

The final spec must map these to exact existing database fields and state units explicitly. Do not infer exact synchronization from equal calendar dates.

Reuse the canonical decision grid, source timestamps, ages, continuity segments and missingness. No forward-fill, zero-return substitution, imputation or gap bridging. A row is eligible only when the target and every registered factor have valid observations for the same defined interval under the existing PIT contract. Preserve unavailable rows and reasons.

The existing first-cycle date-based daily-bar compromise remains in force. It is not a claim that different market closes are perfectly synchronous. The coefficient vector for interval (t) must never use (t) or later observations.

## 5. Component builder architecture

The builder is a transformation layer over the existing processed panel, not a new data pipeline.

For each target:
1. Read target and four factor series with source metadata.
2. Apply the approved transformations.
3. Apply common-interval, PIT and continuity eligibility.
4. Fit expanding factor exposures on eligible history ending strictly before each interval.
5. Calculate FACTOR contribution under the frozen intercept convention.
6. Calculate RESIDUAL as target return less FACTOR.
7. Persist component values, coefficient paths, sample counts, fit status and row-level eligibility diagnostics.
8. Verify exact reconstruction and prove that every coefficient fit excludes the current and future intervals.

A failed/rank-deficient fit remains unavailable and is reported. It must not be silently replaced by another estimator or a reduced factor set.

## 6. Targeted component EDA

EDA begins only after C9.1 construction has passed. It is restricted to the four new derived series.

For each FACTOR and RESIDUAL series:
- distribution, tails, skewness and extreme observations;
- mean, dispersion and volatility across relevant horizons;
- signed-return autocorrelation and directional persistence/reversal;
- absolute/squared-return dependence and volatility persistence;
- temporal stability and changing component behavior;
- factor/residual co-movement and contribution shares;
- periods when common or residual contribution dominates;
- missingness/availability induced by common-interval eligibility;
- coefficient instability and factor collinearity as construction diagnostics.

This pass detects mechanical artefacts, characterizes the estimands and supports a small, economically defensible candidate feature representation. It is not mass significance testing, predictive feature selection on OOS, or a second general EDA.

The report must distinguish mathematical properties imposed by construction, observed empirical properties and predictive mechanisms that remain hypotheses. Candidate features are frozen after this report and before confirmatory OOS.

## 7. Predictive estimand and model concept

For each component (c), target (i), and horizon (Hin{5,20}), the proposed label is the sign of future accumulated component contribution:

[
C_{i,c,t,H}=sum_{j=1}^{H}c_{i,t+j}
]
[
Y_{i,c,t,H}=mathbb{1}(C_{i,c,t,H}>0)
]

This creates eight cells: 2 targets × 2 components × 2 horizons. The exact mapping from decision timestamp to the first forecasted interval must be frozen to prevent off-by-one leakage. H5/H20 are intended as usable observations on the canonical decision grid; final wording must confirm this explicitly.

Proposed model: Logistic Regression with fixed L2 regularization and train-only feature standardization. No hyperparameter search. The exact feature vector is deliberately not fixed before component EDA: it must be derived from the component EDA, economically justified, small, based only on past component observations, and frozen before OOS.

Baselines must be explicit and scored on matched OOS dates. At minimum, consider train-fold class-frequency/climatology. The final spec must decide whether to include a component-history baseline and a target-return-only baseline to test incremental information attributable to the decomposition.

## 8. Validation, inference and decision gates

Proposed validation: chronological expanding walk-forward on the existing canonical grid.

Mandatory controls:
- train-only feature standardization and model fitting;
- target-end purge for overlapping H5/H20 labels;
- matched OOS dates for challenger and baselines;
- no random split;
- no OOS feature/model selection;
- preserve missing dates and report effective sample sizes;
- record failed fits rather than silently substituting models;
- inference robust to serial dependence and overlapping labels;
- predeclared multiplicity correction.

The natural confirmatory family is eight tests (four streams × two horizons). The exact null, test statistic, serial-dependence treatment, family correction and FWER level remain to be frozen. The four streams share factor inputs and are not assumed independent.

Metrics must assess both discrimination and probability quality, not accuracy alone. The primary metric, calibration metric, inference comparison and practical-effect margin must be selected before OOS.

Each cell can SURVIVE only if it passes all registered support, statistical, stability, baseline-relative and practical-effect gates. A cell is KILLED when evidence is adequate and the registered mechanism fails; INSUFFICIENT when support or inferential power is inadequate. Numerical support, stability and practical-effect thresholds are open owner decisions and must be fixed before OOS, never after results.

Even a survivor remains a research candidate, not a causal finding, trade, Selector input or portfolio allocation.

## 9. Staged implementation and run architecture

Each substage follows the mandatory loop:

**code → synthetic tests → owner pull → fixes/debugging → owner run → pushed artifacts → review → interpretation → conclusion → next substage.**

Do not start the next substage before the current report and conclusion are reviewed. Reports are Markdown-first. Raw/processed databases, checkpoints and bulky runtime outputs remain local and out of Git.

### C9.0 — Specification closure
**Code:** none. **Run:** none.  
Freeze transformations/source fields, intercept convention, estimation support/failure policy, component EDA, candidate features, label timing, model, baselines, scoring, inference, multiplicity, folds, purge, stability/support thresholds, outputs and provenance.  
**Output:** owner-approved frozen specification.  
**Gate:** no implementation before full approval.

### C9.1 — Factor/residual component builder
**Code tasks:** implement transformations over the existing panel; common-interval eligibility; expanding train-only OLS; component calculation; coefficient/fit/availability diagnostics; synthetic tests for PIT exclusion, expanding boundaries, gaps, missingness, intercept handling and exact identity.  
**Run:** owner runs synthetic suite; after PASS, runs component builder once on the existing processed database. No labels or predictive model in this substage.  
**Report:** component coverage, coefficients, fit statuses, identity error, missingness and limitations.  
**Conclusion:** construction PASS / FAIL / INSUFFICIENT. Failure blocks EDA and modeling.

### C9.2 — Targeted component EDA
**Code tasks:** descriptive diagnostics for four derived series, tested metric calculations, Markdown report generator.  
**Run:** owner runs EDA against validated C9.1 outputs.  
**Report:** distributions, tails, temporal dependence, volatility, stability, factor/residual relationships, construction artefacts and candidate feature rationale.  
**Conclusion:** decide whether components are interpretable and freeze a small feature set. No OOS result shopping.

### C9.3 — Label and support diagnostics
**Code tasks:** H5/H20 future component labels with explicit timestamp mapping; target-end purge; class-balance, overlap and period-support diagnostics; synthetic boundary/leakage tests.  
**Run:** owner runs diagnostics only, no confirmatory model.  
**Report:** prevalence, eligible sample sizes, purge impact, support and power limitations.  
**Conclusion:** freeze or mark each cell eligible/INSUFFICIENT under pre-registered rules.

### C9.4 — Confirmatory model and inference
**Code tasks:** fixed-L2 Logistic Regression; train-only standardization; expanding walk-forward; matched baselines; OOS predictions; metrics/calibration; dependence-aware inference and multiplicity; tests for fold isolation, leakage, purge, metrics and family membership. Add atomic fold checkpoint/resume if the final run is materially expensive, bound to inputs, code, configuration and dependencies.  
**Run:** owner runs synthetic suite; after PASS and explicit OOS authorization, runs the confirmatory walk-forward once.  
**Report:** matched predictions, baselines, metrics, calibration, fold diagnostics, support/stability and all raw/adjusted p-values with family membership.  
**Conclusion:** each of eight cells receives SURVIVED / KILLED / INSUFFICIENT. No post-result tuning.

### C9.5 — Interpretation and closure
**Code:** report-only aggregation and artifact completeness checks.  
**Run:** generate final report from completed artifacts.  
**Review:** assess each stream, cross-stream dependence, effect consistency, failure modes and economic meaning.  
**Output:** final C9 report and journal disposition.  
**Conclusion:** retain only cells passing every gate; preserve all negative/insufficient results.

### C9.6 — Separate integration decision
Only if one or more cells survive: a separate design review of standardized outputs and possible future Selector interface. Test incremental usefulness conditional on existing modules, conflicts and abstention. This is not automatic Selector implementation or portfolio integration.

## 10. Proposed repository layout

Provisional only, subject to reuse inspection during C9.0:
- `scripts/global_macro_research/c9/inputs.py`
- `transforms.py`
- `decomposition.py`
- `component_eda.py`
- `labels.py`
- `features.py`
- `model.py`
- `walk_forward.py`
- `inference.py`
- `report.py`
- runners for components, EDA, labels and OOS;
- deterministic tests grouped by substage.

Proposed local outputs: `data/gm_dataset/c9/`.  
Proposed reports: `docs/research/global_macro_trading/reports/c9/`.

No module path is implementation authorization. Reuse existing utilities rather than duplicating the data stack.

## 11. Owner decisions required before specification freeze

1. Exact source fields and transformations for target/factors.
2. OLS intercept allocation and treatment of drift.
3. Minimum expanding OLS history, rank/collinearity gate and failed-fit policy.
4. Final component EDA inventory.
5. Candidate feature vector and lag construction.
6. Exact H5/H20 timestamp mapping and usable-observation semantics.
7. Minimum support and class-balance criteria.
8. Initial train length and fold schedule.
9. Logistic solver and fixed L2 strength.
10. Primary metric, baselines and practical-effect margins.
11. Inference null/statistic, serial-dependence method and multiplicity correction.
12. Period stability and latest-period degradation gates.
13. Cross-stream dependence sensitivity.
14. Artifact schemas, checkpoint/resume and report acceptance criteria.

These are deliberately not silently frozen by this draft. Owner approval of the complete technical specification is required before C9.1.

## 12. Current disposition

The C9 concept and four-stream architecture are owner-approved. This document is the detailed technical proposal for review, not a frozen execution protocol. No code, data run, model search, OOS test or Selector integration is authorized yet.
