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

All automatic checks passing produces REVIEW_REQUIRED, not automatic PASS: the frozen design requires adequate matched H5 OOS coverage but sets no numeric minimum. Review the monthly fold counts in the report. Only after owner review may gate_status be manually changed to PASS in the JSON. BLOCKED means a technical check failed. PASS is data readiness only: no expanding residual, target model or bootstrap inference has run, and no SURVIVED/KILLED verdict is assigned.

No database is modified. Machine-readable output remains local and must not be committed.
