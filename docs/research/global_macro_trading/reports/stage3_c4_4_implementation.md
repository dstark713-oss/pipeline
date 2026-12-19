# Stage 3 / C4.4 — OOS evaluation implementation

**Status:** IMPLEMENTED / COMMITTED; user-run OOS execution completed and report reviewed  
**Date:** 2026-12-17  
**Frozen protocol:** [stage3_c4_4_frozen_oos_protocol.md](../designs/stage3_c4_4_frozen_oos_protocol.md)

> **Execution update — 2026-12-19:** The user has completed the C4.4 OOS run and committed [the generated OOS report](stage3_c4_4_oos_report.md). The report records 577,690 forecast rows, 444 monthly folds, Data Gate PASS, 4,440/4,440 instrument-fold tasks, and 40,960 randomized Sobol paths/origin. The assistant reviewed the report but did not reproduce the run or run tests locally. No C4.4 rerun is authorized by default. Formal protocol outcomes and the separate five-model architectural disposition are recorded in [CURRENT_STATE](../../../../llm_memory/research_agent/CURRENT_STATE.md).

## 1. Implementation scope

C4.4 implementation adds the evaluation and execution layer without changing the owner-approved model definitions, predictors, targets, universe, horizon, fold geometry or inferential thresholds.

Committed modules:
- scripts/global_macro_research/stage3_c4_evaluation.py
- scripts/global_macro_research/stage3_c4_experiment.py
- Updated scripts/global_macro_research/stage3_c4_module.py
- Updated scripts/global_macro_research/stage3_c4_baselines.py
- Updated scripts/global_macro_research/README.md

Tests:
- Updated C4.1/C4.2 simulation tests independently reproduce deterministic batch VaR/ES estimates and verify the reported Monte Carlo standard errors.
- scripts/global_macro_research/tests/test_stage3_c4_evaluation.py
- scripts/global_macro_research/tests/test_stage3_c4_experiment.py
- Updated scripts/global_macro_research/tests/test_stage3_c4_module.py

## 2. Scoring and inferential implementation

stage3_c4_evaluation.py implements:
- Positive-loss convention and 95th-percentile pinball loss for primary VaR scoring.
- FZ0 joint VaR/ES score for models with valid finite ES. QR remains excluded from ES scoring; POT with non-finite ES remains VaR-eligible.
- Paired moving-block bootstrap over 40-calendar-day blocks, 9,999 repetitions, seed 29, with no circular wrap.
- Non-overlapping temporal-block support accounting.
- Holm step-down adjustment.
- Fixed 120 paired challenger-vs-baseline comparison rows and fixed 60 VaR underestimation calibration rows. Insufficient rows remain in their registered families with p=1.
- Per-model coverage, pinball, FZ0, VaR breach rate/count and breach clusters.
- Matched-date comparison coverage, paired breach support, POT-specific 20-cluster gate, local SURVIVED/KILLED/INSUFFICIENT verdicts.

The comparison support gate checks individual model coverage and paired coverage. Both models in a pair must have at least 30 realized VaR breaches on the matched dates, and the matched series must support the frozen bootstrap. This prevents a model from appearing better by abstaining on difficult dates.

## 3. Fixed randomized quasi-Monte Carlo contract

The frozen numerical method and exact budget are specified in `designs/stage3_c4_4_frozen_oos_protocol_v2.md`. The previous v1 500,000 pseudo-random contract is retained only as historical design provenance.

The initial 500,000-path pseudo-random contract was superseded on 2026-12-18 by protocol v2: **40,960 paths per origin** using randomized quasi-Monte Carlo. Student-t imports the same frozen defaults and shares the underlying Sobol uniforms with Gaussian GARCH.

- Exactly 20 independent scrambled Sobol replicates × 2,048 paths; each replicate is a power-of-two net.
- Base seed 29; deterministic instrument/date seed.
- Common simulated paths produce H5 and H20 outcomes within each GARCH family.
- The worker applies the frozen precision gate against the causal EWMA H-horizon scale:
  - VaR MC SE <= 1% of reference scale.
  - ES MC SE <= 2% of reference scale.
