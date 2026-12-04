# Level 1 stock-picking experiment

Stage 1 constructs targets from the existing PIT TOP50 panel and performs targeted read-only future adjusted-price lookups, including securities that leave TOP50 after formation.

Stage 2 independently constructs the approved Price & Market Baseline features from the same existing PIT panel and read-only adjusted-price source. It does not consume target labels.

No panel rebuild, EDA rerun, MOEX ISS request, SQLite write, temporal split, baseline, or model training occurs in either construction stage.

## Commands

~~~bash
python -m scripts.experiments.stock_picking.cli.targets --validate
python -m scripts.experiments.stock_picking.cli.targets --build
python -m unittest scripts.experiments.stock_picking.tests.test_targets -v

python -m scripts.experiments.stock_picking.cli.features --validate
python -m scripts.experiments.stock_picking.cli.features --build
python -m unittest scripts.experiments.stock_picking.tests.test_features -v
~~~

Target outputs:
- data/interim/stock_picking/targets/level1_targets.parquet
- data/interim/stock_picking/targets/run_metadata.json

Feature outputs:
- data/interim/stock_picking/features/level1_features.parquet
- data/interim/stock_picking/features/run_metadata.json

Target contract: docs/research/models/LEVEL1_STAGE1_TARGETS_IMPLEMENTATION.md.
Feature contract: docs/research/models/LEVEL1_STAGE2_FEATURES_DESIGN.md.

## Research workflow and storage rules

- Human-readable decisions, conclusions, execution records, and agent instructions belong in docs/.
- Machine-readable artifacts belong in the relevant data/ subdirectory.
- Do not ask the user to upload generated artifacts into chat; the pipeline should consume them from data/.
- Do not create standalone inventory or generic data-quality-audit phases. Inspect only what is needed for the current approved step.
