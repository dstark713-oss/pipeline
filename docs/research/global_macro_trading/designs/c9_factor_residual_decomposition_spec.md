# C9 — Factor / Residual Decomposition

**Status:** OWNER_APPROVED — 2026-12-23  
**Concept:** owner-approved 2026-12-23  
**Technical decisions:** owner-approved in discussion 2026-12-23; recorded below  
**Implementation:** C9.1 authorized under this approved design. Confirmatory OOS remains separately gated by explicit owner authorization  
**Stage:** Global Macro C9

## 1. Research question and scope

C9 tests whether target returns can be decomposed into common-factor contribution and residual contribution, and whether those components contain distinct, stable information about their own future accumulated direction.

Targets: `NASDAQ100_INDEX` and `BTCUSDT_SPOT`.  
Candidate common factors: `SP500_INDEX`, `DXY`, `US10Y`, `US13W`.

Four separate streams:
1. NASDAQ100 FACTOR
2. NASDAQ100 RESIDUAL
3. BTC FACTOR
4. BTC RESIDUAL

S&P 500 is a factor input, not a third target. Relative Strength is not the decomposition method and is not used to select between targets. C9 is statistical attribution, not causal identification, a trading signal, Selector integration or portfolio sizing.

## 2. Existing foundation reused

The processed Global Macro database, canonical PIT decision panel, Stage 0 data foundation and Stage 4 descriptive EDA are complete and closed.

C9 does not repeat ingestion, generic cleaning/auditing, calendar reconstruction, decision-panel construction or broad EDA on original instruments. It reuses the accepted panel and Stage 4 feature families. The only new EDA is targeted characterization of the four newly derived components, after their construction and validation.

Canonical panel contract:
- Decision timestamp: 00:05 UTC on D.
- Features use completed observations strictly before D.
- Preserve source dates, ages, continuity segments, statuses and missingness.
- No forward fill, zero substitution, imputation or gap bridging.
- The accepted first-cycle date-based daily-bar approximation remains in force. It is not a claim that different exchanges close simultaneously.

## 3. Decomposition and estimation

For each target independently:

\[
r_t = \alpha_{t-1} + \sum_{j=1}^{4}\beta_{j,t-1}X_{j,t}+\epsilon_t
\]

\[
FACTOR_t=\sum_{j=1}^{4}\beta_{j,t-1}X_{j,t}
\]

\[
RESIDUAL_t=\alpha_{t-1}+\epsilon_t=r_t-FACTOR_t
\]

The intercept is estimated and allocated to RESIDUAL. RESIDUAL means unexplained by the registered factor basis, including intercept and regression error; it is not labelled pure alpha. Exact reconstruction must hold within numerical tolerance.

**Expanding OLS:** coefficients for interval t are estimated from all eligible complete observations strictly before t. The estimation history expands; it never rolls and never includes t or future observations.

**Minimum history:** 504 complete common-interval observations before the interval being decomposed.

**Collinearity gate:** require full rank across all four factors. Calculate condition number on the standardized factor design matrix. Maximum allowed condition number: 10,000. Rank failure or condition number above 10,000 makes that interval unavailable. No Ridge, reduced factor set, rolling fallback or silent estimator substitution.

**Efficient equivalent computation:** maintain expanding sufficient statistics for the four-factor design and update the small centered/scaled covariance system per new observation. Solve the resulting 4×4 system; derive the intercept from expanding means. This is algebraically OLS, not a different estimator. Verify the implementation against direct `numpy.linalg.lstsq` on deterministic synthetic fixtures and selected real-data checkpoints. Use float64 and test numerical reconstruction and near-collinearity boundaries.

## 4. Input transformations and interval alignment

Read from the existing canonical decision-panel `features` table. Relevant columns:
- `feature_return`: simple close-to-close return for price series; convert to log return with `log1p(feature_return)`.
- `feature_yield_change_bps`: already expressed in basis points; use directly for US10Y and US13W.
- `feature_change_start_date`, `feature_change_end_date`: exact interval endpoints.
- `feature_status`, `pit_eligibility`, `source_observation_date`, `feature_age_days`: eligibility and provenance controls.

