# Level 1 stock-picking experiment
Stage 1 constructs labels, Stage 2 features, Stage 3 temporal split manifests and fixed baseline outcomes. No source panel rebuild, EDA rerun, MOEX ISS request, SQLite write, model fit or portfolio-path evaluation is performed.

Commands:
```bash
python -m scripts.experiments.stock_picking.cli.targets --build
python -m scripts.experiments.stock_picking.cli.features --build
python -m scripts.experiments.stock_picking.cli.splits
python -m scripts.experiments.stock_picking.cli.baselines
python -m unittest scripts.experiments.stock_picking.tests.test_splits scripts.experiments.stock_picking.tests.test_baselines -v
```
Outputs remain local under data/interim/stock_picking/{splits,baselines}. Human-readable research conclusions and specs belong in docs; machine-readable outputs in data. Do not ask the user to upload generated datasets into chat.
