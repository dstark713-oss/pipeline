# Panel Direction — Stage 1/2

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

After running, push the generated Markdown report. Do not commit raw Parquet/SQLite files. The Research Agent reviews that report before Stage 3.

Target is adjusted-price-only, not guaranteed total return. The formation-date PIT cohort is fixed; target is the equal-weight arithmetic mean of valid constituent simple returns, retained only with at least 80% endpoint coverage. Missing constituent returns are not imputed; valid names are renormalized. This limitation is recorded in every target row.
