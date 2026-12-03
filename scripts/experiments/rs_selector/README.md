# RS selector falsification experiment

Run from the repository root:

    python scripts/experiments/rs_selector/01_rs_selector_falsification.py

Optional performance settings:

    python scripts/experiments/rs_selector/01_rs_selector_falsification.py --random-draws 10000 --bootstrap-reps 2000

Tests:

    python -m unittest discover -s scripts/experiments/rs_selector/tests -v

The runner reads the adjusted SQLite database in read-only mode and the existing PIT TOP50 membership parquet. It does not rebuild source data.

Performance design:
- One SQLite read for PIT ticker history and one calendar read.
- One wide return matrix; formation and future windows use vectorized rolling operations.
- One pass over formation dates with pre-indexed PIT cohorts and NumPy arrays.
- The expected mean of a uniform random TOP10 is calculated exactly from the cohort mean when all future outcomes are observed. This is mathematically identical to the expectation over arbitrarily many random TOP10 draws, with no Monte Carlo error.
- Vectorized Monte Carlo (default 10,000 draws) is used only when future outcomes are missing and the observed-name denominator varies across random portfolios.
- HAC and circular block bootstrap retain the full calendar; bootstrap sampling is batched to bound memory.

Outputs:
- Machine: data/interim/rs_selector/
- Research: docs/research/models/results/rs_selector/

The experiment reports the matched-random comparison, bottom-10 direction placebo, dependence-aware inference, a non-overlapping diagnostic, chronological periods, name contribution and coverage asymmetry.

The adjusted-price dataset applies the corporate-action adjustments encoded by the dataset builder. It does not reinvest cash dividends, so these are not total returns. Missing forward outcomes remain missing and are not assigned zero.

Publishing code does not mean the experiment has run. Review local outputs and metadata after execution.
