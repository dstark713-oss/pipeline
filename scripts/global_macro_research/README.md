# Stage 2 / Batch 1 — data availability gate

Run from the repository root:

    python -m unittest scripts.global_macro_research.tests.test_stage2_batch1_data_gate -v
    python -m scripts.global_macro_research.stage2_batch1_data_gate

The focused read-only gate reuses the closed Stage 0 source-data audit and does not repeat broad observation coverage/quality inventories. It checks processed/panel lineage metadata, the Batch 1-specific decision-panel schema, matched decision-date availability for US13W/US5Y/US10Y against NASDAQ100/S&P500/BTC H5/H20 targets under descriptive 1/3/7/14-day age cohorts, and whether explicit source-volatility features/future-variance targets exist for B1-B. Age cohorts are diagnostic only and do not approve a stale-feature threshold. It writes the human-readable report to `docs/research/global_macro_trading/reports/stage2_batch1_data_gate.md`. The `data/` directory remains reserved for machine-readable datasets and outputs. It does not train models or modify the SQLite inputs.

# Global Macro research scripts

## Claude C1 — Stage A daily association

Prerequisites: the local processed database and canonical decision-panel SQLite files under data/gm_dataset/.

Run pure-function unit tests:

    python -m unittest scripts.global_macro_research.tests.test_c1_association -v

Run the single hypothesis-specific Stage A pass:

    python -m scripts.global_macro_research.c1_association

Default inputs:
- data/gm_dataset/global_macro_processed.sqlite
- data/gm_dataset/global_macro_decision_panel.sqlite

Default local outputs:
- data/gm_dataset/c1_association/c1_panel.csv
- data/gm_dataset/c1_association/association_results.csv
- data/gm_dataset/c1_association/temporal_stability.csv
- data/gm_dataset/c1_association/own_history_diagnostics.csv
- data/gm_dataset/c1_association/regime_stability.csv
- data/gm_dataset/c1_association/bootstrap_sensitivity.csv
- data/gm_dataset/c1_association/run_metadata.json
- docs/research/global_macro_trading/reports/stage1_c1_association_report.md

The script reads only IMOEX, RGBI, SP500_INDEX, VIX and CNYRUB_TOM. Default inference uses 9,999 circular moving-block bootstrap repetitions with 40-observation blocks. The bootstrap samples the complete ordered target timeline and applies the predictor/target validity mask after sampling, so missing rows are not silently compressed into adjacent observations.

The report now prints annual ICs chronologically (including low-N years), expanding-prefix and rolling-5Y diagnostics, and exploratory pre/post comparisons around 2022-01-01, 2022-02-24, 2022-11-30, 2024-05-13 and 2026-06-30. Pre-cutoff observations are excluded unless their entire forward target interval ends before the cutoff; post-cutoff observations require decision_date on/after the cutoff. The event comparisons are not causal tests and are not added to the six-test Holm family. Pre/post rho-difference bootstrap is run at block lengths 20/40/60, with 40 primary.

Bootstrap block-length sensitivity is run at 20/40/60 observations. The primary full-sample result remains the 40-observation block; 20 and 60 are robustness diagnostics. Predictor age is reported as median, p90 and maximum. Each bootstrap result also reports the effective valid-N distribution across replicates.

The script does not train a model, optimize thresholds, modify SQLite inputs or run a broad data audit. Stage B Ridge remains deferred.

Optional smoke-run arguments may reduce bootstrap repetitions, but only the default 9,999-repetition run is the preregistered inference run:

    python -m scripts.global_macro_research.c1_association --bootstrap-repetitions 100 --output-dir data/gm_dataset/c1_association_smoke --report data/gm_dataset/c1_association_smoke/report.md

The smoke run is not an inferential result. Local tests and experiment execution must be reported separately; code being committed does not mean either has run.


## Claude C1 — Stage B Ridge incremental OOS test

Stage B is a separate, frozen predictive-value gate after C1 Stage A. Run Stage A first so its local c1_panel.csv exists, then:

    python -m unittest scripts.global_macro_research.tests.test_c1_stage_b_ridge -v
    python -m scripts.global_macro_research.c1_stage_b_ridge

Protocol: two independent target models (IMOEX, RGBI); own-history Ridge versus extended Ridge with only the external variables frozen in C1; monthly expanding walk-forward; purged overlapping forward labels; train-only standardization; fixed alpha=1; minimum 756 complete training observations; zero and expanding-mean baselines. H1/H5 primary, H20 secondary. Four primary paired tests (target × H1/H5), Holm correction; 9,999 circular moving-block repetitions, block 40. Annual and post-2022 paired loss diagnostics are reported separately and do not inflate the confirmatory family.

Outputs remain local:
- data/gm_dataset/c1_stage_b/oos_predictions.csv
- data/gm_dataset/c1_stage_b/oos_metrics.csv
- data/gm_dataset/c1_stage_b/annual_oos_metrics.csv
- data/gm_dataset/c1_stage_b/paired_incremental_tests.csv
- data/gm_dataset/c1_stage_b/annual_incremental_stability.csv
- data/gm_dataset/c1_stage_b/post_2022_incremental.csv
- data/gm_dataset/c1_stage_b/post_2022_02_24_incremental.csv
- data/gm_dataset/c1_stage_b/post_2022_oos_metrics.csv
- data/gm_dataset/c1_stage_b/run_metadata.json
- docs/research/global_macro_trading/reports/stage1_c1_stage_b_ridge_report.md

