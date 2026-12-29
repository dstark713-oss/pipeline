# RS & Ridge — Russian Equities

This repository is dedicated exclusively to the research and operation of two quantitative stock-selection systems for Russian equities on MOEX:

1. **RS 240/60** — the frozen relative-strength benchmark.
2. **Ridge Target B / H20** — the supported statistical cross-sectional selector.

No generative agent, global-macro research, futures research, multi-asset allocation, portfolio-agent workflow, or unrelated model experiments are maintained here. Git history is retained; narrowing the current repository tree does not rewrite or erase previous commits.

## Active architecture

### RS 240/60
A frozen cross-sectional relative-strength ranking used as the benchmark and as an independently generated current signal.

### Ridge Target B / H20
A point-in-time cross-sectional Ridge model. The approved workflow builds the Target B / H20 labels, constructs the frozen ten-feature matrix, trains on matured labels only, and evaluates chronological walk-forward predictions. Ridge and RS are compared on the same complete-case PIT cohort.

The selector score is a predicted cross-sectional percentile. It is not an absolute return forecast.

## Current signal tool

The one-click signal tool produces separate RS TOP10 and Ridge TOP10 lists for the latest available MOEX session.

- User guide and operating rules: docs/tools/rs_ru_stocks/README.md
- Latest published signal report: docs/tools/rs_ru_stocks/latest.md
- Implementation: scripts/tools/01_rs_ru_stocks/
- Focused tests: scripts/tools/01_rs_ru_stocks/tests/

The tool reads the existing PIT TOP50 panel and adjusted SQLite database. It does not refresh source data, set portfolio weights, submit orders, or determine position sizing.

## Dataset refresh

The MOEX data-maintenance pipeline is retained as shared infrastructure required by the RS/Ridge workflow. Run the user-facing wrapper from the repository root:

~~~powershell
python scripts/tools/00_refresh_ds.py
~~~

The wrapper invokes scripts/dataset/fresh/refresh_pipeline.py. The pipeline incrementally downloads daily MOEX candles, preserves the append-only raw database, rebuilds adjusted prices and the PIT TOP50 panel, and writes local run summaries under data/interim/fresh/. Detailed inputs, outputs, safety properties and known limitations are documented in docs/tools/00_refresh_ds.md and scripts/dataset/README.md.

## Ridge research and portfolio tests

The reproducible research code is under scripts/experiments/stock_picking/. It contains the Russian-equity Target B / H20 Ridge pipeline and its supporting baselines, temporal validation, inference, and portfolio-path evaluation.

The direct Ridge portfolio test is documented in:

- docs/research/models/RIDGE_H20_PORTFOLIO_TEST_DESIGN_01.md
- docs/research/models/results/stock_picking/RIDGE_H20_PORTFOLIO_TEST_REPORT.md

### TOP-N and exposure sensitivity

A fixed eight-variant Ridge experiment compares:

- TOP5 and TOP10;
- exposure fractions 0.25, 0.50, 0.75, and 1.00;
- current baseline: TOP10 x 1.00;
- identical OOS signal dates, next-session adjusted-open execution, 20-session overlapping vintages, and 10 bps per-side transaction costs.

Exposure fraction scales each new vintage's normal 1/20 NAV allocation. Unallocated capital remains cash. The experiment is a sensitivity analysis, not a parameter search.

Run the synthetic/unit tests:

~~~powershell
python -m unittest scripts.experiments.stock_picking.tests.test_ridge_sensitivity -v
~~~

Run the historical data experiment after the existing local Stage 1-4 artifacts and source data are available:

~~~powershell
python -m scripts.experiments.stock_picking.cli.evaluate_ridge_sensitivity
~~~

The runner reads existing OOS predictions, features, the PIT panel, and adjusted-price SQLite read-only. It does not rebuild those artifacts. Machine outputs stay under the ignored local data/ directory; only the reviewed Markdown report should be committed.

## Data

Source data and generated machine artifacts are intentionally not stored in Git. The required local inputs are:

- data/processed/top50/top50_panel.parquet
- data/processed/moex_daily_adjusted.sqlite
- data/interim/stock_picking/features/level1_features.parquet
- data/interim/stock_picking/models/combined_model_predictions.parquet

See the relevant runner and research specifications for exact schemas and validation gates.

## Research journal

The Russian-equity research record, current repository boundary, and cleanup history are maintained in docs/research/RESEARCH_JOURNAL.md.