Never use the stale Stage 4 helper's yield conversion as the authoritative unit conversion. The processed database stores Treasury yield changes in basis points; the decision panel carries that field forward. Add a unit test that checks a known 0.01 percentage-point move equals 1 bp.

A decomposition row is eligible only when target and all four factors have valid values for the same exact start/end date interval, acceptable PIT status and intact continuity. The accepted date-based approximation remains; exact interval endpoints prevent mismatched stale intervals from being treated as synchronous.

Consequence: BTC weekend-only intervals without matching factor intervals do not enter the common-factor decomposition. They are not fabricated, forward-filled or forced into a weekday regression. The ordinary BTC Buy & Hold benchmark still uses the full BTC price history. Report this coverage trade-off explicitly.

## 5. Component EDA and feature freeze

After C9.1 construction and validation, run a targeted EDA only on the four new component series:
- distributions, tails, skew and extremes;
- mean, dispersion and volatility;
- signed autocorrelation, persistence/reversal and absolute/squared-return dependence;
- temporal stability and changing contribution shares;
- factor/residual co-movement and periods of dominance;
- availability loss from exact common-interval matching;
- coefficient paths, condition numbers and construction artefacts.

Use existing Stage 4 EDA families to guide candidate feature construction. Exact feature names and lags are deliberately deferred until this component EDA is reviewed. Freeze a small feature vector before confirmatory OOS. No OOS-driven feature selection.

## 5A. Owner-approved C9.2 feature freeze (2026-12-23)

The exact four-stream feature matrix and canonical formulas are frozen in [C9 feature synthesis](c9_feature_synthesis.md), Section 9. That section is normative and supersedes the earlier statement in Section 5 that exact feature names/lags are deferred. C9.2 is closed. C9.3 may implement only the frozen feature definitions, labels and support diagnostics. No feature search, selection, addition, removal, substitution, re-windowing, re-normalization or ablation-based selection is permitted. C9.4 OOS remains separately gated.

## 6. Labels, model and baselines

For each of four streams and horizons H5/H20, the label is the sign of the sum of the next 5/20 eligible common component intervals. The first forecast interval is the first eligible common interval whose end date is on/after decision date D; every interval must be strictly post-decision under the canonical panel contract. H counts usable common intervals, not calendar days. Synthetic boundary tests must prove no off-by-one or future leakage.

**Walk-forward:** chronological expanding folds, monthly OOS blocks, initial training support 756 completed labelled observations. Purge training observations whose label endpoint reaches or crosses the OOS fold start. No random split, no rolling window and no hyperparameter search.

**Challenger:** Logistic Regression with L2, `C=1.0`, `solver="lbfgs"`, `max_iter=2000`, `tol=1e-6`, `class_weight=None`. RobustScaler (median/IQR) is fit on training data only. Record convergence warnings; a non-converged fit is not silently accepted.

**Matched model baseline:** Logistic Regression with exactly the same fixed parameters, same feature count, same dates, labels, folds and train-only preprocessing. Its feature pool is derived from the already completed Stage 4 EDA, not from C9 component outcomes. Freeze the feature-selection procedure before OOS. The exact Stage-4 feature pool, fixed per-cell vectors, same-count mapping and downside-asymmetry limitation are frozen in [C9.4 Confirmatory Walk-Forward Protocol](c9_4_confirmatory_protocol.md).

**Economic baseline:** ordinary Buy & Hold for NASDAQ100 and BTC over the same OOS date range, using the full underlying price series. Report cumulative return, CAGR and maximum drawdown. It is an economic reference, not a classifier and not a direct Log Loss comparator.

## 7. Scoring, inference and binary verdict

Primary metric: OOS Log Loss. Secondary metrics: Brier Score and ROC-AUC.

Primary comparison: paired OOS Log Loss difference, C9 component model versus matched Logistic Regression baseline. HAC/Newey–West with Bartlett kernel; lag H−1 (H5=4, H20=19) to account for serial dependence and overlapping labels. Confirmatory family: eight cells (four streams × two horizons). Apply Holm FWER 5% across all eight tests.