The Stage B implementation and tests are committed but have not been executed by the assistant. Report a local run only after the user executes it; commit presence is not runtime verification.


## User H4 — Stage 1, block A: separate CNY/RUB trend baselines

Frozen design: docs/research/global_macro_trading/reports/stage1_h4_a_trend_design.md

Run unit tests:

    python -m unittest scripts.global_macro_research.tests.test_h4_trend -v

Run the H4-A experiment:

    python -m scripts.global_macro_research.h4_trend

Inputs:
- data/gm_dataset/global_macro_processed.sqlite (read-only; only CNYRUB_TOM observations are selected)
- data/gm_dataset/global_macro_decision_panel.sqlite (canonical decision calendar)

Two deliberately independent feature modules:
- scripts/global_macro_research/h4_momentum.py: cumulative log return over the last 20 usable observations.
- scripts/global_macro_research/h4_linreg_slope.py: OLS slope of log close against time over the last 60 usable closes.

The common experiment core is scripts/global_macro_research/h4_common.py. Each feature is evaluated in a separate one-dimensional OLS forecast. There is no combined Momentum + slope model.

Protocol: future cumulative log-return targets H5/H20/H60; H20 primary; monthly expanding walk-forward; minimum 756 complete training rows; forward-label purge; zero and expanding-mean baselines; primary paired MSE bootstrap with 9,999 circular moving-block repetitions, block 40, seed 29; Holm family size 4 across two features × two baselines at H20. Annual results are descriptive. No volatility-state features, autocorrelation, path-quality features, classifier, tree, boosting, strategy, risk module or portfolio evaluation in this first block.

