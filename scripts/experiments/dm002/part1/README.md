# DM-002 Part 1

Primary statistical test of daily VALUE surprise and future relative returns.

Run from the repository root:

```bash
python -m scripts.experiments.dm002.part1.run
```

Optional paths:

```bash
python -m scripts.experiments.dm002.part1.run --db data/processed/moex_daily_adjusted.sqlite --membership data/processed/top50/top50_membership.parquet --output-dir data/interim/dm002_part1 --reports-dir docs/research/hypothesis_research/results/dm002
```

The SQLite database is opened read-only. The runner loads full adjusted history for the union of PIT TOP50 constituents; future prices remain eligible after a constituent exits TOP50. Daily VALUE is summed across TQBR/EQBR, following the TOP50 panel builder. Adjusted close uses the complete-OHLC / TQBR / EQBR priority rule.

The primary activity surprise is log(VALUE) standardized by the preceding 60-session median and 1.4826 × MAD. At least 40 valid positive historical observations are required. The current date is excluded. Zero/non-finite MAD and non-positive current VALUE produce unavailable signals.

The primary inference is the mean daily activity coefficient from cross-sectional OLS with past relative returns (20/60/120/240), RV60 and trailing log mean VALUE60 as controls. Predictors are standardized within each date. HAC inference preserves calendar gaps and uses lag H−1; p-values require at least 30 valid daily estimates. BH correction is applied across the three horizons. Rank IC and Q5−Q1 are supporting univariate analyses.

Run the synthetic unit tests with:

```bash
python -m unittest discover -s scripts/experiments/dm002/part1/tests -v
```

Raw VOLUME is intentionally deferred and is not loaded by this Part 1 runner. Outputs: daily_statistics.csv, controlled_regressions.csv, run_metadata.json, DM002_PART1_REPORT.md, summary.csv and period_summary.csv.

Publishing code does not mean the experiment has executed. Run locally and inspect coverage, valid regression dates, coefficient stability and the generated report before interpreting results.
