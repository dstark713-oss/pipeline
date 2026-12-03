# Layer 2 — RV60 sizing on frozen RS TOP10

Run from the repository root:

```bash
python -m unittest discover -s scripts/experiments/rs_rv_sizing/tests -v
python -m scripts.experiments.rs_rv_sizing.run
```

Optional run controls:

```bash
python -m scripts.experiments.rs_rv_sizing.run --random-permutations 250 --bootstrap-reps 2000 --seed 20261204
```

## Experiment

- Frozen selector: 240-session cumulative adjacent adjusted-close log return; top ten within each date's PIT TOP50 cohort; SECID breaks ties.
- RV: trailing 60-session realized volatility from strict adjacent log returns, through the rebalance close.
- RV quintiles: balanced rank buckets over the full signal-valid PIT TOP50 cohort; ties are broken by SECID.
- Rebalance: first date with valid RS TOP10, then every 60 source-calendar sessions. Signal is applied after close; positions earn returns from the next session.
- A: equal 10% weights.
- B: Q1/Q2/Q3/Q4/Q5 = 10%/7.5%/5%/2.5%/0%; remaining capital is zero-yield cash. A selected name with missing RV60 retains 10% and is flagged.
- C: 250 fixed-seed permutations of B's exact date-specific weight multiset across the same RS TOP10 names.
- Holdings are fixed in quantity between rebalance dates; weights drift naturally.

## Outputs

Machine outputs: `data/interim/rs_rv_sizing/`.

Research outputs: `docs/research/models/results/rs_rv_sizing/`.

The report includes portfolio metrics, paired A/B return and volatility inference, C random-assignment distributions, and broad chronological-period summaries. Return/risk trade-off is reviewed after observing the results. This is exploratory decision-making, not a confirmatory predeclared pass/fail test.

Portfolio returns reuse the RC-001 marking convention: carry the last close through pauses and infer zero recovery after 60 source sessions without a later valid quote. This is a proxy, not an official delisting feed. Adjusted prices include the dataset's corporate-action price-scale adjustments but do not reinvest cash dividends. Costs, slippage, financing and capacity are excluded. Results are gross historical comparisons, not a live rule.

The script reads the existing SQLite database and PIT membership parquet in read-only mode. It does not rebuild source data. Daily portfolio simulation uses NumPy arrays rather than repeated per-row Pandas indexing; the randomized-control loop prints progress every 25 permutations. Stage messages identify whether time is spent loading prices, building signals, simulating A/B/C, or calculating inference. Publishing the implementation does not mean tests or the full local experiment have run.