- Wrong path/batch counts or failed numerical precision produce INSUFFICIENT_MC_PRECISION.
- No adaptive path increase, retry, selective rerun or fallback is implemented.

The production OOS runner passes only the fixed 40,960 / 20 / 29 randomized-Sobol configuration and validates those constants before starting. The lower path-count arguments remain available in the worker adapter for small synthetic unit tests; they are not used by the production C4.4 runner.

## 4. Walk-forward runner and outputs

stage3_c4_experiment.py:
1. Re-runs the current C4.0 Data Gate against the supplied local SQLite files and blocks OOS unless its current status is PASS; then loads the canonical processed and decision-panel sources read-only.
2. Builds C4 target panel, causal EWMA scales and frozen own-history feature panel.
3. Iterates monthly expanding folds.
4. Fits shared pooled Gaussian and Student-t GARCH parameters once per fold.
5. Runs ten instrument tasks through one persistent maximum-five-worker process pool reused across all monthly folds (rather than repeatedly spawning/shutting down workers per fold).
6. Uses existing C4.3 train-only QR/POT fits with target-end purge.
7. Attaches realized H5/H20 outcomes only after forecasts have been generated.
8. Strips all realized forward-label fields before assembling one canonical C4 module snapshot per decision date; the Selector-facing contract contains forecasts/known-at-origin metadata only and remains NOT_PROMOTED.
9. Applies deterministic support gates before bootstrap; unsupported fixed-family slots receive p=1 without executing 9,999 unnecessary resamples. Supported cells retain the frozen 9,999-repetition procedure.
10. Computes all registered scores, bootstrap tests, Holm corrections, calibration gates and local verdicts.

Local outputs are written under data/gm_dataset/stage3_c4_4/:
- oos_forecasts.csv
- model_metrics.csv
- paired_comparisons.csv
- var_calibration.csv
- model_verdicts.csv
- pot_diagnostics.csv
- garch_mc_diagnostics.csv
- fold_metadata.json
- module_snapshots.jsonl
- run_metadata.json
- data_gate.json

Human-readable output:
- docs/research/global_macro_trading/reports/stage3_c4_4_oos_report.md

## 5. Safe execution boundary

Default command runs deterministic readiness checks only:

    python -m scripts.global_macro_research.stage3_c4_experiment

It does not load SQLite, fit models, simulate paths or inspect OOS results.

The full OOS experiment requires the explicit flag:

    python -m scripts.global_macro_research.stage3_c4_experiment --execute-oos

Do not use the explicit OOS command until the focused test suite and readiness checks have passed and the runner has been reviewed.

## 6. Required user-run tests

Focused C4.4 tests:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_evaluation -v
    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_experiment -v
    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_module -v

Complete focused C4 suite:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_data_gate scripts.global_macro_research.tests.test_stage3_c4_baselines scripts.global_macro_research.tests.test_stage3_c4_student_t scripts.global_macro_research.tests.test_stage3_c4_qr_pot scripts.global_macro_research.tests.test_stage3_c4_module scripts.global_macro_research.tests.test_stage3_c4_evaluation scripts.global_macro_research.tests.test_stage3_c4_experiment -v

Then run deterministic readiness:

    python -m scripts.global_macro_research.stage3_c4_experiment

**Execution provenance:** acceleration code and regression tests are committed. The assistant has not executed local tests, readiness checks, SQLite processing, monthly fold fits, 40,960-path randomized-QMC simulation, OOS scoring or bootstrap. No model verdict or Selector promotion has been produced.


## 7. Runtime optimization, protocol unchanged

- `build_oos_forecasts` creates one five-process `ProcessPoolExecutor` for the entire monthly walk-forward loop and shuts it down once after the final fold. `run_c4_fold_workers` accepts a caller-owned executor while preserving standalone ownership behavior for existing callers/tests.
- The 60 calibration and 120 paired-comparison families remain fixed. Before bootstrap, deterministic coverage, breach-count, matched-coverage, temporal-block and POT-cluster support gates are evaluated. Cells that cannot receive an inferential verdict skip resampling and retain status `INSUFFICIENT` with raw p=1 in the unchanged Holm family.
- Eligible cells still use 9,999 repetitions, 40-calendar-day blocks, seed 29 and the same no-wrap moving-block procedure. No path counts, thresholds, features, model specifications, folds, or decision rules were changed.
- No local benchmark or OOS run has been performed by the assistant. Runtime improvement must be measured on the user's machine after the focused tests; the largest expected savings are avoiding repeated Windows process startup and skipping resampling for unsupported cells.


