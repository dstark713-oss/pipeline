# Generative Paths Prototype

Temporary experiment. This is not imported by the daily Portfolio Agent pipeline and must not be scheduled.

## Run

From the repository root in PowerShell:

```powershell
python scripts/experiments/generative_paths_prototype.py
```

The default input is `data/input/generative_paths_prototype/llm_scenario.json`.
Override it with `--llm-json path/to/llm_scenario.json`.

Optional path/database/report overrides:

```powershell
python scripts/experiments/generative_paths_prototype.py `
  --llm-json data/input/generative_paths_prototype/llm_scenario.json `
  --database data/processed/moex_daily_adjusted.sqlite `
  --quant-report docs/tools/rs_ru_stocks/latest.md
```

## Input contract

- JSON schema: `docs/experiments/generative_paths_prototype/llm_input.schema.json`
- Example PM/LLM input: `data/input/generative_paths_prototype/llm_scenario.json`
- The input declares the model worlds, per-instrument drift/scale adjustments, bootstrap block length, SBMM yield assumption and candidate portfolio weights.
- If world probabilities are absent, every world is reported separately. The script does not silently assign equal probabilities.
- If probabilities are supplied, they must be supplied for every world and sum to 1. The current prototype reports probability-weighted means only, not pooled path-level quantiles.

## Outputs

- Human-readable report: `docs/experiments/generative_paths_prototype/latest.md`
- Machine-readable report: `data/output/generative_paths_prototype/latest.json`

## Timing

The report records OHLCV loading time, simulation time and total script time including report writes. It does not measure LLM reasoning, the analyst's report-reading/interpretation time, Qwen review, or final PM compilation. Those need to be timed separately during the full-session test.

## Model conventions

- One joint 240-session path, evaluated at 5/20/60/120/240 sessions.
- All instruments share the same sampled historical source-session indices within a world.
- Portfolio weights are buy-and-hold from the start of the path; no periodic rebalancing.
- SBMM is not loaded from OHLCV. Its net yield is an explicit PM input. Infrastructure zeroing is a separate deterministic stress with no invented probability.
- No allocation is selected automatically. The script compares only portfolios supplied in the LLM JSON.
- Historical bootstrap is not a validated forecast. More paths reduce Monte Carlo sampling error, not model uncertainty or structural-break risk.

## Scope

Do not merge into `main`, add to the daily PM protocol, or create a recurring job until the prototype has been reviewed and the normal weekend implementation is explicitly approved.
