# H6 Phase 3 — Nonlinear challengers protocol

**Status:** OWNER APPROVED / IMPLEMENTATION IN PROGRESS  
**Scope:** fixed shallow Decision Tree and constrained HistGradientBoosting; per-instrument, per-horizon binary and quintile classification.

## 1. Research question

Test whether nonlinear thresholds and interactions in a compact, EDA-derived feature set add out-of-sample probabilistic information beyond train-fold climatology and Phase 1 Matching. The phase does not produce a trading strategy, PnL, portfolio weights, or automatic Selector promotion.

Universe: the ten H6 targets defined by Phase 2. Horizons H5/H20. Models are trained separately for each instrument, horizon and target type. Binary positive/non-positive and five train-fold quintile classes are retained.

## 2. Frozen feature registry (12 columns per target)

The registry is deliberately compact and fixed before OOS. All inputs are drawn from the approved EDA Layer 1/Layer 2 registers and the Phase 2 EDA-only feature implementation.

Layer 1:
1. `own_cum_return_5`
2. `own_cum_return_20`
3. `own_cum_return_60`
4. `own_std_63`
5. `own_std_ratio_63_252`
6. One exact-interval external return, `ext_{MATCHING_SOURCE[target]}_return_lag_1`, using the already registered EDA pair map and the Phase 1 Matching source mapping.

Layer 2:
7. `l2_own_skew_252`
8. `l2_own_excess_kurtosis_252`
9. `l2_downside_upside_ratio_63`
10. `l2_lower_tail_frequency_63`
11. `l2_upper_tail_frequency_63`
12. `l2_interaction_{MATCHING_SOURCE[target]}`

The interaction is exact-interval external return multiplied by an indicator that the absolute latest own return exceeds the linearly interpolated q75 of absolute own returns in the eligible training rows. The q75 threshold is fitted independently in each outer fold using training data only, then applied unchanged to train and OOS rows. No OOS observation enters the threshold.

The source map is inherited from the EDA-approved Layer 1 allowlist and Phase 2 `MATCHING_SOURCE`; no new source pairs are introduced. For BTC/ETH, existing separate weekend handling and exact-interval rules remain in force. No VIX/DXY feature is introduced outside its EDA-approved target/source pair.

All features are point-in-time, segment-safe and exact-interval where cross-market. No forward-fill, imputation, zero-fill, synthetic bars, full-sample thresholds or post-EDA feature ideas. Existing feature precomputation is reused. The feature registry snapshot records formula, layer, EDA provenance, source pair and code column.

## 3. Availability

Retain the Phase 2 gates unchanged:
- each feature finite on at least 80% of otherwise eligible training rows;
- at least 80% of otherwise eligible training rows remain complete-case after the fixed feature set;
- no iterative feature dropping to rescue a fold;
- no imputation;
- an OOS row receives a prediction only when all retained features are finite.

An unavailable fold is recorded with its reason. Report feature-level, complete-case and OOS coverage.

## 4. Models

No grid search, inner tuning, early stopping or OOS-driven parameter selection.

Decision Tree:
- criterion `log_loss`
- max_depth 3
- min_samples_leaf 50
- class_weight None
- random_state 29

HistGradientBoosting:
- loss `log_loss`
- max_iter 100
- learning_rate 0.05
- max_leaf_nodes 7
- max_depth 3
- min_samples_leaf 50
- l2_regularization 1.0
- early_stopping False
- random_state 29

Both models receive the same fold-specific retained feature columns. Probabilities are aligned to the complete binary/five-class label space. If a training fold has only one class, it is marked unavailable for model fitting rather than silently fabricating a fitted model.

## 5. Walk-forward and labels

Use the monthly expanding walk-forward, horizon purge, decision-date grid, target-close deduplication, continuity and label construction from Phase 2. Train labels must end strictly before the first OOS decision date. Quintile cutoffs are computed from all eligible outer-training labels before feature-availability filtering and then held fixed for model fitting and OOS labels. No inner validation is performed.

## 6. Baselines and metrics

Primary metric: Log Loss. Additional descriptive metrics: Brier, accuracy, class support, feature coverage and fold coverage.

