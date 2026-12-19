# H6 Phase 2 — Elastic Net linear layer

Phase 2 is implemented as a modular package. It does not modify the Phase 1 Matching implementation and does not start Phase 3.

## Module map

- `data.py`: read-only SQLite access, canonical decision dates, fixed target/source universe, future labels. Treasury yield markers are converted to basis-point changes.
- `features.py`: NumPy precomputation and vectorized PIT panel/forward-label assembly, exact-interval cross-market alignment, continuity-safe rolling statistics, feature provenance registry.
- `availability.py`: fold-local 80% per-feature coverage and 80% complete-case row gates. No imputation.
- `model.py`: train-only robust scaling, Elastic Net Logistic Regression, purged chronological inner selection with the one-SE anchor rule, train-fold climatology.
- `walk_forward.py`: monthly expanding outer folds, horizon purge, OOS probability records and leakage assertion.
- `metrics.py`: descriptive probability metrics, binary comparison against Phase 1 Matching on exact shared dates, human-readable report.
- `runner.py`: end-to-end orchestration and machine-readable outputs.
- `run_linear.py`: command-line entry point.
- `tests/`: isolated tests for features, availability, model primitives, purging and leakage.

The modules are intentionally split by responsibility. Do not merge them into one script or move them into the parent `global_macro_research` directory.

## Run locally

First run the focused unit suite:

~~~powershell
python -m unittest discover -s scripts/global_macro_research/h6/linear/tests -v
~~~

Then run the Phase 2 experiment:

~~~powershell
python -m scripts.global_macro_research.h6.linear.run_linear
~~~

The processed and decision-panel SQLite databases are read-only.

## Outputs

Machine-readable artifacts are written to:

`data/gm_dataset/h6_linear/`

- `linear_oos_predictions.csv`
- `linear_metrics.csv`
- `matching_direction_comparison.csv`
- `fold_status.csv`
- `feature_availability.csv`
- `feature_registry.csv`
- `run_metadata.json`

The human-readable local execution report is written to:

`docs/research/global_macro_trading/reports/h6_phase2_linear_report.md`

Do not commit generated CSV/JSON outputs. Review the Markdown report and provide it for research interpretation. Phase 2 remains open until the user-run tests and experiment are reviewed. Phase 3 remains locked.
