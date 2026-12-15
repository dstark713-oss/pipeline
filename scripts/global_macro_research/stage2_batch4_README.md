# Stage 2 / Batch 4 — P4 focused Data Gate

Frozen scope: `docs/research/global_macro_trading/designs/stage2_p4_frozen_design.md`.

## Run from repository root

```powershell
python -m unittest scripts.global_macro_research.tests.test_stage2_batch4_data_gate -v
python -m scripts.global_macro_research.stage2_batch4_data_gate
```

Inspect:
- `docs/research/global_macro_trading/reports/stage2_batch4_data_gate.md`
- `data/gm_dataset/stage2_batch4/stage2_batch4_data_gate.json`

The gate is read-only and uses only IMOEX, Brent (`BRENT_FUT_YAHOO`), CNY/RUB (`CNYRUB_TOM`) and RGBI. It checks processed/panel lineage, usable coverage, continuity, exact common source interval start/end, the three-calendar-day freshness cap, RGBI H1/H5/H20 history and forward-target coverage, and the number of monthly H5 OOS folds available after the frozen 756-observation nested-residual minimum and full target-end purge.

A PASS is data readiness only. It does not fit the expanding residual, fit target models, run bootstrap inference or assign SURVIVED/KILLED. A BLOCKED gate means do not implement/run the P4 experiment until the specific data/lineage defect is resolved without changing the frozen hypothesis.

No database is modified. Machine-readable output remains local and must not be committed.
