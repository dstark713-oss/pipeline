# Level 1 — Stage 1: Targets & Dataset

**Status:** implementation contract approved by the research design dated 2026-12-04  
**Scope:** construct target labels from the existing PIT TOP50 research foundation. This stage does not rebuild or modify the source dataset.

## Existing inputs

- Formation-date PIT cohort and current observations: `data/processed/top50/top50_panel.parquet`.
- Adjusted historical prices, including prices after a security leaves the PIT TOP50 cohort: `data/processed/moex_daily_adjusted.sqlite`, table `adjusted_daily_bars`.
- The SQLite database is opened read-only. Only securities present in the panel are queried. No MOEX ISS calls, panel rebuild, SQLite writes, or general data audit.

The panel contains only rows for dates on which a security belongs to the PIT cohort. It therefore cannot, by itself, provide future prices for a formation-date constituent after that security exits TOP50. Stage 1 must retrieve those specific future price observations from the existing adjusted database. This is a targeted outcome lookup, not a second dataset build.

## Target contract

For every formation date and every security in that date's frozen PIT cohort, calculate forward outcomes for horizons 5, 20, and 60 source-calendar sessions.

- Forward return is the cumulative adjusted-price log return from formation close to the close h source-calendar sessions later.
- Every adjacent close in the path must be present and positive. Do not bridge missing bars, fill prices, or silently remove unavailable outcomes.
- Retain one row for every formation-date cohort member and horizon, including unavailable outcomes with an explicit status. Record cohort size and valid-outcome count.
- A: relative return = security forward log return minus the median forward log return of the valid outcomes in that same frozen formation cohort.
- B: future cross-sectional percentile rank of forward return within that same frozen cohort, with higher percentile meaning better performance.
- C: TOP20% membership, based on the same within-cohort forward-return ordering. Resolve ties deterministically by SECID and use a ceiling-based 20% count, with at least one member when outcomes exist.
- Missing outcomes remain missing for A/B/C. The valid-outcome denominator is reported; no claim is made that incomplete cohorts are fully represented.

Adjusted prices are used as approved by the research design; they are not a dividend-reinvested total-return series.

## Engineering boundaries

- Keep target construction separate from feature engineering, temporal splitting, baselines, model fitting, inference, and portfolio evaluation.
- The CLI reads existing inputs and writes only target artifacts under `data/interim/stock_picking/targets/` plus compact run metadata.
- No monolithic `run.py`; Stage 1 is independently runnable.
- Tests use synthetic panels and a temporary SQLite database to verify frozen cohorts, post-exit outcome lookup, exact horizon indexing, strict adjacent-price validity, rank direction, deterministic TOP20% ties, missing-outcome retention, and read-only source access.
- Do not run EDA2 or rebuild `top50_panel.parquet`.
- If a targeted outcome lookup exposes a specific data limitation, report that limitation in the target status rather than launching a general audit.

## Run

From the repository root:

```bash
python -m scripts.experiments.stock_picking.cli.targets --validate
python -m scripts.experiments.stock_picking.cli.targets --build
```

The build command is expected to be run only after the user has pulled the commit and confirmed the local source files exist.
