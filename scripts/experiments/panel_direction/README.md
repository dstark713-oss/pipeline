# Panel Direction — Dataset and validation stages

## Stage 1/2 — Build targets and features

Builds fixed-formation-cohort forward adjusted-price targets and a date-level feature matrix. It does not train models or evaluate predictive/economic performance.

Run from repository root (PowerShell):

```powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.panel_direction.tests.test_targets scripts.experiments.panel_direction.tests.test_features -v
python -m scripts.experiments.panel_direction.run
```

Inputs are the established read-only adjusted-price SQLite database and PIT TOP50 membership Parquet. No dataset rebuild or broad data audit is performed.

Local machine outputs:
- `data/interim/panel_direction/target_dataset.parquet`
- `data/interim/panel_direction/feature_matrix.parquet`
- `data/interim/panel_direction/feature_audit.csv`
- `data/interim/panel_direction/run_metadata.json`

Human report:
- `docs/research/models/results/panel_direction/PANEL_DIRECTION_STAGE1_2_DATASET_REPORT.md`

The target is adjusted-price-only, not guaranteed total return. The formation-date PIT cohort is fixed; target is the equal-weight arithmetic mean of valid constituent simple returns, retained only with at least 80% endpoint coverage. Missing constituent returns are not imputed; valid names are renormalized. This limitation is recorded in every target row.

## Stage 3 — Validation infrastructure only

Stage 3 creates chronological expanding walk-forward folds and OOS baseline predictions. It does not train Logistic Regression or Gradient Boosting, does not run significance tests and does not evaluate economics.

After Stage 1/2 has been run locally, execute:

```powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.panel_direction.tests.test_validation -v
python -m scripts.experiments.panel_direction.run_validation
```

Defaults:
- Initial training history: 50% of formation dates.
- Sequential OOS block size: 10% of formation dates.
- Separate fold schedule for H=5, H=20 and H=60.
- Training labels must mature strictly before the first OOS formation date (`target_date < test_start`), purging at least H formation sessions.
- No shuffle; expanding training window and non-overlapping sequential OOS blocks.

Baselines:
- Prevalence probability estimated from matured training labels only.
- Sign-last-block baseline uses the sign of the latest completed R(0,5) block. Missing R(0,5) falls back to training prevalence.

Frozen model comparison family for the next stage:
- Logistic Regression and Gradient Boosting, both run on each of Core, Core + DD240, Core + B20, Core + DownShare60, Core + QS20 and Core + rho60.
- Same 6 specifications × 2 algorithms × 3 horizons; no extra combinations or tuning.
- Learned preprocessing is fit within each training fold only.

Local Stage 3 outputs:
- `data/interim/panel_direction/validation/walk_forward_folds.csv`
- `data/interim/panel_direction/validation/fold_assignments.csv` (exact train/purge/OOS date membership)
- `data/interim/panel_direction/validation/baseline_oos_predictions.parquet`

Human report to push:
- `docs/research/models/results/panel_direction/PANEL_DIRECTION_STAGE3_VALIDATION_REPORT.md`

Do not commit raw Parquet/SQLite outputs. Push only the generated Markdown report. Research Agent reviews it before Stage 4 model training.


## Stage 4 — Frozen model training and OOS probabilities

Stage 4 consumes the Stage 1/2 datasets and the persisted Stage 3 validation artifacts. Before fitting, it reconstructs Stage 3 and verifies the fold manifest, exact date-level train/purge/OOS assignments, and baseline predictions. Any mismatch fails closed.

The frozen run performs exactly 180 fits: 2 algorithms × 6 feature specifications × 3 horizons × 5 folds. Logistic Regression and HistGradientBoostingClassifier use the fixed parameters in modeling.py. All imputation and scaling are fit within each training fold only. No tuning, calibration, model selection, significance testing, or economic evaluation occurs here.

Run from repository root (PowerShell):

```powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.panel_direction.tests.test_modeling -v
python -m scripts.experiments.panel_direction.run_stage4
```

Local, ignored outputs:
- `data/interim/panel_direction/model_predictions.parquet`
- `data/interim/panel_direction/model_fit_manifest.csv`
- `data/interim/panel_direction/stage4_run_metadata.json`

Human report to push:
- `docs/research/models/results/panel_direction/PANEL_DIRECTION_STAGE4_MODEL_REPORT.md`

The report is an execution and artifact-integrity record only. Do not interpret descriptive probabilities as evidence of predictive skill. Stage 5 owns Brier Skill, log loss, calibration, dependence-aware inference and multiplicity correction. Raw machine outputs remain local and ignored.


## Stage 5 — Statistical inference and predictive-skill gate