Proposed survival gates, frozen before OOS:
- at least 500 OOS predictions per cell;
- four chronological blocks, at least 100 predictions in each;
- at least 25 observations of each class in every block;
- at least 2% relative Log Loss improvement over the matched model;
- Holm-adjusted p < 0.05;
- improvement in at least 3 of 4 chronological blocks;
- no block Log Loss deterioration greater than 10%, including the latest block.

**Only two research verdicts exist: SURVIVED or KILLED.** There is no third `INSUFFICIENT` verdict in C9. If data support, class support, numerical validity or technical execution is inadequate, the result is `KILLED` with an explicit technical reason, not a statistical rejection. Examples: `KILLED — TECHNICAL_FAILURE — INSUFFICIENT_OOS_SUPPORT`; `KILLED — STATISTICAL_FAILURE — NO_BASELINE_IMPROVEMENT`. Never describe a technical failure as evidence that the economic effect is absent.

A SURVIVED cell remains a research candidate only. It is not a causal result, trade, Selector input or portfolio allocation.

## 8. Repository architecture and performance

The proposed directory map, module responsibilities, data boundaries, caching, profiling and checkpoint/resume contract are defined in [C9 Architecture](c9_architecture.md). It is part of this specification, not an optional implementation note.

Performance is a design constraint:
- load the canonical panel once per run and convert it once to contiguous NumPy arrays;
- align by exact interval keys once; do not repeatedly merge DataFrames inside folds;
- compute component features once and reuse across H5/H20 and matched comparisons;
- expanding OLS uses incremental sufficient statistics and small matrix solves, not a full-history regression refit on every row;
- no inner hyperparameter search;
- monthly folds checkpoint atomically, with manifest-bound resume;
- use bounded parallelism only if a measured benchmark beats sequential execution; cap BLAS threads to avoid oversubscription;
- profile loading, transforms, OLS, feature generation, fitting, inference, report writing and checkpoint I/O separately. Record wall time, peak memory, rows/fits per second and resume overhead.

The first representative run establishes hardware-specific runtime baselines and an explicit time budget. No arbitrary runtime target is invented before measurement. Once set, any later optimization must preserve predictions and inference within registered numerical tolerances.

## 9. Major execution blocks

Each executable block follows: implementation → deterministic synthetic tests → owner pull/review → fixes → owner run → pushed artifacts → interpretation → binary conclusion. No next block starts before the current report and conclusion are reviewed.

**C9.0 — Specification closure.** Freeze this document and architecture. No code or data run.

**C9.1 — Component construction.** Reuse the processed database and PIT panel; build two target decompositions and diagnostics. Validate OLS equivalence, PIT exclusion, exact interval matching, reconstruction, missingness and collinearity behavior. Output component series, coefficient paths and a concise construction report.

**C9.2 — Component EDA and feature freeze.** CLOSED. Characterize the four derived series, explain construction effects, compare four feature proposals, and freeze the owner-approved component feature vectors and matched-baseline feature procedure. No confirmatory OOS.

**C9.3 — Frozen features, labels and support.** Implementation committed on main (features.py, labels.py, run_labels.py and deterministic tests). Owner synthetic test execution and real-data run/report review are pending. Implement only the owner-frozen component feature vectors, build H5/H20 labels, verify timestamp boundaries and purge, and report feature coverage, class balance, OOS support and expected fold coverage. No feature selection or retuning. If a registered support gate cannot be met, final cell disposition is KILLED with a technical reason; do not relabel it as a third verdict.

**C9.4 — Confirmatory walk-forward and inference.** Fit the fixed models, matched baselines, calculate metrics, HAC/Bartlett inference, Holm correction and stability gates. OOS run requires synthetic PASS and explicit owner authorization. Mandatory monthly checkpoint/resume.

**C9.5 — Interpretation and closure.** Produce the final Markdown report, review all four streams/eight cells and record SURVIVED/KILLED with statistical or technical reason. Any future Selector interface is a separate design decision, not an automatic next step.

## 10. Current disposition

The C9 concept and technical decisions listed above have been accepted in discussion. This document and its architecture companion are now the complete proposal for owner review. **C9.0–C9.2 are approved/closed. C9.3 implementation is authorized only within the frozen feature/label/support scope. Confirmatory model and OOS execution remain unauthorized until a separate explicit owner approval.**
