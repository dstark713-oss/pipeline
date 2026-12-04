# Level 1 Stage 5 — Dependence-Aware Inference & Selection Control

**Status:** approved implementation design, 2026-12-04  
**Scope:** Level 1 selector inference only.

## Purpose
Stage 4 produced exploratory evidence that combined Ridge / Target B improves Top-10 lift over frozen RS 240/60 at H=20 and H=60. Stage 5 tests whether this survives serial-dependence-aware uncertainty and correction for the full model-selection search. No features, targets, models, thresholds, or portfolio simulations are added.

## Frozen hypotheses
### Combined model versus frozen RS
- Endpoint: paired date-level top10_lift_over_cohort delta.
- Full comparison family: all 18 combinations of targets A/B/C × horizons 5/20/60 × Ridge/HGB.
- Target B + Ridge H=20/H=60 are the substantive candidates, but are corrected within all 18 tests.
- Positive delta favors combined ML. Frozen RS remains external, never an ML input.

### Conditional feature-family contribution
- Compare combined model against each family ablation.
- Four feature families × nine target/horizon tasks × two algorithms = 72 tests.
- Holm correction is separate from the primary 18-test family.
- Positive delta favors the full model; this is conditional predictive contribution, not causal importance.

## Data and sample
Read only data/interim/stock_picking/models/daily_model_metrics.parquet.
- Evaluation unit: formation date, never individual securities.
- Include exactly wf1–wf4.
- Exclude final_lockbox, whose period was already inspected in the Stage 3 baseline review.
- Reconstruct paired date-level deltas from same-fold, same-date rows. Do not treat fold-level averages as observations.
- Fail closed if any required comparison is missing or lacks one of the four OOS folds.
- No EDA, PIT panel, adjusted-price DB, SQLite, targets, features, or model rebuild.

## Inference
### Newey-West HAC
- Ordered date-level mean paired delta.
- Bartlett/Newey-West maximum lag: 299.
- Report N, mean, HAC standard error, t statistic, two-sided p-value and 95% CI.

### Moving-block bootstrap sensitivity
- Sample moving blocks independently within each chronological fold; blocks never cross fold boundaries.
- Block lengths: 120, 240, 300 sessions.
- 1,000 replicates per comparison and block length, deterministic seed rooted at 20261204.
- Report percentile 95% intervals, bootstrap mean, share of bootstrap means at or below zero, and approximate effective block count.
- Long blocks leave few effective chunks; bootstrap is a sensitivity analysis, not a way to manufacture independent histories.

### Multiplicity
- Holm correction over all 18 combined-vs-RS Top-10-lift tests.
- Separate Holm correction over all 72 full-vs-ablation Top-10-lift tests.
- Secondary metrics remain descriptive and do not generate post-hoc confirmatory claims.

## Decision rules
A selector horizon passes only if:
1. Pooled mean delta is positive.
2. HAC(299) two-sided 95% CI lower bound is positive.
3. Holm-adjusted p-value within the 18-test family is below 0.05.
4. The 300-session bootstrap point estimate is positive; all block-length intervals and non-positive shares are reported as sensitivity.
5. At least three of four fold means are positive.
6. Every leave-one-fold-out pooled mean remains positive.

H=20 and H=60 are judged separately. Failure to clear the gate is inconclusive unless the pooled mean itself is non-positive.

A feature family is supported only if its full-minus-ablation Top-10-lift mean is positive, survives the 72-test Holm correction, at least three fold means are positive, and all leave-one-fold-out pooled means remain positive.

## Implementation and outputs
Code:
- scripts/experiments/stock_picking/inference.py
- scripts/experiments/stock_picking/cli/infer_models.py
- scripts/experiments/stock_picking/tests/test_inference.py

Local ignored outputs under data/interim/stock_picking/inference/:
- inference_summary.parquet
- paired_date_deltas.parquet
- block_bootstrap_sensitivity.parquet
- run_metadata.json

Human-readable report:
docs/research/models/results/stock_picking/LEVEL1_STAGE5_INFERENCE_REVIEW.md

## Research sequence after selector inference
1. Level 1 — Selector: establish whether the model ranks future relative winners robustly.
2. Level 2 — Market regime: determine when selector quality changes across market conditions. No portfolio simulation.
3. Level 3 — Sizing: determine how risk allocation should respond to selector output and regime. No full portfolio test.
4. Portfolio evaluation: only after Levels 1–3 are researched and frozen, separately design and approve an economic portfolio test.

Stage 5 authorizes only Level 1 inference. It does not authorize Level 2/3 implementation or portfolio testing.

## Execution
Run from repository root in PowerShell:
\`\`\`powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.stock_picking.tests.test_inference -v
python -m scripts.experiments.stock_picking.cli.infer_models
\`\`\`
The command requires the existing Stage 4 daily_model_metrics.parquet. If absent, do not rebuild earlier stages automatically; first verify the Stage 4 run is present locally.

After execution, inspect and commit only the Markdown report. Do not commit machine-readable Parquets or metadata.
