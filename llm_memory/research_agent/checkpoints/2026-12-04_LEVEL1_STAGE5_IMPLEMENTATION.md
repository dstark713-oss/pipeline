# 2026-12-04 — Level 1 Stage 5 implementation checkpoint

## User decision
Stage 5 implementation approved. Explicit correction: do not run a portfolio test after selector inference. Required sequence:
1. Level 1 selector
2. Level 2 market regime
3. Level 3 sizing
4. Portfolio evaluation only after the first three levels are researched and frozen.

## Stage 5 implementation
- Source: Stage 4 local daily metrics only: data/interim/stock_picking/models/daily_model_metrics.parquet.
- Confirmatory folds: wf1–wf4. Exclude final_lockbox because Stage 3 baseline review already inspected that period.
- Primary comparisons: 18 combined-vs-frozen-RS Top-10-lift tests (A/B/C × H5/20/60 × Ridge/HGB), Holm correction.
- Secondary comparisons: 72 full-vs-family-ablation Top-10-lift tests (4 families × 9 target/horizon tasks × 2 algorithms), separate Holm correction.
- Inference: Newey-West/HAC lag 299; moving-block bootstrap within folds at 120/240/300 sessions, 1,000 replicates.
- Date is the inference unit; no security-level pseudo-replication.
- No new features, targets, model training, hyperparameter search, lockbox tuning, portfolio metrics or portfolio simulation.
- Local outputs: data/interim/stock_picking/inference/.
- Human report: docs/research/models/results/stock_picking/LEVEL1_STAGE5_INFERENCE_REVIEW.md.

## Code
- scripts/experiments/stock_picking/inference.py
- scripts/experiments/stock_picking/cli/infer_models.py
- scripts/experiments/stock_picking/tests/test_inference.py

## Run from repository root (PowerShell)
```powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.stock_picking.tests.test_inference -v
python -m scripts.experiments.stock_picking.cli.infer_models
```

Required local input is the Stage 4 daily_model_metrics.parquet. If absent, verify Stage 4 local artifacts; do not rebuild earlier stages automatically.

Code was published but not executed by the assistant. User-side test and full-data inference run are pending. Do not claim test success until the user runs them and shares/pushes the report.