Stage 5 reads only the frozen Stage 4 `model_predictions.parquet`. It validates the complete 36-comparison family, identical OOS keys and labels, shared baseline values, five folds per horizon, unique rows and finite probabilities. It does not retrain models or alter predictions.

Frozen inference:
- Primary metric: Brier Skill against the fold-specific matured-training prevalence baseline.
- Paired loss improvement is prevalence Brier loss minus model Brier loss; positive favors the model.
- Newey-West/HAC primary lag 59, with predeclared sensitivity lags 119 and 239.
- Circular moving-block bootstrap within each fold, 1,000 replicates and block lengths 60/120/240.
- Holm family-wise correction across all 36 one-sided primary HAC tests.
- A candidate clears only if Holm-adjusted p < 0.05, primary HAC 95% lower bound is positive, all three bootstrap Brier Skill lower bounds are positive, at least 4/5 folds improve, and every leave-one-fold-out estimate remains positive.
- Log loss, ROC-AUC, accuracy, balanced accuracy and calibration-in-the-large are diagnostics only. Sign-last-block is descriptive, not a second significance family.

Run from repository root (PowerShell):

```powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.panel_direction.tests.test_inference -v
python -m scripts.experiments.panel_direction.run_stage5
```

Required input: existing `data/interim/panel_direction/model_predictions.parquet`. If it is missing, stop and resolve the Stage 4 local run; do not rebuild earlier stages automatically.

Local, ignored outputs:
- `data/interim/panel_direction/inference/stage5_comparison_results.csv`
- `data/interim/panel_direction/inference/stage5_fold_results.csv`
- `data/interim/panel_direction/inference/stage5_bootstrap_sensitivity.csv`
- `data/interim/panel_direction/inference/stage5_run_metadata.json`

Human report to push:
- `docs/research/models/results/panel_direction/PANEL_DIRECTION_STAGE5_INFERENCE_REPORT.md`

Push only the Markdown report. No economic evaluation is permitted unless at least one candidate clears the predeclared statistical gate. A pass authorizes design of the full RS Ridge TOP10 × panel-direction × exposure-orchestrator economic test only, never a standalone classifier backtest.


## Trend × Volatility Gate — one frozen conditional-return test

This is a separate, single-hypothesis regime test after the panel-direction ML branch was closed. It does not use model predictions, Ridge rankings, portfolio weights, or trading simulation.

Frozen design: `docs/research/models/TREND_VOLATILITY_GATE_DESIGN_01.md`.

Signal:
- Trailing 20-session compounded return of the daily equal-weight PIT TOP50 panel series; at least 16 valid daily observations.
- Existing Stage 1/2 `v20_60` volatility ratio.
- Stress threshold is the 80th percentile of the previous 756 trading-session ratios; current date excluded and all 756 observations required.
- Risk-on iff trend20 > 0 and v20_60 <= prior q80; otherwise Risk-off when signal inputs are available. Missing signal inputs remain unavailable.

Outcome: existing H=20 forward adjusted-price return for the fixed formation-date PIT TOP50 cohort, with the established >=80% endpoint coverage rule. The signal's trailing daily reconstituted PIT panel and the forward fixed-cohort outcome are intentionally distinguished in the report.

Inference:
- One primary estimand: mean forward H20 return in Risk-on minus Risk-off.
- HAC/Newey-West lag 59; circular moving-block bootstrap, 1,000 replicates, block lengths 60/120/240.
- Four chronological periods and leave-one-period-out stability diagnostics.
- Gate requires positive effect, positive HAC 95% lower bound, one-sided p < .05, positive bootstrap lower bounds at all block lengths, at least 3/4 positive periods (all estimable), all positive leave-one-period-out estimates, and at least 100 observations per state.
- No Holm correction: there is exactly one pre-registered primary hypothesis. No other horizons, thresholds or state definitions are searched.

Run from repository root (PowerShell):

```powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.panel_direction.tests.test_regime_gate -v
python -m scripts.experiments.panel_direction.run_trend_volatility_gate
```

Required existing local inputs:
- `data/interim/panel_direction/target_dataset.parquet`
- `data/interim/panel_direction/feature_matrix.parquet`
- Existing read-only adjusted-price SQLite database and PIT TOP50 membership Parquet.

The runner does not rebuild Stage 1/2 datasets or modify SQLite. Local outputs are ignored under `data/interim/panel_direction/trend_volatility/`. Push only the generated report:
`docs/research/models/results/panel_direction/TREND_VOLATILITY_GATE_STATISTICAL_REPORT.md`.

No portfolio simulation or trading rule is included. A statistical pass only authorizes designing a separate full Ridge TOP10 × state-gate × exposure economic evaluation.
