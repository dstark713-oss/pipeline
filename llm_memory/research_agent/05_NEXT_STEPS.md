# Current Next Steps — Research Agent

Last updated: 2026-12-04

## Active track: Level 1 Stock Picking

### Stage 1 — Targets
Implemented and user-run previously. A/B/C targets: future relative return, future cross-sectional percentile, future TOP20 membership; horizons 5/20/60. Outputs remain local/ignored.

### Stage 2 — Features
Implemented; user reported successful build. Ten PIT-date ranked features are grouped for Stage 4:
- past_returns: five non-overlapping trailing-return blocks;
- cross_security: beta120 and residual returns 0–20 / 20–240;
- risk_control: sigma60;
- pit_liquidity: current PIT liquidity rank.
The frozen RS 240/60 reference rank is not an ML input. Activity surprise remains excluded after the DM-002 primary null result. Additional context, richer PIT rank history, and movement-magnitude/directional features are deferred; do not silently add them to this run.

### Stage 3 — Temporal Splits & Baselines
Implemented; user reported successful local generation:
- 5,496 sessions; initial 50%, four sequential 10% OOS folds, final 10% evaluation block;
- horizon-specific label maturity/purge for 5/20/60;
- frozen RS TOP10, 250 matched random TOP10 draws, equal-weight PIT TOP50.
Stage 3 report was committed by user at docs/research/models/results/stock_picking/LEVEL1_STAGE3_BASELINE_REVIEW.md.
Important: Stage 3 final block was already inspected in the baseline report. It is not a pristine untouched confirmation sample.

### Stage 4 — Model Training & Incremental Feature Value
**Design and code committed; local validation/run pending.** Canonical design:
docs/research/models/LEVEL1_STAGE4_MODEL_TRAINING_DESIGN_01.md

Research question: does a feature family improve the model's out-of-sample ranking / future-leader predictions? Standalone feature IC is diagnostic only, never a gate.

Protocol:
1. Run all A/B/C targets at H=5/20/60 separately.
2. Family-only models first.
3. Combined ten-feature pool.
4. Full-vs-family-ablation comparisons.
5. Six bounded two-family interaction tests using nonlinear trees.
6. Compact model ladder: Ridge / regularized logistic and shallow histogram gradient boosting.
7. Same complete-case PIT cohort for every spec; no imputation. Constant no-skill and frozen RS 240/60 external-score baselines are evaluated on the same rows; RS is not an ML input.
8. Existing expanding folds and horizon-specific train-label maturity; fit all scalers inside train.
9. Metrics by date: A/B Spearman and top-10 target lift; C AP, ROC-AUC, log loss, top-10 precision.
10. Paired date-level deltas are persisted for full-vs-ablation and pair-vs-best-single comparisons; positive values favor the richer specification; combined ML vs frozen RS is also paired on the same dates.
11. No statistical-significance or economic-portfolio claims at this stage.

Commands from repository root (PowerShell):
```powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.stock_picking.tests.test_splits scripts.experiments.stock_picking.tests.test_baselines scripts.experiments.stock_picking.tests.test_baseline_review scripts.experiments.stock_picking.tests.test_model_training -v
python -m scripts.experiments.stock_picking.cli.train_models
python -m scripts.experiments.stock_picking.cli.review_models
```

Stage 4 reads only existing Stage 1–3 Parquets. It does not rebuild EDA, panel, adjusted DB, or SQLite. Machine outputs stay local under data/interim/stock_picking/models/ (daily metrics, summary, combined predictions, incremental_comparisons.parquet); commit the generated Markdown review only after inspecting it. Do not upload Parquets into chat.

### After Stage 4
Review family-level and conditional contributions across all four OOS folds. Do not pick a family based on one fold or a family-only score. Then design the separate dependence-aware statistical inference / multiplicity gate and economic TOP10 portfolio evaluation. Do not jump to Level 2 market regime or Level 3 sizing.

No monolithic run.py. Research-agent technical memory belongs only in pipeline/llm_memory/research_agent; never put research checkpoints in biz.
