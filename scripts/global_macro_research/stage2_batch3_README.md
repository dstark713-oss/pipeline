# Stage 2 / Batch 3 — relative reaction speed

Frozen scope: `docs/research/global_macro_trading/reports/stage2_batch3_scope.md`

## Run from repository root

```powershell
python -m unittest scripts.global_macro_research.tests.test_stage2_batch3_relative_reaction -v
python -m scripts.global_macro_research.stage2_batch3_data_gate
```

Inspect the focused gate report and JSON:
- `docs/research/global_macro_trading/reports/stage2_batch3_data_gate.md`
- `data/gm_dataset/stage2_batch3/stage2_batch3_data_gate.json`

If gate status is PASS, run the fixed experiment:

```powershell
python -m scripts.global_macro_research.stage2_batch3_relative_reaction
```

Optional smoke run (not inferential):

```powershell
python -m scripts.global_macro_research.stage2_batch3_data_gate --output-root data/gm_dataset/stage2_batch3_smoke --report docs/research/global_macro_trading/reports/stage2_batch3_smoke_gate.md
python -m scripts.global_macro_research.stage2_batch3_relative_reaction --bootstrap-repetitions 100 --min-train 756 --output-root data/gm_dataset/stage2_batch3_smoke --report docs/research/global_macro_trading/reports/stage2_batch3_smoke.md
```

The gate and runner support alternate input/output paths through CLI options. Inputs are opened read-only. No SQLite mutation, strategy simulation, portfolio metrics or feature search is performed.

Outputs per relation (`p3-a`, `p3-b`, `p3-c`) under `data/gm_dataset/stage2_batch3/`:
- feature_target_panel.csv
- oos_predictions.csv
- fold_log.csv
- oos_metrics.csv
- paired_inference.csv
- annual_oos_metrics.csv
- five_year_stability.csv
- run_metadata.json

Consolidated human-readable report:
`docs/research/global_macro_trading/reports/stage2_batch3_results.md`

The H5 primary family contains exactly three pre-registered relations and uses Holm FWER 5%; H20 is secondary. A statistical failure (relative OOS MSE reduction below 1% or adjusted p >= 0.05) is KILLED. A statistical pass remains pending stability review of the annual/five-year diagnostics; only then may it be recorded SURVIVED. Invalid data/runtime execution receives no verdict. Smoke parameters are not the registered inference run.


## Run status — 2026-12-15

The registered run is complete. The focused Data Gate passed and the committed OOS report was reviewed. All three H5 relations are **KILLED**; H20 does not rescue the primary failures. The commands above are retained for reproducibility only. Do not rerun this closed batch as a search for alternate windows, features or models.
