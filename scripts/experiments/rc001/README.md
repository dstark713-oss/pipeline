## RC-001 Part 1 — statistical association test

Run from repository root:

```bash
python scripts/experiments/rc001/01_volatility_persistence.py
```

Machine outputs: `data/interim/rc001_part1/`. Readable outputs: `docs/research/hypothesis_research/results/rc001/`.

The module computes daily cross-sectional Spearman association between log past and future realized volatility for 9 predeclared window/horizon combinations, period summaries, quintile summaries, approximate p-values with BH correction, and circular-block bootstrap intervals. This is not a portfolio or exposure-control test.


### Inference correction (2026-12-01)

Inference retains the full daily IC calendar, including missing dates. HAC lag calculations and circular block-bootstrap resampling use calendar positions; missing observations remain inside sampled blocks. Re-run the same script to regenerate results. No refactor or scope expansion was made.
