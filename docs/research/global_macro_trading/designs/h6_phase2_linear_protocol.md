# H6 Phase 2 — Elastic Net linear layer protocol

**Status:** OWNER APPROVED / IMPLEMENTED / USER-RUN TESTS PENDING  
**Scope:** Phase 2 only. Phase 1 remains closed. Phase 3 (tree, boosting and formal comparison) is not part of this implementation and cannot start until Phase 2 is closed.

## 1. Research question and unit

Test whether a regularized linear conditional model extracts useful information from the accepted EDA-only Layer 1 + Layer 2 feature pool beyond the Phase 1 historical Matching baseline and simple train-fold class frequencies.

- Ten fixed targets: IMOEX, BTCUSDT_SPOT, ETHUSDT_SPOT, NASDAQ100_INDEX, SP500_INDEX, COPPER_FUT_YAHOO, BRENT_FUT_YAHOO, GOLD_FUT_YAHOO, RGBI, CNYRUB_TOM.
- Separate model per ticker, horizon (H5/H20), and target type (binary direction / five return quintiles).
- No pooled cross-ticker model, regression target, portfolio/PnL metric, or Selector promotion.
- Binary: positive vs non-positive cumulative future log return; exact zero is non-positive.
- Quintiles: outer-training-fold 20/40/60/80% return cutoffs calculated from all eligible training labels before feature-availability filtering; ties use `searchsorted(side="right")`. Model fitting then uses the complete-case subset with those frozen fold cutoffs.

## 2. Feature provenance and fixed pool

Only the approved EDA-derived L1/L2 registers are admissible. No Stage 5+, later model, trading-indicator, technical-analysis or external-literature feature ideas.

### L1 own-series features

All windows are counts of the instrument's own usable observations and never cross a continuity segment.

- Return lags: 1, 2, 3, 5, 10, 20, 40, 60, 120, 240.
- Cumulative returns over windows 2, 3, 5, 10, 20, 40, 60, 120 and 240. The one-observation cumulative return is omitted because it duplicates return lag 1 exactly.
- Absolute-return lags: 1, 2, 3, 5, 10, 20.
- Squared-return lags: 1, 2, 3, 5, 10, 20.
- Rolling sample standard deviation, mean absolute return and mean squared return over 63, 126 and 252 observations.
- Ratios RV63/RV126 and RV63/RV252, where RV is rolling sample standard deviation and denominator is positive.
- For BTC/ETH only, a separate Friday-close to Sunday-close weekend return when both endpoints exist in the same continuity segment. It is not mixed with ordinary daily returns.
- For BTC/ETH, the other crypto-asset's Friday-to-Sunday return is a separate cross-market feature only when the exact Friday/Sunday interval matches; no calendar approximation.

### L1 cross-market features

Use only the source allowlist recorded in `h6_eda_only_feature_pool_layer1.md`. For each approved target/source pair, construct source return lags and cumulative returns over 1, 2, 3, 5, 10 and 20 target intervals; omit cumulative window 1 because it duplicates lag 1 exactly. A source return is usable only when its start and end close dates exactly equal the corresponding target interval. No forward-fill, nearest-date match, synthetic interval or calendar-date-only join. The source return must itself be valid inside one source continuity segment.

### L2 features

- Rolling skewness over 252 own returns: population central third moment divided by population standard deviation cubed.
- Rolling excess kurtosis over 252 own returns: population central fourth moment divided by population variance squared, minus 3.
- Downside/upside semivariance ratio over 63 own returns: mean(min(r,0)^2) / mean(max(r,0)^2). Missing if the upside denominator is zero or non-finite.
- Mean-absolute-to-RMS ratio over the same 63 own returns: mean(|r|) / sqrt(mean(r^2)). Missing if RMS is zero or non-finite.
- Lower/upper tail frequency over 63 own returns. For each historical return r_j, its q05/q95 thresholds are calculated from the immediately preceding 252 own returns only; the 63-return frequency counts r_j below its own prior q05 or above its own prior q95. A historical observation without a complete prior 252-window is not eligible for the frequency.
- One conditional interaction per target, using the fixed Phase 1 EDA-approved external source: exact-interval external return multiplied by I(|latest own return| exceeds the q75 threshold of absolute own returns estimated from the eligible training rows only). The threshold is the linearly interpolated 75th percentile, refitted separately inside each inner split and each outer fold, then applied unchanged to that fold's training and validation/OOS rows. No validation/OOS observation enters its threshold. Missing unless all components are available.

US5Y/US10Y marker changes are represented as basis-point changes, not log returns. No rolling Pearson/Spearman, full-sample thresholds, metadata-age features, or features from the rejected/unconfirmed EDA candidates.

## 3. Point-in-time construction and computational design

- Decision dates come from the canonical decision-panel SQLite; source and panel metadata must match Phase 1 checks.
- For each ticker/horizon, retain only the earliest decision date mapping to a given target `source_close_date`, matching Phase 1's stale-close deduplication and preventing repeated weighting while the target market is closed.
- Features at decision date D use only observations strictly before D.
- Future labels begin at the first usable target close on/after D, exactly as Phase 1.
- Training rows are eligible only when their decision date precedes the outer test month and their H5/H20 target end close date is strictly before the first decision date in that month.
- Build feature arrays once per instrument/source series using NumPy. Reuse those arrays across horizons and folds. Do not recalculate rolling windows inside the walk-forward/model loops.
- Use vectorized rolling-window operations / cumulative sums where possible. Keep SQL read-only.
- No multiprocessing or nested parallelism; deterministic single-process execution is preferred over oversubscribing the user's machine.

