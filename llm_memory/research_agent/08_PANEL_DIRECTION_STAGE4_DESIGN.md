# Panel Direction — Stage 4 Model Training Design

## Purpose and boundary

Stage 4 trains the frozen candidate models and produces chronological out-of-sample (OOS) probabilities. It does not select a winning model, test statistical significance, estimate economic value, tune hyperparameters, or change the feature family.

The output is a research artifact for the portfolio agent. It is not a standalone strategy or an execution instruction.

## Frozen experiment family

Run every combination already frozen in `scripts/experiments/panel_direction/config.py`:

- Algorithms: Logistic Regression and Gradient Boosting (co-equal primary candidates).
- Feature specifications: `core`, `core_plus_dd240`, `core_plus_b20`, `core_plus_down_share60`, `core_plus_qs20`, `core_plus_rho60`.
- Horizons: H=5, H=20, H=60, each a separate target task.
- Validation: the exact 5 expanding walk-forward folds per horizon from Stage 3.

Total: 2 × 6 × 3 × 5 = 180 independent fold fits. No extra feature combinations, model families, hyperparameter search, or outcome-driven retries.

## Fixed model configurations

### Logistic Regression

- `sklearn.linear_model.LogisticRegression`
- L2 penalty, `C=1.0`, `solver="lbfgs"`, `max_iter=2000`, `tol=1e-4`.
- `class_weight=None`; do not rebalance classes because the output is intended to estimate the observed positive-return probability.
- Fold-local median imputation followed by fold-local standard scaling.
- Use the model's probability for class 1.

### Gradient Boosting

Use the bounded histogram implementation, `sklearn.ensemble.HistGradientBoostingClassifier`:

- `loss="log_loss"`
- `learning_rate=0.05`
- `max_iter=100`
- `max_leaf_nodes=7`
- `min_samples_leaf=50`
- `l2_regularization=1.0`
- `early_stopping=False`
- fixed `random_state=20261206` (the project seed).

No scaling. Apply fold-local median imputation only. Disabling early stopping avoids an internal random validation split and keeps the declared chronological fold as the only evaluation split. This is a deliberately small, regularized tree ensemble, not a hyperparameter tournament.

These configurations are fixed before inspecting Stage 4 OOS performance. Any later change requires a documented new research version, not a quiet adjustment to improve results.

## Data alignment and leakage controls

1. Read Stage 1/2 `target_dataset.parquet` and `feature_matrix.parquet`, plus Stage 3 `walk_forward_folds.csv`, `fold_assignments.csv`, and `baseline_oos_predictions.parquet`.
2. Reconstruct the Stage 3 fold plan from the same frozen inputs and defaults, then verify its manifest and exact train/purge/OOS memberships against the persisted Stage 3 artifacts. Fail closed on any mismatch. Do not silently regenerate a different split.
3. For each horizon, preserve the same target-row ordering used by Stage 3. Join features by formation date with a many-to-one validation; reject duplicate feature dates, missing required columns, duplicate target keys, or unmatched OOS rows.
4. Use only `fold.train_indices` for fitting and `fold.test_indices` for prediction. The training labels are already maturity-filtered by Stage 3 (`target_date < test_start`). Purged rows are never used for fitting or scoring.
5. Fit each imputer and scaler on that fold's training features only. Apply the fitted transform unchanged to OOS features. Never fit preprocessing on the full sample or concatenate train and test before fitting.
6. Keep invalid target labels out of both training and OOS scoring, as in Stage 3.
7. Assert that every model/specification emits exactly one prediction for every Stage 3 OOS key `(horizon, fold, date)`, and no other keys. All candidates share identical OOS observations within a horizon/fold.
8. Assert finite probabilities in [0,1], unique output keys, both target classes in each training fold, and successful model convergence. Fail closed rather than silently dropping a model/fold or replacing a failed model with a baseline.

## Baselines

Join the already frozen Stage 3 prevalence and sign-last-block baseline predictions onto the model prediction rows using `(horizon, fold, date)`. Verify exact key equality before writing.

- Prevalence is the fold-specific matured training-label share. It is the primary Brier Skill reference in Stage 5.
- Sign-last-block remains a simple directional benchmark. Its 0/1 probabilities are intentionally extreme; Stage 5 must not treat its log loss as comparable without an explicitly justified clipping convention. Directional metrics are the clean primary use for this hard-label benchmark.

Stage 4 does not recompute or alter either baseline.

## Output contract

Local, ignored machine outputs:

- `data/interim/panel_direction/model_predictions.parquet`: one row per model × feature spec × horizon × fold × OOS date. Include `date`, `target_date`, `horizon`, `fold`, `label_up`, `model_name`, `feature_spec`, `p_up_model`, `p_up_prevalence`, `p_up_sign_last_block`, and sign-baseline availability.
- `data/interim/panel_direction/model_fit_manifest.csv`: one row per fit, including model/spec/horizon/fold, train and OOS counts, training prevalence, positive/negative training counts, feature names, model configuration/version, and any fit warnings.
- A compact machine-readable run metadata file with code/config version, seed, input artifact identifiers (hashes where practical), timestamp, and sklearn version.

Human-readable report, pushed by the user after local execution:

- `docs/research/models/results/panel_direction/PANEL_DIRECTION_STAGE4_MODEL_REPORT.md`

The report records frozen model parameters, exact fit count, fold-level train/OOS sizes, feature missingness and imputation behavior, prediction coverage, probability validity, warnings, and artifact paths. It may show descriptive probability summaries, but must not rank/select models or claim statistical skill.

Raw Parquet/CSV outputs remain local and ignored. Only the Markdown report is committed by the user.

## Synthetic test requirements

- Frozen model/config family and parameters cannot drift silently.
- Stage 3 manifest and OOS key mismatch causes a hard failure.
- No train/test overlap; no purged row enters fit or scoring.
- Imputer/scaler statistics are learned from training rows only.
- Each candidate produces complete, unique, finite OOS probabilities on identical keys.
- Probabilities map to the positive class correctly.
- One-class training folds fail explicitly.
- Missing/all-missing training features fail explicitly.
- Repeated runs with the fixed seed/config produce identical predictions (within a strict numerical tolerance).
- Baseline joins preserve exact OOS row identity and values.

## Explicit non-goals

- No hyperparameter optimization, feature search, feature removal, or new interactions.
- No calibration model or probability post-processing in Stage 4.
- No standalone feature screening or IC gate.
- No p-values, confidence intervals, HAC/bootstrap inference, or multiplicity correction here; those belong to Stage 5.
- No threshold optimization and no economic/portfolio simulation.
- No model winner declaration based on Stage 4 descriptive output.

## Handoff to Stage 5

Stage 5 receives the untouched OOS probabilities and fold-specific baselines. Its primary comparison is Brier Skill versus the fold-specific prevalence baseline. It also evaluates log loss, calibration and directional diagnostics; uncertainty must respect serial dependence and overlapping forward labels. The inferential family is the full pre-specified 2 × 6 × 3 set, with the already-viewed EDA2 and Level 2 evidence separately acknowledged in research-wide interpretation. No economic evaluation is allowed before the Stage 5 statistical gate.
