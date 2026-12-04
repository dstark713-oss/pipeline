# Current Next Steps — Research Agent

Last updated: 2026-12-04

## Active track: Level 1 Stock Picking

### Stage 3 — Temporal Splits & Baselines
**Artifact builders completed locally by user on 2026-12-04.** Splits: 5,496 sessions (2,748 initial history, 2,198 across four OOS folds, 550 final lockbox). Baselines: 32,976 selector rows and 4,122,000 random-draw rows; 250 matched draws/date, seed 20261204. These are build counts, not performance results.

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
python -m scripts.experiments.stock_picking.cli.review_baselines
```
Baseline builder consumes existing Stage1 targets and Stage2 features; run their build commands first only if their local Parquets are absent. Baseline implementation was optimized in commits edb1cfef06b5c4e033e286f6079d05971a142825, 1cab94cf19b8d7d00e6dea0acab8f8100a793754 and d6fad6c6f99c550fe099fed31bb90a8934f4177d: each date's deterministic 250 random selections are generated once and reused across H=5/20/60; output is written in bounded 100-date batches to Parquet row groups; progress prints every batch. Outputs stay under data/interim/stock_picking/{splits,baselines} and are not committed. User has confirmed successful local execution of splits and baselines CLIs. Synthetic tests have not yet been confirmed by user. The generated Parquets are local/ignored and no empirical baseline comparison has yet been reviewed.

Next action: run `review_baselines` to generate and commit `docs/research/models/results/stock_picking/LEVEL1_STAGE3_BASELINE_REVIEW.md`; inspect RS vs matched random and equal-weight PIT TOP50 by fold/horizon, with lockbox kept separate. The review is descriptive and must not claim significance. Only after inspecting that report design Stage 4 model evaluation; no model training before the evaluation protocol is agreed. No monolithic run.py.


## 2026-12-04 | Stage 3 baseline review unit correction

User ran the Stage 3 split/baseline builders successfully and executed the review test suite. Seven tests passed; `test_fold_summary_and_random_reference` exposed a units bug: paired RS-minus-random differences were stored in columns named `_bp` while still in decimal-return units. Corrected both relative and raw paired differences by multiplying the date-paired mean difference by 10,000. Added an explicit synthetic assertion for both fields. Commits: 3070aac09dcb5793af883de70c11c3df521dfbca and eca9ed90c2f54c2ad541bf78a5dd68773b9b39bc. User-side rerun remains pending; do not claim tests pass yet. Once tests pass, run `python -m scripts.experiments.stock_picking.cli.review_baselines` and inspect the generated Markdown report. No Stage 4 model design until empirical Stage 3 baselines have been reviewed; keep final lockbox separate.
