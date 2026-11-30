# DM-001 falsification modules

Run from the repository root:

    python scripts/experiments/dm001/falsifications/run_falsifications.py

Optional overrides:

    python scripts/experiments/dm001/falsifications/run_falsifications.py \
      --db data/processed/moex_daily_adjusted.sqlite \
      --membership data/processed/top50/top50_membership.parquet \
      --primary-daily data/interim/dm001/daily_statistics.csv \
      --bootstrap-reps 2000

The runner executes only F1, F2, and F5. F5 requires the primary DM-001 experiment to have been run first.

## Structure

- common.py: shared PIT membership and adjusted-price loading.
- f1_future_attrition.py: future outcome availability and missingness diagnostics.
- f2_pit_selection.py: signal association by PIT trailing-VALUE rank bands.
- f5_inference_sensitivity.py: longer HAC bandwidths and circular block-bootstrap lengths.
- run_falsifications.py: single entry point.

The modules are intentionally separate. The runner is orchestration only; calculations live in their own modules.

## Outputs

Machine data:
data/interim/dm001/falsifications/

Human-readable report:
docs/research/hypothesis_research/results/dm001/falsifications/DM001_FALSIFICATION_REPORT.md

The F1 security/date panel is Parquet. Detailed F1/F2/F5 tables and run metadata are stored under the machine-data directory. No raw or machine-scale tables are written into docs/.

The source SQLite database is opened read-only. No input dataset is rebuilt or modified.

Do not interpret code publication as evidence of execution. After running locally, inspect run metadata, the generated report, and detailed machine outputs.
