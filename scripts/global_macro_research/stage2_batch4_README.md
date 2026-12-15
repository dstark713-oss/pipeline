# Stage 2 / Batch 4 — P4 focused Data Gate and OOS experiment

Frozen scope: \`docs/research/global_macro_trading/designs/stage2_p4_frozen_design.md\`.

## 1. Focused Data Gate

Run from repository root:

\`\`\`powershell
python -m unittest scripts.global_macro_research.tests.test_stage2_batch4_data_gate -v
python -m scripts.global_macro_research.stage2_batch4_data_gate
\`\`\`

Inspect:
- \`docs/research/global_macro_trading/reports/stage2_batch4_data_gate.md\`
- \`data/gm_dataset/stage2_batch4/stage2_batch4_data_gate.json\`

The read-only gate uses only IMOEX, Brent (\`BRENT_FUT_YAHOO\`), CNY/RUB (\`CNYRUB_TOM\`) and RGBI. It checks processed/panel lineage, usable coverage, continuity, exact common source interval start/end, the three-calendar-day freshness cap, RGBI H1/H5/H20 history and forward-target coverage, and monthly H5 OOS availability after the 756-observation nested-residual minimum and full target-end purge.

All automatic checks passing produces \`REVIEW_REQUIRED\`, not automatic \`PASS\`: the frozen design does not set a numerical minimum for adequate matched H5 OOS coverage. Review the monthly fold counts. Only after owner review may \`gate_status\` be manually changed to \`PASS\` in the local JSON. The experiment refuses to run unless that status is \`PASS\` and the current database fingerprints match the gate. \`PASS\` means data readiness only.

## 2. P4 experiment

After the owner has reviewed the gate and manually set local JSON \`gate_status\` to \`PASS\`, run:

\`\`\`powershell
python -m unittest scripts.global_macro_research.tests.test_stage2_batch4_p4_experiment -v
python -m scripts.global_macro_research.stage2_batch4_p4_experiment
\`\`\`

The runner:
- builds exact common source intervals for IMOEX, Brent and CNY/RUB;
- estimates each IMOEX residual with expanding OLS using only strictly prior common intervals (minimum 756);
- makes the residual available only after its source interval closes and uses the latest interval strictly before each decision date, with maximum feature age 3 days;
- uses RGBI trailing H1/H5/H20 plus contemporaneous Brent and CNY/RUB returns as baseline;
- adds only the lagged PIT IMOEX residual in the extended model;
- runs monthly expanding walk-forward, minimum 756 complete-case training rows, full target-end purge and matched OOS dates;
- evaluates H5 as the single confirmatory primary (MDE 1%) and H20 as secondary only;
- computes paired circular moving-block bootstrap on the full decision calendar (9,999 repetitions, 40 calendar-day blocks, seed 29);
- writes annual and five-year stability diagnostics. A statistical H5 pass remains pending stability review; it is not automatically labelled SURVIVED.

Outputs remain local:
- \`docs/research/global_macro_trading/reports/stage2_batch4_p4_results.md\`
- \`data/gm_dataset/stage2_batch4/p4/feature_target_panel.csv\`
- \`data/gm_dataset/stage2_batch4/p4/oos_predictions.csv\`
- \`data/gm_dataset/stage2_batch4/p4/fold_log.csv\`
- \`data/gm_dataset/stage2_batch4/p4/oos_metrics.csv\`
- \`data/gm_dataset/stage2_batch4/p4/paired_inference.csv\`
- \`data/gm_dataset/stage2_batch4/p4/annual_oos_metrics.csv\`
- \`data/gm_dataset/stage2_batch4/p4/five_year_stability.csv\`
- \`data/gm_dataset/stage2_batch4/p4/run_metadata.json\`

SQLite databases are opened read-only. Do not commit local databases, gate JSON, predictions or other bulky machine outputs. No S&P 500 or other factors are read by the P4 experiment. No feature, lag, horizon or model-family search, portfolio metrics, sizing or Selector integration is included.

A code commit is not evidence that local unit tests or the experiment have run. Record runtime status only after inspecting the user's local report.