Machine-readable outputs are local:
- data/gm_dataset/h4_a/momentum_20/feature_target_panel.csv
- data/gm_dataset/h4_a/momentum_20/oos_predictions.csv
- data/gm_dataset/h4_a/momentum_20/oos_metrics.csv
- data/gm_dataset/h4_a/momentum_20/annual_oos_metrics.csv
- data/gm_dataset/h4_a/momentum_20/paired_baseline_tests.csv
- data/gm_dataset/h4_a/linreg_slope_60/feature_target_panel.csv
- data/gm_dataset/h4_a/linreg_slope_60/oos_predictions.csv
- data/gm_dataset/h4_a/linreg_slope_60/oos_metrics.csv
- data/gm_dataset/h4_a/linreg_slope_60/annual_oos_metrics.csv
- data/gm_dataset/h4_a/linreg_slope_60/paired_baseline_tests.csv
- data/gm_dataset/h4_a/*_all.csv and run_metadata.json

Human-readable result report:
- docs/research/global_macro_trading/reports/stage1_h4_a_trend_report.md

The implementation and tests are committed but have not been executed by the assistant. Commit presence is not runtime verification. Only the user's local test and experiment output can establish runtime status.


## User H4 — Stage 1, block A2: CNY/RUB signed-return Ljung–Box diagnostic

Frozen design: `docs/research/global_macro_trading/reports/stage1_h4_a2_ljung_box_design.md`

Run unit tests:

    python -m unittest scripts.global_macro_research.tests.test_h4_autocorrelation_ljung_box -v

Run the diagnostic:

    python -m scripts.global_macro_research.h4_autocorrelation_ljung_box

Reads only `CNYRUB_TOM` from the existing processed SQLite database in read-only mode. It does not rebuild or rerun EDA. Uses signed daily log returns only, with continuity breaks preserved. Full-sample Q(5), Q(10), Q(20) form a fixed Holm-corrected family; annual Q(20) values are descriptive stability diagnostics. Output is a compact Markdown report plus two small JSON summaries under `data/gm_dataset/h4_a2_ljung_box/`.

A significant Ljung–Box result is only a serial-dependence diagnostic. It does not establish predictive value. The next OOS predictor test is gated on this result and requires a separately frozen design. The assistant has not run the local SQLite experiment or local unit tests.


## User H4 — Stage 1, block A2: conditional sign-randomization sensitivity

Frozen design: `docs/research/global_macro_trading/reports/stage1_h4_a2_sign_randomization_design.md`

Run tests:

    python -m unittest scripts.global_macro_research.tests.test_h4_a2_sign_randomization -v

Run the 9,999-repetition conditional sign-randomization check:

    python -m scripts.global_macro_research.h4_a2_sign_randomization

The script reads the same CNYRUB_TOM signed returns from the existing processed SQLite in read-only mode. For each replicate it permutes observed signs within each continuity segment, preserving segment-level sign counts and the exact absolute-return sequence, dates, missing positions and continuity segments. This retains volatility clustering and unconditional sign imbalance while imposing a conditional sign-exchangeability null. It is not an ordinary moving-block bootstrap: resampling observed signed-return blocks would retain the dependence being tested.

The null assumes signs are exchangeable across dates within each segment, conditional on magnitudes and segment-level sign counts. This is a sensitivity test alongside the original segmented chi-square Ljung–Box approximation, not an assumption-free replacement. Holm correction is applied to the fixed Q(5), Q(10), Q(20) family. The compact report is written to `docs/research/global_macro_trading/reports/stage1_h4_a2_sign_randomization_report.md`; JSON is written under `data/gm_dataset/h4_a2_ljung_box/`.

Implementation and tests are committed; local tests and the SQLite run have not been executed or observed by the assistant.


## Stage 0 — rebuild processed dataset and canonical decision panel

After a processing-rule change, rebuild both SQLite artifacts in this order. The raw source database is read-only; the processed and decision-panel databases are regenerated locally.

    python -m unittest scripts.global_macro_research.tests.test_process_dataset -v
    python -m scripts.global_macro_research.process_dataset
    python -m scripts.global_macro_research.build_decision_panel

The processing version is checked by downstream loaders. Do not run H4 experiments against a stale processed database or decision panel.

## User H4 — Stage 1, CNY/RUB ARIMA

Frozen design: docs/research/global_macro_trading/reports/stage1_h4_cnyrub_arima_design.md

Pull latest code first:

    git pull origin main

After rebuilding Stage 0 as described above, run ARIMA unit tests:

    python -m unittest scripts.global_macro_research.tests.test_h4_arima_cnyrub -v

Run the full preregistered experiment:

    python -m scripts.global_macro_research.h4_arima_cnyrub

Runtime dependency: statsmodels (ARIMA API). Install it in the active research environment if it is not already present: pip install statsmodels. The script reads only CNYRUB_TOM from the existing processed SQLite database in read-only mode and uses the canonical decision-panel calendar. It does not rebuild data or rerun EDA. ARIMA is fit to TOM log returns (d=0), with monthly expanding refits and a at least five calendar years and 1,260 usable daily returns before the first OOS forecast. AIC selects only among the four frozen ARIMA(p,0,q) candidates with p/q <= 1. Parameters remain fixed between monthly refits while the state-space filter is updated with newly observed returns.

The comparison uses matched OOS dates against zero, expanding historical mean, the already implemented H4-A Momentum-20 and LinReg-slope-60 forecasts, and a train-only random forecast distribution. The random comparator estimates expected squared loss from 1,000 draws per origin; beating it alone is not evidence of survival.

Primary inference: paired circular moving-block bootstrap on the full ordered OOS timeline, block 40 calendar days, 9,999 repetitions, fixed seed 20261214. Holm correction covers all five baselines × two horizons (10 tests). Predictive time-series IC uses a separate two-horizon Holm family. Annual ICIR is descriptive and is not cross-sectional ICIR. Annual baseline metrics use dates on which ARIMA itself produced a valid forecast, preserving matched comparisons.

Machine-readable local outputs under data/gm_dataset/h4_arima_cnyrub/:
- feature_target_panel.csv
- oos_predictions.csv
- monthly_fit_log.csv
- oos_metrics.csv
- annual_oos_metrics.csv
- paired_baseline_tests.csv
- predictive_ic_inference.csv
- annual_robustness.csv
- run_metadata.json

Human-readable report:
- docs/research/global_macro_trading/reports/stage1_h4_cnyrub_arima_report.md

Optional smoke/debug run (not inferential):

    python -m scripts.global_macro_research.h4_arima_cnyrub --bootstrap-repetitions 100 --random-draws 100 --output-dir data/gm_dataset/h4_arima_cnyrub_smoke --report docs/research/global_macro_trading/reports/stage1_h4_cnyrub_arima_smoke.md

Only the default 9,999-repetition run is the frozen inferential run. Tests are synthetic unit tests; passing them does not establish a successful SQLite experiment. The assistant has committed code and tests but has not executed the user's local tests or SQLite run.


## User H1 — Stage 1: pooled inter-class simple Relative Strength

Frozen implementation specification: \`docs/research/global_macro_trading/reports/stage1_h1_relative_strength_design.md\` (section 11).

Pull latest code first:

    git pull origin main

Run unit tests:

    python -m unittest scripts.global_macro_research.tests.test_h1_pooled_rs -v

Run the full frozen experiment:

    python -m scripts.global_macro_research.h1_pooled_rs

The run uses the canonical processed SQLite and decision-panel SQLite in read-only mode. Forward labels are taken directly from the canonical `forward_targets` table and converted from simple to cumulative log returns with log1p; target anchors are checked against the feature source close. It evaluates the fixed ten-instrument inter-class pool. RS20 is primary; RS60 is descriptive only. PIT freshness is capped at three calendar days and every evaluated date must contain all ten valid features and all ten valid forward targets for the horizon. H5 is primary; H20 is secondary. Top-5 cutoff ties are excluded from Top5 spread metrics rather than broken by ticker order.

Inference uses date-level Rank IC, Top5-All and Top5-Bottom5 metrics, circular moving-block bootstrap over the complete decision calendar (block 40 calendar days, 9,999 repetitions, fixed seed), and Holm correction over the fixed six-test family. Minimum inferential coverage is 800 dates per metric/horizon. This is a deterministic historical forward-origin ranking test, not a separately reserved untouched holdout, fitted model or portfolio backtest. The six-test Holm family does not correct for all prior hypothesis selection in the wider research program.

Local outputs:
- data/gm_dataset/h1_pooled_rs/feature_target_panel.csv
- data/gm_dataset/h1_pooled_rs/daily_metrics.csv
- data/gm_dataset/h1_pooled_rs/date_coverage.csv
- data/gm_dataset/h1_pooled_rs/annual_metrics.csv
- data/gm_dataset/h1_pooled_rs/inference.csv
- data/gm_dataset/h1_pooled_rs/run_metadata.json

Human review report:
- docs/research/global_macro_trading/reports/stage1_h1_pooled_rs_report.md

Optional smoke run (non-inferential):

    python -m scripts.global_macro_research.h1_pooled_rs --bootstrap-repetitions 300 --output-dir data/gm_dataset/h1_pooled_rs_smoke --report docs/research/global_macro_trading/reports/stage1_h1_pooled_rs_smoke.md

Only the default 9,999-repetition run is the frozen inferential run. Tests and local SQLite execution have not been run by the assistant; commit presence is not runtime verification.


## User H1 — Stage 1: pooled inter-class Logistic Regression (H20)

Frozen design: docs/research/global_macro_trading/reports/stage1_h1_pooled_ml_design.md.

Pull latest code first:

    git pull origin main

Run the synthetic unit tests:

    python -m unittest scripts.global_macro_research.tests.test_h1_pooled_logreg -v

Run the full H20 experiment:

    python -m scripts.global_macro_research.h1_pooled_logreg

Inputs (read-only):
- data/gm_dataset/global_macro_processed.sqlite
- data/gm_dataset/global_macro_decision_panel.sqlite

The module reuses the canonical pooled-RS feature/target builder and decision-panel forward targets. It requires a complete ten-instrument cross-section with both RS20 and RS60 features and valid H20 targets. It creates within-date average percentile ranks using (average_rank - 1) / 9. The binary top-five target excludes an entire date from fitting and LogLoss/Brier when the realized fifth/sixth cutoff is tied.

Primary model: pooled L2 Logistic Regression, C=10, lbfgs, fit_intercept=True, class_weight=None, max_iter=1000, tol=1e-8. StandardScaler is fitted on training rows only. Monthly expanding WF requires at least five calendar years and 800 eligible training dates (cross-sections, not instrument rows); all ten H20 target labels must mature strictly before the OOS month. C=1 is fitted on identical folds solely as a descriptive regularization-sensitivity control; it is not a challenger or Selector input.

Inference compares C=10 with frozen simple RS20 on matched OOS dates. It uses circular moving-block bootstrap on the full canonical decision calendar, 40 calendar-day blocks and 9,999 repetitions. Holm correction is intentionally pending until Ridge is run, completing the registered four-test family. A smoke run can be requested with --bootstrap-repetitions 100, but is not inferential.

Local outputs:
- data/gm_dataset/h1_pooled_logreg/feature_target_panel.csv
- data/gm_dataset/h1_pooled_logreg/oos_predictions.csv
- data/gm_dataset/h1_pooled_logreg/daily_metrics.csv
- data/gm_dataset/h1_pooled_logreg/fold_diagnostics.csv
- data/gm_dataset/h1_pooled_logreg/annual_metrics.csv
- data/gm_dataset/h1_pooled_logreg/instrument_diagnostics.csv
- data/gm_dataset/h1_pooled_logreg/class_diagnostics.csv
- data/gm_dataset/h1_pooled_logreg/sensitivity_daily.csv
- data/gm_dataset/h1_pooled_logreg/sensitivity_summary.json
- data/gm_dataset/h1_pooled_logreg/inference.csv
- data/gm_dataset/h1_pooled_logreg/proper_scoring.json
- data/gm_dataset/h1_pooled_logreg/run_metadata.json

Human-readable report:
- docs/research/global_macro_trading/reports/stage1_h1_pooled_logreg_report.md

The assistant has committed implementation and tests but has not executed them against the user's local environment or SQLite databases. Commit presence is not runtime verification.


## User H1 — Stage 1: pooled inter-class Ridge (H20)

Frozen design: `docs/research/global_macro_trading/reports/stage1_h1_pooled_ml_design.md`.

Pull latest code:

    git pull origin main

Run synthetic tests:

    python -m unittest scripts.global_macro_research.tests.test_h1_pooled_ridge -v

Run the full frozen experiment:

    python -m scripts.global_macro_research.h1_pooled_ridge

Ridge uses the same fixed ten-instrument pool, H20 forward targets, RS20_rank and RS60_rank predictors, monthly expanding walk-forward, five-calendar-year / 800 eligible-date minimum, strict matured-label purge and train-only scaling as pooled LogReg. Target is the within-date H20 realized-return percentile rank, with average ties retained. Fixed Ridge alpha=1; no tuning. Both predictor and target standardization are fitted on train rows only, and OOS predictions are inverse-transformed to the rank scale.

Paired comparison versus frozen simple RS20 uses Rank IC and Top5-All on the same OOS dates; Top5 metrics exclude dates with a fifth/sixth score cutoff tie. Circular moving-block bootstrap over the complete canonical decision calendar: block 40 calendar days, 9,999 repetitions. The four-test Holm family (LogReg/Ridge × Rank IC/Top5-All) is finalized only after reviewing both challenger outputs.

Outputs:
- data/gm_dataset/h1_pooled_ridge/feature_target_panel.csv
- data/gm_dataset/h1_pooled_ridge/oos_predictions.csv
- data/gm_dataset/h1_pooled_ridge/daily_metrics.csv
- data/gm_dataset/h1_pooled_ridge/fold_diagnostics.csv
- data/gm_dataset/h1_pooled_ridge/annual_metrics.csv
- data/gm_dataset/h1_pooled_ridge/inference.csv
- data/gm_dataset/h1_pooled_ridge/run_metadata.json
- docs/research/global_macro_trading/reports/stage1_h1_pooled_ridge_report.md

The assistant has committed code and synthetic tests but has not run them or the local SQLite experiment. Commit presence is not runtime verification.



## H1 — Intra-class simple RS20 Top-1, H20

Frozen design: `docs/research/global_macro_trading/reports/stage1_h1_relative_strength_design.md`, section 13.

Pull latest:

    git pull origin main

Synthetic tests:

    python -m unittest scripts.global_macro_research.tests.test_h1_intra_class_rs -v

Full frozen experiment:

    python -m scripts.global_macro_research.h1_intra_class_rs

Only H20 is registered; H5 is intentionally not added. The four groups are equities (IMOEX/Nasdaq100/S&P500), crypto (BTC/ETH), commodities (Copper/Brent/Gold), and rates_fx (RGBI/CNYRUB). Rates_fx is heterogeneous and must be interpreted as a forced two-name relative comparator, not a natural asset class. Select one highest-RS20 name per class; top-score ties abstain. Primary metric is selected leader H20 log return minus equal-weight class mean. Four class tests use full-calendar circular MBB (40 calendar days, 9,999 repetitions), Holm family size 4, minimum 800 valid class-date observations.

Outputs:
- `data/gm_dataset/h1_intra_class_rs/class_date_metrics.csv`
- `data/gm_dataset/h1_intra_class_rs/selected_top1.csv`
- `data/gm_dataset/h1_intra_class_rs/annual_metrics.csv`
- `data/gm_dataset/h1_intra_class_rs/inference.csv`
- `data/gm_dataset/h1_intra_class_rs/run_metadata.json`
- Report: `docs/research/global_macro_trading/reports/stage1_h1_intra_class_rs_report.md`

A reduced bootstrap (`--bootstrap-repetitions 300`) is smoke/debug only. Assistant has committed code and synthetic tests but has not run local tests or the SQLite experiment; commit presence is not runtime verification.


## Stage 2 / Batch 1 — frozen experiments

Approved frozen designs:
- `docs/research/global_macro_trading/designs/stage2_b1a_frozen_design.md`
- `docs/research/global_macro_trading/designs/stage2_b1b_frozen_design.md`

Scope and architecture:
- `docs/research/global_macro_trading/reports/stage2_batch1_scope.md`

Implementation order:
1. B1-A: implement the rate-to-forward-return experiment against the canonical decision panel.
2. B1-B: implement a separate realized-volatility feature/target builder from processed returns, then its OOS experiment. Do not extend the canonical decision panel.
3. Add focused unit tests for feature timing, calendar alignment, target construction, purging and matched OOS dates before local execution.

B1-B horizons: H1 exploratory, H5 primary, H20 secondary. B1-B uses trailing realized variance (RV20) only; no EWMA/GARCH. H1 cannot rescue a failed H5 primary test.

The frozen designs specify monthly expanding walk-forward, 756-observation minimum training history, paired OOS evaluation, 9,999-repetition circular moving-block bootstrap (block 40, seed 29), and Holm correction across the three H5 confirmatory tests. Read the design documents for full feature, target, inference and reporting contracts.

Commit presence does not imply tests or SQLite experiments have run. The assistant does not claim local execution; user-provided local output is required for runtime verification.


## Stage 2 / Batch 1A — US rates -> forward returns

Frozen design: `docs/research/global_macro_trading/designs/stage2_b1a_frozen_design.md`.

Pull latest code:

    git pull origin main

Run focused unit tests:

    python -m unittest scripts.global_macro_research.tests.test_stage2_b1a_rates -v

Run the frozen B1-A experiment:

    python -m scripts.global_macro_research.stage2_b1a_rates

Inputs are read-only:
- `data/gm_dataset/global_macro_processed.sqlite`
- `data/gm_dataset/global_macro_decision_panel.sqlite`

The implementation builds strict-prior own-history cumulative log-return features (1/5/20 valid observations), requires all US13W/US5Y/US10Y changes to be present with source age <=1 calendar day, and constructs future cumulative log-return targets directly from processed closes. It validates processing lineage and does not mutate or extend the canonical decision panel.

B1-A compares OLS own-history baseline against the same OLS plus all three yield changes. H5 is primary; H20 secondary. Monthly expanding walk-forward, 756 minimum training rows, full-target-end purge, matched OOS dates, 1% relative OOS MSE MDE, 9,999 circular moving-block bootstrap repetitions (block 40, seed 29), and Holm FWER 5% across the three H5 target tests.

Local machine-readable outputs under `data/gm_dataset/stage2_b1a/`:
- feature_target_panel.csv
- oos_predictions.csv
- oos_metrics.csv
- annual_oos_metrics.csv
- paired_inference.csv
- fold_log.csv
- run_metadata.json

Human-readable report: `docs/research/global_macro_trading/reports/stage2_b1a_results.md`.

The bootstrap timeline retains the full canonical decision calendar, including dates excluded by the rate-freshness gate. The approved date-based approximation is not certified publication-time PIT. H20 cannot rescue H5.

The frozen design requires no material temporal instability but does not define a numerical annual-stability cutoff. The report therefore exposes annual diagnostics and the statistical/practical gates without inventing a post-hoc automated stability threshold. Final SURVIVED/KILLED assignment requires review of those diagnostics. Assistant has not run the user's local SQLite experiment or local tests; commit presence is not runtime verification.


## Stage 2 / Batch 1B — cross-market realized-volatility transmission

Frozen design: `docs/research/global_macro_trading/designs/stage2_b1b_frozen_design.md`.

Run focused unit tests:

    python -m unittest scripts.global_macro_research.tests.test_stage2_b1b_volatility_transmission -v

Run the frozen B1-B experiment:

    python -m scripts.global_macro_research.stage2_b1b_volatility_transmission

Inputs are read-only:
- `data/gm_dataset/global_macro_processed.sqlite`
- `data/gm_dataset/global_macro_decision_panel.sqlite` (canonical decision dates and lineage only)

The separate experimental builder computes source and recipient trailing RV20 from their own processed-return calendars, strictly before each decision date. Future recipient realized variance is a label over the next H valid recipient observations. No volatility feature or future label is added to the canonical decision panel.

Fixed directed pairs: NASDAQ100->BTC, NASDAQ100->ETH, BTC->ETH. Baseline OLS uses log recipient RV20; extended OLS adds log source RV20. No EWMA, GARCH, classifier or window search. H1 exploratory, H5 primary, H20 secondary. Monthly expanding walk-forward, 756 minimum training rows, target-end purge, matched OOS dates, 1% relative OOS MSE MDE, 9,999 circular moving-block bootstrap repetitions (block 40, seed 29), and Holm FWER 5% across the three H5 tests. The full canonical decision calendar is retained in bootstrap timelines.

Local outputs under `data/gm_dataset/stage2_b1b/`:
- feature_target_panel.csv
- oos_predictions.csv
- oos_metrics.csv
- annual_oos_metrics.csv
- paired_inference.csv
- fold_log.csv
- run_metadata.json

Human-readable report: `docs/research/global_macro_trading/reports/stage2_b1b_results.md`.

H1 cannot rescue H5. Daily closes do not establish exact cross-market intraday lead/lag. The frozen design does not operationalize a numerical annual-stability cutoff; the report exposes annual diagnostics and statistical/practical gates for review. Assistant has not run local tests or SQLite experiments; commit presence is not runtime verification.


## Stage 2 / Batch 2 — Brent confirmation and Brent × CNY/RUB

Frozen scope:
- docs/research/global_macro_trading/reports/stage2_batch2_scope.md
- docs/research/global_macro_trading/designs/stage2_p2_1_frozen_design.md
- docs/research/global_macro_trading/designs/stage2_p2_2_frozen_design.md

Run focused tests:

    python -m unittest scripts.global_macro_research.tests.test_stage2_batch2_common -v

Run the read-only Data Gate first:

    python -m scripts.global_macro_research.stage2_batch2_data_gate

The gate writes docs/research/global_macro_trading/reports/stage2_batch2_data_gate.md and data/gm_dataset/stage2_batch2/stage2_batch2_data_gate.json. Inspect the largest absolute Brent/Copper returns against source payload and continuity-segment transitions. Modeling is blocked unless the gate JSON has gate_status=PASS after this human review. Do not approve unresolved vendor-roll ambiguity.

After review and explicit gate approval:

    python -m scripts.global_macro_research.stage2_p2_1_oil_shock
    python -m scripts.global_macro_research.stage2_p2_2_oil_fx_interaction

P2.1 writes separate IMOEX and CNYRUB_TOM experiment outputs. P2.2 writes IMOEX outputs. Machine-readable outputs are local under data/gm_dataset/stage2_p2_1/ and data/gm_dataset/stage2_p2_2/; reports are under docs/research/global_macro_trading/reports/.

Protocol: H5 primary, H20 secondary; 756 minimum training rows; monthly expanding walk-forward; full target-end purge; max predictor age 3 calendar days; matched OOS dates; MDE 1%; 9,999 paired circular moving-block bootstrap repetitions, block 40, seed 29. The three H5 p-values must receive one joint Holm FWER 5% correction across P2.1→IMOEX, P2.1→CNYRUB_TOM, and P2.2→IMOEX. Do not interpret separate per-script raw p-values as final corrected results.

The assistant has committed code but has not run local tests, the SQLite Data Gate, or either experiment. A commit is not runtime verification.

    
    python -m scripts.global_macro_research.stage2_batch2_finalize

The finalizer applies one joint Holm correction to the three H5 primary tests and writes stage2_batch2/joint_h5_holm.csv plus a human-readable report. A statistical/MDE pass remains pending annual and five-year stability review before SURVIVED is assigned. H20 cannot rescue H5.


## Stage 3 / C4.0 — Marginal Tail Risk feasibility gate

Frozen design: docs/research/global_macro_trading/designs/stage3_c4_marginal_tail_risk_design.md.

Run focused tests:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_data_gate -v

Run the read-only local Data Gate:

    python -m scripts.global_macro_research.stage3_c4_data_gate

Optional database paths:

    python -m scripts.global_macro_research.stage3_c4_data_gate --processed-db data/gm_dataset/global_macro_processed.sqlite --decision-panel-db data/gm_dataset/global_macro_decision_panel.sqlite

Outputs:
- data/gm_dataset/stage3_c4/stage3_c4_data_gate.json
- docs/research/global_macro_trading/reports/stage3_c4_data_gate.md

C4.0 builds cumulative future H5/H20 log-return targets using the canonical H3-B decision/anchor/continuity geometry, attaches causal EWMA(0.94) scales using the existing H3-B recursion and a pooled initial variance estimated before each monthly fold, and reports train-only 90th-percentile POT support by instrument/horizon/fold. Target rows are purged unless their target-end date is strictly before the fold start.

The gate is read-only with respect to SQLite inputs. It does not fit GARCH, Student-t, QR or GPD; it does not run bootstrap inference or OOS comparisons. The report's overlap-cluster count groups exceedances whose forward target intervals overlap; it is a mechanical overlap diagnostic, not a claim of statistical independence. No minimum independent-event threshold is imposed before owner review.


## Stage 3 / C4.1 — EWMA-Gaussian and Gaussian GARCH adapters

Implementation:
- scripts/global_macro_research/stage3_c4_baselines.py
- tests: scripts/global_macro_research/tests/test_stage3_c4_baselines.py
- design/implementation note: docs/research/global_macro_trading/reports/stage3_c4_baseline_adapters.md

Run focused tests:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_baselines -v

Run C4.0 and C4.1 focused tests together:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_data_gate scripts.global_macro_research.tests.test_stage3_c4_baselines -v

The EWMA adapter calls the existing H3-B _ewma_forecast and maps its H5/H20 variance forecast to Gaussian lower-tail VaR/ES. The Gaussian GARCH adapter fits through the existing pooled H3-B _fit_pooled_garch on expanding raw-return history and simulates conditional Gaussian GARCH paths to obtain cumulative H5/H20 VaR/ES. Failed GARCH fits remain failed; there is no EWMA fallback.

Final C4.4 simulation contract: 40,960 paths / 20 independent scrambled Sobol replicates × 2,048 / base seed 29, deterministic per instrument and decision origin. Batch standard errors are numerical Monte Carlo diagnostics, not statistical confidence intervals. The C4.4 runner enforces VaR MC SE <=1% and ES MC SE <=2% of the causal EWMA H-horizon scale; failed precision is INSUFFICIENT_MC_PRECISION with no path increase or rerun. No OOS scoring or experiment is implemented in C4.1.


## Stage 3 / C4.2 — pooled Student-t GARCH

Implementation:
- scripts/global_macro_research/stage3_c4_student_t.py
- tests: scripts/global_macro_research/tests/test_stage3_c4_student_t.py
- implementation note: docs/research/global_macro_trading/reports/stage3_c4_student_t_implementation.md

Run focused tests:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_student_t -v

Run all focused C4 tests:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_data_gate scripts.global_macro_research.tests.test_stage3_c4_baselines scripts.global_macro_research.tests.test_stage3_c4_student_t -v

The Student-t model retains the H3-B pooled GARCH(1,1) variance recursion and pooled initialization, adding one estimated shared nu > 2 and standardized unit-variance Student-t innovations. Fold fitting is strictly expanding/PIT. Conditional Student-t path simulation produces cumulative H5/H20 VaR/ES. Failed fits remain failed; there is no Gaussian/EWMA fallback. User reported focused C4.2 synthetic tests PASS; this is implementation evidence, not an OOS model verdict.


## Stage 3 / C4.3 — Quantile Regression, POT-GPD and canonical C4 module

Focused tests:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_qr_pot -v
    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_module -v

Combined C4 focused suite:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_data_gate scripts.global_macro_research.tests.test_stage3_c4_baselines scripts.global_macro_research.tests.test_stage3_c4_student_t scripts.global_macro_research.tests.test_stage3_c4_qr_pot scripts.global_macro_research.tests.test_stage3_c4_module -v

Implementation:
- `stage3_c4_qr_pot.py`: causal own-history features, train-only linear QR at tau=0.95, train-only 90th-percentile POT threshold, GPD MLE, VaR/ES transforms and explicit insufficiency/failure statuses.
- `stage3_c4_module.py`: pooled Gaussian and Student-t GARCH fit preparation once per monthly fold, max-five process worker pool, one instrument task per worker, one canonical ten-instrument C4 module assembler.

The calling sequence for a future fold runner is:
1. Build the canonical target panel and causal EWMA scales with `stage3_c4_common.py`.
2. Add own-history predictors with `build_c4_feature_panel(panel, series)`.
3. Fit shared pooled parameters once with `prepare_shared_fold_parameters(series, fold_start)`.
4. Run ten instrument tasks with `run_c4_fold_workers(..., max_workers=5)`.
5. Assemble one module per decision date with `assemble_c4_modules(rows, execution_metadata)`.

The process pool is hard-capped at five child processes. Each worker and the parent pooled-fit stage limit numerical-library inner threads to one; `threadpoolctl` is required and missing dependency blocks execution. The ten instrument tasks never create ten C4 modules: the assembler always returns the fixed ten-instrument registry under one `C4_MARGINAL_TAIL_RISK` contract. Missing instruments/models remain in the schema with explicit statuses. The Selector-facing field remains `NOT_PROMOTED` until a separate C4.4 OOS decision.

Numerical guards require 100 complete QR training rows and 30 POT exceedances (plus 60 total POT training rows). They are estimator execution minima only, not independent-event thresholds or OOS inferential pass criteria. The user reported focused C4.3 tests PASS; this accepts the implementation stage, not forecast quality. C4.4 protocol and runner are committed; the user subsequently completed the OOS run. See docs/research/global_macro_trading/reports/stage3_c4_4_oos_report.md and llm_memory/research_agent/CURRENT_STATE.md for the formal outcome and the separate five-model architectural disposition.

Architecture: `docs/research/global_macro_trading/reports/stage3_c4_module_architecture.md`.
Implementation note: `docs/research/global_macro_trading/reports/stage3_c4_qr_pot_implementation.md`.


## Stage 3 / C4.4 — frozen OOS scoring, inference and walk-forward runner

Frozen protocol:
- `docs/research/global_macro_trading/designs/stage3_c4_4_frozen_oos_protocol.md`

Implementation:
- `stage3_c4_evaluation.py`: positive-loss VaR pinball score, FZ0 VaR/ES score, paired 40-calendar-day moving-block bootstrap without circular wrap, Holm adjustment, 120 fixed paired comparisons, 60 fixed calibration checks, forecast coverage, breach and cluster support, local model verdicts.
- `stage3_c4_experiment.py`: monthly expanding walk-forward runner, causal C4 target/scale/feature panel assembly, shared pooled GARCH fit once per fold, max-five worker orchestration, realized-target attachment, canonical module snapshots, local output/report generation and deterministic readiness checks.
- `stage3_c4_module.py`: fixed Monte Carlo precision gate; Gaussian/Student-t GARCH forecasts that fail the frozen numerical tolerance are marked `INSUFFICIENT_MC_PRECISION`, never rerun with more paths.
- `stage3_c4_baselines.py` / Student-t adapter: default path count fixed at 40,960; exactly 20 independent scrambled Sobol replicates × 2,048; seed 29.
- Tests: `test_stage3_c4_evaluation.py`, `test_stage3_c4_experiment.py`, plus updated `test_stage3_c4_module.py`.

Run C4.4 focused tests:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_evaluation -v
    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_experiment -v
    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_module -v

Run the complete focused C4 suite:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_data_gate scripts.global_macro_research.tests.test_stage3_c4_baselines scripts.global_macro_research.tests.test_stage3_c4_student_t scripts.global_macro_research.tests.test_stage3_c4_qr_pot scripts.global_macro_research.tests.test_stage3_c4_module scripts.global_macro_research.tests.test_stage3_c4_evaluation scripts.global_macro_research.tests.test_stage3_c4_experiment -v

Run deterministic readiness checks only (no SQLite load, no GARCH path simulation and no OOS forecasts):

    python -m scripts.global_macro_research.stage3_c4_experiment

Historical pre-execution gate: readiness had to report PASS and the owner had to review the runner. The command used for the completed OOS run was:

    python -m scripts.global_macro_research.stage3_c4_experiment --execute-oos

The completed user-run command used 40,960 paths per origin for both GARCH families, 20 independent scrambled Sobol replicates, maximum five worker processes and one numerical-library thread per process. Do not rerun this multi-hour workflow without explicit owner authorization.

Local outputs are written under `data/gm_dataset/stage3_c4_4/`: OOS forecasts, all five model metrics, paired comparisons, VaR calibration, local verdicts, POT diagnostics, GARCH Monte Carlo diagnostics, fold metadata and one canonical module snapshot per decision date. Human-readable report: `docs/research/global_macro_trading/reports/stage3_c4_4_oos_report.md`.

**Execution status at initial implementation commit:** code and tests were committed before the user-run OOS execution; the statement above is historical. **Current status (2026-12-19):** user-run OOS completed and report reviewed. The assistant did not reproduce the run or execute tests locally. No C4.4 rerun is authorized by default; no model is promoted to Selector.


### C4.4 Student-t inverse-CDF numerical implementation v3

The Student-t model continues to use the standardized Student-t inverse CDF on the same scrambled Sobol uniforms. To avoid recomputing the same pooled-fold transform for every origin, the implementation now uses a fold-specific cubic spline in normal-score space on the central probability interval [0.001, 0.999]. The two outer tails use exact `scipy.special.stdtrit`; no tail extrapolation is performed. Each worker-process table is validated against exact SciPy values on a deterministic dense probe grid, with maximum absolute quantile error <=1e-9. The selected transform backend and observed validation error are recorded in run metadata and each Student-t forecast.

This changes only the numerical implementation of the inverse CDF. The pooled nu, standardized Student-t distribution, uniforms, seeds, 40,960 paths, 20 independent scrambles, GARCH recursion, MC precision gates and all OOS inference rules remain unchanged. See `stage3_c4_4_frozen_oos_protocol_v3.md`.
