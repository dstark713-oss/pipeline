# Level 1 stock-picking experiment
Stage 1 constructs labels, Stage 2 features, Stage 3 temporal split manifests and fixed baseline outcomes. No source panel rebuild, EDA rerun, MOEX ISS request, SQLite write, model fit or portfolio-path evaluation is performed.

Commands:
```bash
python -m scripts.experiments.stock_picking.cli.targets --build
python -m scripts.experiments.stock_picking.cli.features --build
python -m scripts.experiments.stock_picking.cli.splits
python -m scripts.experiments.stock_picking.cli.baselines
python -m scripts.experiments.stock_picking.cli.review_baselines
python -m unittest scripts.experiments.stock_picking.tests.test_splits scripts.experiments.stock_picking.tests.test_baselines scripts.experiments.stock_picking.tests.test_baseline_review -v
```
Machine-readable outputs remain local under data/interim/stock_picking/{splits,baselines}. The review CLI reads only the required Parquet columns and writes the compact human-readable report to docs/research/models/results/stock_picking/LEVEL1_STAGE3_BASELINE_REVIEW.md. Commit that report for review; do not commit the Parquet artifacts or ask the user to upload generated datasets into chat. The report is descriptive only and does not perform significance tests.