## C4.4 compute optimization — compiled GARCH path recursion

A further compute-only optimization is committed on 2026-12-18:
- Gaussian and Student-t adapters now share one GARCH path-recursion helper. When Numba is installed, the recursion is compiled with njit(cache=True) and computes only requested H5/H20 cumulative outputs.
- If Numba is absent, the helper falls back to the vectorized NumPy recursion. This preserves portability, but does not provide the compiled-kernel speedup.
- The active backend (NUMBA or NUMPY) is recorded in run metadata.
- Worker origin iteration uses itertuples() instead of iterrows().
- Each instrument-fold worker records cumulative stage timings for QR/POT fitting, history extraction, EWMA, Gaussian GARCH, Student-t GARCH and QR/POT forecasting. Summed worker seconds are not wall-clock elapsed time.
- A deterministic regression test compares the compiled/fallback helper against the reference vectorized recursion.

No model, target, feature, fold, simulation budget, precision gate, bootstrap or inference rule is changed. No local test, runtime benchmark or OOS experiment has been run by the assistant. The one-hour target remains unverified.


## C4.4 Student-t inverse-CDF acceleration and parent-fit instrumentation — 2026-12-18

Qwen's code audit identified the Student-t inverse-CDF call as the dominant candidate bottleneck. The finding is structurally credible because pooled `nu` is fixed for the full monthly fold while `stdtrit` was evaluated independently for every Sobol uniform at every origin.

Implemented numerical-only acceleration:
- A fold-specific cubic spline approximates `t_ppf` in normal-score coordinates on u ∈ [0.001, 0.999], using 4,097 z-grid nodes.
- Outside that central interval, exact `scipy.special.stdtrit` is used. No tail extrapolation.
- Each table is validated against exact SciPy on 4,097 deterministic probabilities; max absolute quantile error must be <=1e-9 or execution fails explicitly.
- Tables are cached by pooled `nu` within each worker process.
- Forecast records include transform backend, validation error and exact-tail fallback count.
- Student-t fit now computes the padded squared-return matrix once outside the SLSQP objective rather than recomputing it on every objective evaluation.
- Parent fold preparation now records initial-variance, Gaussian-fit, Student-t-fit and total elapsed seconds. Fold metadata exposes this separately from worker timings.

Protocol v3 documents the numerical transform revision. README stale 500,000-path execution statements were corrected to the active v2 40,960-path Sobol contract.

**Evidence status:** code and documentation committed; assistant did not run repository tests, readiness or full OOS. A local isolated microbenchmark on this environment showed the central spline transform faster than calling exact `stdtrit` for every draw, but this is not a user-machine benchmark and does not establish end-to-end runtime. The one-hour target remains unverified. Analytic-gradient changes, fit pipelining, C++ and other secondary optimizations are deferred until parent/worker timing data identifies their value.


### C4.4 secondary hot-path cleanup — 2026-12-18

The Qwen audit also identified repeated per-origin pandas/index work. Implemented the low-risk cases:
- `forecast_origin_models` accepts the already-resolved origin row from the worker's `itertuples()` loop, avoiding a full instrument-panel boolean scan for every origin. The original DataFrame lookup path remains available to existing callers.
- The realized-target MultiIndex is now built once per OOS run and reused across monthly folds instead of rebuilding it for every fold.
- Execution metadata is normalized to JSON-safe values once per fold and reused across that fold's daily module snapshots rather than recursively normalizing the same worker metadata for every date.
- Added regression coverage for the pre-resolved-origin path and cached target lookup path.

These are lookup/serialization changes only; no forecast values, target labels, model parameters, fold membership or statistical criteria are changed. Parent fit timing is now separately visible, so the proposed fit/worker pipelining and analytic Student-t gradient remain deferred until measured evidence justifies them.
