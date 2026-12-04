# Level 1 Stage 2 — Feature Engineering execution record

**Status:** implementation committed; synthetic unit tests executed  
**Stage:** Price & Market Baseline v1

## Implementation

- features.py: strict adjacent-return construction, lagged-PIT LOO benchmark, rolling blocks, beta, residuals, sigma, per-date ranks, and frozen RS 240/60 reference rank.
- feature_data.py: targeted read-only historical input loading from the existing panel and adjusted database.
- cli/features.py: standalone validation/build entry point.
- tests/test_features.py: synthetic leakage, key, ranking, and missingness tests.
- Outputs are written to data/interim/stock_picking/features/; generated data is not committed.

## Synthetic verification

Five isolated synthetic unit tests passed: one-to-one PIT keys and ten features/reference; rank bounds; future-price perturbation invariance; strict complete-window missingness; and invariance to future panel entrants.

This is not a run against the user's local MOEX panel/database. Full feature build and CLI validation must be run locally after pull; no real-data output counts or performance claims are recorded.

## Local commands

~~~bash
git pull --ff-only origin main
python -m unittest scripts.experiments.stock_picking.tests.test_features -v
python -m scripts.experiments.stock_picking.cli.features --validate
python -m scripts.experiments.stock_picking.cli.features --build
~~~

Expected files:
- data/interim/stock_picking/features/level1_features.parquet
- data/interim/stock_picking/features/run_metadata.json

No targets changed, training, temporal split, baseline evaluation, EDA, panel rebuild, SQLite write, or data audit performed. DM-002 was not rerun.
