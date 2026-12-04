# Level 1 stock-picking experiment

Stage 1 constructs targets only. It reads the existing PIT TOP50 panel and performs a targeted read-only lookup of future adjusted prices for the formation-date cohort, including securities that leave TOP50 after formation.

No panel rebuild, EDA rerun, MOEX ISS request, SQLite write, feature generation, temporal split, baseline, or model training occurs in this stage.

## Commands

From repository root:

```bash
python -m scripts.experiments.stock_picking.cli.targets --validate
python -m scripts.experiments.stock_picking.cli.targets --build
python -m unittest scripts.experiments.stock_picking.tests.test_targets -v
```

Outputs:
- `data/interim/stock_picking/targets/level1_targets.parquet`
- `data/interim/stock_picking/targets/run_metadata.json`

Target rows retain unavailable outcomes and report their status. A/B/C labels are defined in `docs/research/models/LEVEL1_STAGE1_TARGETS_IMPLEMENTATION.md`.
