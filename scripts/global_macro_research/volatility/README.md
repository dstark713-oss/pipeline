# Volatility research modules

Reusable components for Stage 1 volatility hypotheses. H3-A provides a pooled Logistic Regression walk-forward experiment. Runtime dependencies: NumPy, pandas, SciPy and scikit-learn.

- data.py: processed/decision-panel readers, PIT feature-target construction and data-coverage statuses.
- validation.py: instrument weighting, purged chronological training, scoring, block bootstrap and multiple-testing utilities.
- logreg.py: Logistic Regression pipeline, initial C selection, monthly WF and one-pass diagnostics orchestration.
- diagnostics.py: temporal stability, PIT volatility states, walk-forward feature ablation and coefficient summaries.
- summarize_logreg.py: machine-output to human-readable Markdown report.

## H3-A: run

From the repository root, with the processed SQLite database available locally:

    python -m scripts.global_macro_research.volatility.logreg --permutation-repetitions 9999

The confirmatory circular-shift permutation test defaults to 9,999 Monte Carlo draws. FFT computes the full circular-correlation sequence once per instrument/horizon; Monte Carlo sampling is then an indexed array operation. The p-value resolution is 1/10,000 instead of 1/500. This keeps the same null construction, admissible shift range, seed and plus-one correction. It changes computational implementation and Monte Carlo resolution, not the underlying test.

Optional arguments:

    python -m scripts.global_macro_research.volatility.logreg --input-db data/gm_dataset/global_macro_processed.sqlite --decision-panel-db data/gm_dataset/global_macro_decision_panel.sqlite --output-dir data/gm_dataset/h3_a_logreg --min-train-years 3 --rolling-years 5 --bootstrap-repetitions 300 --permutation-repetitions 9999

The single run writes the main experiment plus all robustness diagnostics to data/gm_dataset/h3_a_logreg/ and regenerates docs/research/global_macro_trading/reports/stage1_h3_a_logreg_report.md automatically. Diagnostics include year/half-year OOS stability, PIT LOW/MID/HIGH volatility states, leave-one-feature-out expanding WF refits, and fold-level standardized coefficients. The PIT state thresholds use only prior observations (rolling 756, minimum 252, shifted one row). Feature ablation reuses the frozen C and primary expanding/equal-weight OOS months. It does not modify the source SQLite database.

## Rebuild the human-readable report (optional)

    python -m scripts.global_macro_research.volatility.summarize_logreg

The experiment already rebuilds the report automatically. This command can be used to regenerate it from existing machine outputs. It does not rerun training or alter machine outputs.

## Tests

    python -m unittest scripts.global_macro_research.volatility.tests.test_logreg -v

## H3-A specification

- Ten tradable instruments, pooled model per horizon (H5/H20). The official decision_points calendar is read from global_macro_decision_panel.sqlite and validated against the processed DB version and source fingerprint.
- Binary target: future H-observation sum of squared daily log returns is greater than the trailing H-observation sum; equality is class 0.
- Features: absolute and squared latest return; log RV5/RV20/RV63; log RV5/RV20 and RV20/RV63 ratios.
- Instrument identity is one-hot encoded. Numeric scaling and one-hot vocabulary are fit inside each training fold.
- L2 Logistic Regression, LBFGS, C selected from {0.01, 0.1, 1, 10} using one contiguous last-three-month chronological validation block inside the initial pre-OOS expanding/equal-weight train. C is frozen for OOS and reused across robustness variants.
- Expanding Window is primary; fixed five-year Rolling Window is robustness. Monthly OOS blocks and monthly refit.
- Equal total training weight per instrument is primary; natural row weights are robustness.
- No model baseline, as explicitly agreed for H3-A. Brier and Log Loss are primary metrics; Balanced Accuracy and MCC are diagnostics.
- PIT state diagnostics are part of the one-pass robustness pack: instrument-specific rolling 756-observation RV_past quantiles, minimum 252 prior observations, thresholds shifted one row. Neutral-zone robustness remains excluded because no threshold was pre-approved.
- Circular-shift permutation test: 9,999 Monte Carlo draws by default. FFT computes all circular-shift rank correlations in O(n log n), avoiding a Python loop over shifts. The sampled p-value has minimum resolution 0.0001 before Holm adjustment.
- Repeated calendar decisions with the same last-known close are deduplicated per instrument; the first decision state after a new close is retained, preventing stale weekend/holiday rows from overweighting an asset. Forecasts can be carried forward operationally until new data arrive.
- Training rows whose target interval reaches the validation/test start are purged.
- Features require a complete 63-return history. No imputation: incomplete rows are retained in the feature/target panel with an explicit status and excluded from fitting.
- Vendor continuous futures labels remain marked; they are not executable P&L.


