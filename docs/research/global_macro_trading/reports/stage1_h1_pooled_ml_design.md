# H1 pooled ML — frozen candidate design (pre-implementation)

**Status:** proposed design for user review; not implemented or run.  
**Scope:** Inter-class/pool branch only. Intra-class ML remains separate and is not included here.

## Question
Does a parsimonious pooled model improve identification/ranking of the instruments in the future upper half of the full eligible cross-section, beyond the frozen simple RS baseline?

This is a fixed-universe cross-sectional selection hypothesis, not a claim that equities, crypto, commodities, bonds and FX share one economic mechanism.

## EDA pass and feature provenance

Reviewed the committed Stage-4 EDA atlas and review digest, plus the user-authored H1/H2 architecture and frozen simple-RS design.

Relevant findings:
- Signed-return ACFs are generally small in the descriptive atlas. CNY/RUB's largest listed signed-return ACF is 0.0778 at lag 2; IMOEX 0.0648 at lag 1; RGBI 0.0716 at lag 2. This does **not** justify adding a broad lagged-return feature bank.
- Absolute-return ACF is materially stronger (CNY/RUB 0.3983 at lag 1; RGBI 0.4134; IMOEX 0.3806). This supports volatility/state research, but not by itself a directional or relative-performance feature for H1.
- EDA cross-asset and lead/lag scans are descriptive, extensively searched, and explicitly not OOS predictive evidence. No external cross-asset features are imported into H1.
- The already-approved H1 hypothesis and simple gate specify trailing RS-20 primary and RS-60 secondary. These are the only initial H1 predictors with direct provenance.

Therefore **the initial pooled ML feature pack has exactly two features**. No REV-1, RS-5, volatility, lagged raw returns, macro markers, ticker one-hot encoding, or interactions. Those would require a separately justified extension. This is intentionally austere.

## Feature definitions

At decision time t, using only observations strictly prior to t:
1. RS20_rank: cross-sectional percentile rank of trailing 20-observation cumulative log return across the eligible ten-instrument pool.
2. RS60_rank: same for trailing 60-observation cumulative log return.

Ranks are calculated within each decision date over the eligible pool, using the existing PIT panel and continuity rules. No forward-fill, synthetic bars, volatility normalization, smoothing, residualization or fitted full-sample scaling. Preserve eligible count and coverage per date. Primary comparisons use matched dates.

## Oracle and model pair

### Primary: Logistic Regression
- Binary label: instrument is in the top 50% of realized forward cumulative returns within the eligible full-universe cross-section at that date.
- H5 primary; H20 secondary.
- For a full 10-name date, top five are positive. If the cutoff is tied and cannot uniquely define the top half, mark the date ambiguous and exclude it from primary label fitting/evaluation; report tie-date coverage. Do not invent a ticker-order tie-break.
- Pooled L2 Logistic Regression, common coefficients across assets, no asset-ID dummies or class-specific interactions in this first specification.
- Train-fold-only standardization; fixed C=1 (no OOS tuning); no class weighting unless fold-level label construction demonstrably ceases to be balanced.
- Metrics: Log Loss and Brier primary probability metrics; balanced accuracy and top-half hit rate secondary. Date-clustered/time-block uncertainty; do not treat ten same-date rows as independent.

### Challenger: Ridge
- Continuous target: future cross-sectional percentile rank of cumulative return (H5 primary/H20 secondary).
- Ridge on the same two features, fixed alpha=1 after train-only feature/target standardization; no tuning.
- Evaluate Rank IC distribution and top-half selection quality on matched dates.
- Ridge is a distinct continuous-rank formulation, not a same-loss competitor to binary LogReg. Do not select a winner by comparing incompatible headline metrics.

### Baselines
- Frozen simple RS-20 ranking primary.
- RS-60 ranking secondary.
- For binary metrics, report date-wise prevalence baseline and the deterministic top-half decision derived from RS-20; probability baseline is fold-specific training prevalence.

## Validation / diagnostics
- Chronological expanding walk-forward; no random split.
- Purge forward-label overlap; fit scaling only on training data.
- Predeclare common OOS dates, fold cadence, bootstrap/block inference and Holm family before code.
- Report pooled result and class diagnostics (equities, crypto, commodities, singleton assets where meaningful), per-instrument participation, coverage and temporal stability.
- Class diagnostics are not permission to fit separate models or to rescue a failed pooled model. If the pooled model is dominated by one class or exhibits materially incompatible class behavior, record heterogeneity and stop; class-specific challenger requires a new EDA-backed design.
- No portfolio metrics, sizing, strategy P&L or costs at this H-module gate.

## Complexity gate
Two predictors, one pooled Logistic Regression, one fixed Ridge challenger. No feature selection, hyperparameter search, boosted trees, interactions, or feature expansion. With only ten names and date-clustered labels, the effective independent sample is much smaller than raw asset-date rows.

## Falsification
Pooled ML does not advance if it fails to show stable, practically meaningful incremental OOS value over simple RS-20 on matched dates, if the apparent gain is temporally concentrated, or if class heterogeneity makes the pooled output unreliable. No post-hoc class split or feature addition to salvage the result.

## Explicitly not frozen yet
The exact eligible-date minimum (e.g. minimum count of available instruments), WF geometry/refit cadence, block-bootstrap repetitions/length, confirmatory family and minimum practical effect must be agreed before implementation. This document does not authorize code, tests or local SQLite execution.
