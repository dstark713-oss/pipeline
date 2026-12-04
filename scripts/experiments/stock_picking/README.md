# Level 1 stock-picking experiment

Staged pipeline:
- Stage 1 constructs A/B/C targets.
- Stage 2 builds the ten-feature PIT matrix.
- Stage 3 creates temporal split manifests and fixed baseline outcomes.
- Stage 4 trains compact linear and nonlinear models, then tests family-level and conditional incremental value.

Run from repository root:
```bash
python -m scripts.experiments.stock_picking.cli.targets --build
python -m scripts.experiments.stock_picking.cli.features --build
python -m scripts.experiments.stock_picking.cli.splits
python -m scripts.experiments.stock_picking.cli.baselines
python -m scripts.experiments.stock_picking.cli.review_baselines
python -m unittest scripts.experiments.stock_picking.tests.test_splits scripts.experiments.stock_picking.tests.test_baselines scripts.experiments.stock_picking.tests.test_baseline_review scripts.experiments.stock_picking.tests.test_model_training -v
python -m scripts.experiments.stock_picking.cli.train_models
python -m scripts.experiments.stock_picking.cli.review_models
```

Stage 4 reads the existing Stage 1–3 Parquets only. It does not rebuild the source panel, rerun EDA, call MOEX ISS, write SQLite, impute missing features, or run portfolio-path optimization. The family-only models are evaluated first; combined-pool, leave-one-family-out and bounded two-family nonlinear joint-information tests follow. All model specifications share the same complete-case cohort. A constant no-skill baseline and the frozen RS 240/60 rank are scored on the same rows; RS remains external and is not an ML input.

Machine outputs remain local and ignored under data/interim/stock_picking/models/: date-level metrics, fold summaries, full-model OOS predictions, paired incremental comparisons (full vs ablation, pair vs best single-family, combined ML vs frozen RS) and run metadata. The human-readable review is written to docs/research/models/results/stock_picking/LEVEL1_STAGE4_MODEL_REVIEW.md; commit it only after local execution and inspection. Do not commit generated Parquets or ask the user to upload them into chat.

The Stage 3 final block is evaluated after the protocol is frozen, but it is not an untouched confirmation set because baseline outcomes for that period were already inspected. Statistical inference and economic TOP10 portfolio evaluation are separate follow-on stages. Publishing code does not imply local tests or full-data execution.
