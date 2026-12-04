# Current Next Steps — Research Agent

Last updated: 2026-12-04

## Active track: Level 1 Stock Picking

### Stage 3 — Temporal Splits & Baselines
**Implementation committed** in `ca2a04aad521d0209a636fcb029d3c1400dd152c`; awaiting user's local run of synthetic tests and artifact builders.

Implemented modules:
- `scripts/experiments/stock_picking/splits.py`
- `baselines.py`
- `cli/splits.py`
- `cli/baselines.py`
- `tests/test_splits.py`, `tests/test_baselines.py`
- design: `docs/research/models/LEVEL1_STAGE3_TEMPORAL_SPLITS_DESIGN.md`

Protocol: session-date grouped chronology; 50% initial history, four sequential 10% OOS folds, final 10% lockbox. Train labels mature strictly before each test block, with horizon-specific 5/20/60 purge. Frozen RS reference TOP10, 250 matched random TOP10 draws (seed 20261204), and equal-weight PIT cohort baseline. No portfolio path metrics or significance claims.

Local run commands:
```powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.stock_picking.tests.test_splits scripts.experiments.stock_picking.tests.test_baselines -v
python -m scripts.experiments.stock_picking.cli.splits
python -m scripts.experiments.stock_picking.cli.baselines
```
Baseline builder consumes existing Stage1 targets and Stage2 features; run their build commands first only if their local Parquets are absent. Outputs stay under data/interim/stock_picking/{splits,baselines} and are not committed. Report local runtime/output row counts and any failures; no upload needed.

Next research-design stage is not pre-approved. Review Stage3 local results and agree evaluation metrics/model protocol before implementing model training. No monolithic run.py.
