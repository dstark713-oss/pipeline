# DM-001 experiment

Script: `01_relative_return_persistence.py`

Run from the repository root:

```bash
python scripts/experiments/dm001/01_relative_return_persistence.py
```

Optional path overrides:

```bash
python scripts/experiments/dm001/01_relative_return_persistence.py \
  --db data/processed/moex_daily_adjusted.sqlite \
  --membership data/processed/top50/top50_membership.parquet \
  --bootstrap-reps 500
```

The script reads the adjusted SQLite database in read-only mode. It does not rebuild or modify source datasets.

Machine outputs are written to `data/interim/dm001/`; compact summaries and the generated report are written to `docs/research/hypothesis_research/results/dm001/`.

The first full run may take some time because it loads full adjusted price history for the union of PIT TOP50 constituents and calculates all 12 formation/horizon combinations.

Do not interpret the code being present as evidence that calculations have run. Review the generated metadata, coverage, summary tables, and report after local execution.