## Stage 3 / C4 Marginal Tail Risk

C4 reuses the H3-B EWMA(0.94) implementation and retains the Gaussian pooled GARCH(1,1) as a baseline. The proposed Student-t GARCH, per-asset Quantile Regression and per-asset/horizon POT-GPD specifications are documented in `docs/research/global_macro_trading/designs/stage3_c4_marginal_tail_risk_design.md`. These model proposals are pending owner approval; no C4 implementation is authorized yet.

## H3-B: pooled quantitative volatility forecast

Run from the repository root:

    python -m scripts.global_macro_research.volatility.h3b

The run uses the processed SQLite database and canonical decision panel read-only. It writes machine-readable outputs to \`data/gm_dataset/h3_b_volatility/\` and automatically builds \`docs/research/global_macro_trading/reports/stage1_h3_b_volatility_report.md\`.

Models and order:
1. **GARCH(1,1)** — one strict pooled model across all ten instruments. A single shared \`omega\`, \`alpha\`, \`beta\` and common pooled initialization; no instrument-specific parameters, scale factors or separate ticker models. Likelihood is evaluated across separate instrument sequences, never by concatenating unrelated return streams.
2. **EWMA** — fixed common \`lambda=0.94\`; no per-instrument tuning.
3. **HAR-RV** — pooled linear regression with common coefficients for log RV1/RV5/RV22 and instrument intercepts. The cumulative H5/H20 target is modeled in log-space with a train-only smearing correction.

Expanding monthly WF is primary; rolling 5Y is robustness. All models forecast the same cumulative future variance target and are evaluated on matched OOS instrument/date rows. QLIKE is primary; MAE/RMSE are secondary. Paired circular moving-block bootstrap comparisons are made for GARCH vs EWMA and HAR vs GARCH at H5/H20; Holm correction covers those four primary comparisons.

Optional arguments:

    python -m scripts.global_macro_research.volatility.h3b --input-db data/gm_dataset/global_macro_processed.sqlite --decision-panel-db data/gm_dataset/global_macro_decision_panel.sqlite --output-dir data/gm_dataset/h3_b_volatility --min-train-years 3 --rolling-years 5 --bootstrap-repetitions 300

Rebuild the report without rerunning the experiment:

    python -m scripts.global_macro_research.volatility.summarize_h3b

Performance implementation: pooled GARCH likelihood is evaluated over independent instrument segments in a vectorized filter, with an analytic likelihood gradient (no finite-difference gradient calls). Moving-block bootstrap confidence intervals and paired comparisons aggregate losses by date and resample NumPy arrays; they do not rebuild pandas DataFrames per bootstrap draw. The run prints panel-load time and monthly fold progress, and records total elapsed time in run_summary.json.

Tests:

    python -m unittest scripts.global_macro_research.volatility.tests.test_h3b -v
    python -m unittest scripts.global_macro_research.volatility.tests.test_logreg -v

Outputs include \`feature_target_panel.csv\`, \`oos_predictions.csv\`, \`metrics.csv\`, \`paired_model_comparisons.csv\`, \`garch_parameters.csv\`, \`folds.csv\`, \`coverage.csv\`, \`pit_state_metrics.csv\`, \`run_metadata.json\` and \`run_summary.json\`. A poor numeric forecast remains numeric and is assessed by OOS metrics; a forecast that could not be generated carries an explicit status. H3-B is a volatility forecast experiment, not a portfolio backtest or completed Risk Module.


## H3-B next round: direct EWMA vs HAR-RV

The direct comparison protocol is preregistered in `docs/research/global_macro_trading/reports/stage1_h3_b_ewma_har_design.md`. It reuses the frozen H3-B OOS forecasts and does not rerun or refit GARCH/EWMA/HAR.

Run:

    python -m unittest scripts.global_macro_research.volatility.tests.test_ewma_har -v
    python -m scripts.global_macro_research.volatility.compare_ewma_har

Default inference uses 9,999 circular moving-block bootstrap replications with 40-date blocks. Primary expanding WF tests H5 and H20 with Holm correction across the two-hypothesis family; rolling-5Y is robustness only. Output is `data/gm_dataset/h3_b_volatility/ewma_har_direct_comparison.csv` and report `docs/research/global_macro_trading/reports/stage1_h3_b_ewma_har_comparison.md`. This is a comparator-only run, not a model refit.