## 4. Fold-local feature availability

Within each outer training fold, separately for each ticker/horizon:

1. A candidate feature is retained only if it is finite on at least 80% of otherwise valid training rows.
2. After this feature-level filter, retain only complete-case rows across the retained features. At least 80% of otherwise valid training rows must remain. If not, the fold is unavailable; do not iteratively drop more features to rescue it.
3. No imputation, forward-fill, zero-fill, or OOS-driven feature removal.
4. The retained feature list is frozen for the outer test month. An OOS row receives a prediction only if every retained feature is finite.
5. Report both feature-level availability and complete-case/OOS coverage. An unavailable fold is recorded, not silently skipped.

The two 80% gates are engineering thresholds agreed before execution, not EDA-optimal values or tuned parameters.

## 5. Scaling and model

- Median/IQR scaling fitted on the outer training rows only. If IQR is numerically zero, use training standard deviation; if also zero, use 1.
- Elastic Net Logistic Regression only: scikit-learn `LogisticRegression(solver="saga", penalty="elasticnet")`.
- `class_weight=None`, preserving empirical class frequencies/probabilities.
- Fixed seed 29; no model-specific random search.
- Binary and multinomial models are fitted and tuned independently.

### Fixed five-point hyperparameter grid

| ID | C | l1_ratio | Purpose |
|---|---:|---:|---|
| A | 0.1 | 0.5 | Stronger shrinkage |
| B | 1.0 | 0.5 | Central anchor |
| C | 10.0 | 0.5 | Weaker shrinkage |
| D | 1.0 | 0.1 | Ridge-dominant |
| E | 1.0 | 0.9 | Lasso-dominant |

No Cartesian grid or additional values. The only uncertainties being tested are overall regularization strength and degree of sparsity.

### Inner selection

- Three chronological expanding validation splits inside each outer training fold. The warm-up is the earliest sequence of whole months that supplies at least 252 valid training rows; the remaining months are divided into three consecutive validation blocks.
- Each inner training block must contain at least 252 valid rows. Inner training labels must end strictly before the first decision date of the corresponding validation block (horizon purge).
- Feature availability filtering and scaling are refitted using inner-training data only. Inner quintile cutoffs are calculated from all eligible inner-training labels before feature filtering, then applied to the complete-case model sample and validation labels.
- Select by mean validation log loss across the three splits. Accuracy is not a selection metric.
- If fewer than three valid chronological splits can be formed, use anchor B without tuning and record the reason.
- Apply a one-standard-error anchor rule: calculate the standard error of the best configuration's three split-level losses. If anchor B is within one standard error of the best mean log loss, select B; otherwise select the lowest-loss configuration. This operationalizes the approved preference for the central anchor when alternatives are only cosmetically better. No OOS result is used for selection.

## 6. Train-fold climatology

Add a diagnostic, not a model: binary probabilities equal the outer-training positive/non-positive frequencies; quintile probabilities equal outer-training class frequencies using the same all-label quintile cutoffs. These are calculated from all eligible outer training labels before feature filtering, with no features and no fitting. They answer whether Elastic Net improves on the historical class base rate, which constant 0.5 and uniform 0.2 references cannot answer. Climatology is not used to select Elastic Net hyperparameters.

## 7. Outputs and evaluation

For each OOS decision/ticker/horizon retain:
- actual binary and quintile labels;
- Elastic Net probabilities and predicted classes;
- train-fold climatology probabilities;
- selected C/l1_ratio, feature count, train n, complete-case fraction, OOS feature coverage, inner validation loss and tuning status;
- outer fold dates and maximum training target-end date for leakage audit.

Metrics: binary and five-class log loss, Brier score, accuracy, class support, and coverage. Report metrics separately by ticker/horizon/target. Also report feature availability, fold availability, selected hyperparameter frequencies, convergence warnings and prediction coverage.

Machine-readable outputs go under `data/gm_dataset/h6_linear/`. The human-readable local execution report goes under `docs/research/global_macro_trading/reports/h6_phase2_linear_report.md`. The report is not a replacement for raw CSV/JSON outputs. No machine-readable result files are committed to Git.

## 8. Comparison boundary

Matching predictions are joined by exact instrument, horizon and decision date for descriptive paired coverage/metric comparison. Train-fold climatology is the minimum class-frequency reference. No new inferential procedure, multiple-testing correction, strategy, portfolio metric or Selector promotion is introduced by Phase 2. Formal registered comparisons remain a separate pre-Phase-3 review decision.

## 9. Execution phases

Phase 2 implementation is modular:
- `features.py`: NumPy feature precomputation and PIT panel.
- `availability.py`: fold-local feature and complete-case gates.
- `model.py`: robust scaling, Elastic Net fitting, inner chronological selection and climatology.
- `walk_forward.py`: monthly outer folds and prediction records.
- `metrics.py`: descriptive evaluation and report assembly.
- `runner.py` / `run_linear.py`: orchestration and CLI.
- `tests/`: synthetic deterministic tests for formulas, PIT boundaries, gaps, availability, purging, probability alignment and leakage.

Phase 2 closes only after the user runs the registered tests and experiment locally and the resulting report is reviewed. Phase 3 remains locked until then.
