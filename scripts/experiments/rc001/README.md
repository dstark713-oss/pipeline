# RC-001 experiments

## Part 1 — statistical association test

Run from repository root:

```bash
python scripts/experiments/rc001/01_volatility_persistence.py
```

Machine outputs: `data/interim/rc001_part1/`. Readable outputs: `docs/research/hypothesis_research/results/rc001/`.

The module computes daily cross-sectional Spearman association between log past and future realized volatility for 9 predeclared window/horizon combinations, period summaries, quintile summaries, approximate p-values with BH correction, and circular-block bootstrap intervals. This is a statistical-regularity test, not a portfolio or exposure-control test.

### Part 1 inference correction (2026-12-01)

Inference retains the full daily IC calendar, including missing dates. HAC lag calculations and circular block-bootstrap resampling use calendar positions; missing observations remain inside sampled blocks.

## Part 2 — portfolio application diagnostic

Run from repository root:

```bash
python -m scripts.experiments.rc001.part2.run
```

The modular Part 2 package tests exclusion of the highest-RV 20/40/60/80% of PIT TOP50 names, holding horizons of 5/20/60 sessions, and both cash and full-redistribution treatments. See `part2/README.md` and `docs/research/hypothesis_research/designs/RC001_PART2_DESIGN.md` for the frozen contract.

Part 2 is a gross historical application diagnostic. It is not forecast validation, threshold optimization, or a trading/allocation recommendation. The user must run it against the local panel; no agent-side local execution is claimed.
