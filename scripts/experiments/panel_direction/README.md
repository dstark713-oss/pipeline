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