- Train-fold climatology: class frequencies computed from all eligible outer-training labels before feature filtering.
- Matching: binary only, exact common instrument/horizon/decision dates.
- Random TOP-5: cross-sectional diagnostic on dates where all ten targets have valid quintile probabilities and realized horizon returns. Score each instrument by expected quintile rank `sum(k * p_k)`; select five highest scores. Compare their mean realized cumulative log return with the same-date universe mean, which is the expected return of a uniformly random five-instrument subset without replacement. This is not a strategy or PnL simulation.

The historical Phase 1 Random TOP-5 draw is not treated as an inferential distribution or reused as a p-value.

## 7. Inference and multiplicity

Use paired one-sided Newey-West/HAC tests on loss or return differences, with Bartlett weights and lag H−1 (4 for H5, 19 for H20). Report effect, HAC standard error, t statistic, raw p-value and Holm-adjusted p-value. No bootstrap.

Fixed family: 124 hypotheses:
- 80 model vs climatology (2 models × 10 targets × 2 horizons × 2 target types);
- 40 binary model vs Matching (2 × 10 × 2);
- 4 Random TOP-5 model-vs-random-expectation (2 × 2 horizons).

Holm FWER 5% is applied to the complete fixed family. An unavailable comparison remains in the family with p=1; the family is never reduced after seeing results. Brier and accuracy are descriptive and do not create additional tests.

For Random TOP-5, the daily paired difference is model-selected TOP-5 mean realized return minus same-date full-universe mean realized return. HAC is applied to this daily difference series.

## 8. Temporal robustness and post-2024 degradation

Predefined periods: pre-2020, 2020–2021, 2022–2023, and 2024 onward. A period is evaluable with at least 40 OOS predictions for the local instrument/horizon/target combination.

Robustness gate:
- at least three periods evaluable;
- at least two periods have positive Log Loss improvement over climatology;
- no more than one evaluable period has material deterioration (model Log Loss >5% worse than climatology);
- no single period contributes more than 60% of total positive Log Loss improvement.

Post-2024 is reported separately and is evaluable with at least 60 OOS predictions. Degradation is tolerated up to parity plus 5%: model Log Loss must not exceed 1.05 × climatology Log Loss. A combination without sufficient post-2024 support cannot pass the overall survival gate.

These are robustness gates, not claims that every fold or period must be individually significant or optimal.

## 9. Kill gate

A local instrument/horizon/target combination passes only if:
1. Log Loss improvement over climatology is positive and Holm-adjusted p < 0.05;
2. for binary tasks, improvement over Matching on exact common dates is positive and Holm-adjusted p < 0.05;
3. temporal robustness gate passes;
4. post-2024 support and degradation gate pass.

Random TOP-5 cross-sectional gate:
- at least one horizon has positive model-vs-random expected-return improvement with Holm-adjusted p < 0.05;
- the other horizon must not show statistically significant negative improvement after Holm.

A model family receives SURVIVED only if at least six unique instrument/horizon pairs pass their local gate, span at least three distinct instruments and both horizons, and the Random TOP-5 gate passes. Otherwise it is KILLED. Local pockets are still reported descriptively. No automatic Selector promotion.

## 10. Engineering, outputs and interpretation

NumPy-first feature construction and array-based model matrices. Reuse Phase 2 precomputed feature panel and PIT label construction; do not rebuild rolling windows inside fold/model loops. No multiprocessing or nested parallelism. One fit per model/task/fold. Stage and fold progress with elapsed time and ETA.

Code package: `scripts/global_macro_research/h6/nonlinear/`, split into common, tree, boosting and tests modules.

Machine-readable outputs: `data/gm_dataset/h6_nonlinear/` (predictions, fold statuses, feature registry/coverage, metrics, inference, period robustness, Random TOP-5 and metadata). Human report: `docs/research/global_macro_trading/reports/h6_phase3_nonlinear_report.md`. Journal decisions: `docs/research/global_macro_trading/JOURNAL.md`. Machine outputs are local and are not committed to Git.

The final report must distinguish model-family verdict from local pockets, disclose unavailable comparisons and fixed multiplicity, and describe post-2024 performance.