# Layer 3 — RV60 direction forecast

Run from repository root:

```bash
python -m unittest discover -s scripts/experiments/rs_rv_direction/tests -v
python -m scripts.experiments.rs_rv_direction.run
```

Reads the established adjusted-price SQLite and PIT TOP50 parquet read-only. Uses frozen RS 240 TOP10 selection and the 60-source-session rebalance grid. Primary portfolio benchmark is equal-weight RS TOP10 (10% per name); Layer 2's reduced-exposure sizing is not a primary comparator.

Outputs are written to local `data/interim/rs_rv_direction/` and research report directory. Raw data and generated outputs are not committed. The program does not rebuild source datasets. Costs, cash-dividend reinvestment and capacity are excluded; results are gross historical analysis, not live claims.

Implementation is modular: data/labels, feature construction, walk-forward scoring, action mapping, portfolio simulation, inference and reporting. Synthetic unit tests cover temporal target alignment and action invariants. Publishing code does not imply local execution or full-data results.
