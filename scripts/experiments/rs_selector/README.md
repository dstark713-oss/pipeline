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
- HAC retains the full market calendar. Primary Newey–West lag is 299 sessions, covering the 240-session formation history plus the 60-session forward outcome; sensitivity lags are 59/119/239/299.
- Missing-date HAC lag covariances are normalized by the number of valid observations in the mean estimator, not by the smaller number of available lagged pairs. This preserves the calendar-gap structure without inflating each observed pair to a full observation.
- Primary circular moving-block bootstrap uses 300-session blocks; sensitivity block lengths are 60/120/240/300. Sampling retains calendar gaps and is batched to bound memory.
- The 60-session sampled-origin diagnostic is not independent: its 240-session formation histories still overlap. It therefore uses HAC lag 4, not lag 59.

Outputs:
- Machine: data/interim/rs_selector/
- Research: docs/research/models/results/rs_selector/

The experiment reports the matched-random comparison, bottom-10 direction placebo, full dependence sensitivity (`inference_sensitivity.csv`), the 60-session sampled-origin diagnostic, chronological-period HAC sensitivity, name contribution and coverage asymmetry.

The primary RS pass requires both a positive HAC result at lag 299 (p<0.05) and a positive lower bound of the 300-session block-bootstrap 95% interval. A positive point estimate alone is not a pass.

The adjusted-price dataset applies the corporate-action adjustments encoded by the dataset builder. It does not reinvest cash dividends, so these are not total returns. Missing forward outcomes remain missing and are not assigned zero.

The earlier run used only 60-session dependence adjustments and is superseded for inference. Re-run the experiment after pulling the corrected code; compare the new inference with the preserved earlier report/results. Publishing code does not mean the corrected experiment has run.
