# Stage 3 / C4.3 — Quantile Regression and EVT/POT-GPD implementation

**Status:** IMPLEMENTED / COMMITTED / ACCEPTED after user-reported focused tests PASS  
**Date:** 2026-12-17  
**Scope:** C4.3 adapters and bounded C4 module assembly. No OOS run, model verdict or Selector promotion.

## 1. Committed implementation

- `scripts/global_macro_research/stage3_c4_qr_pot.py`
- `scripts/global_macro_research/stage3_c4_module.py`
- `scripts/global_macro_research/tests/test_stage3_c4_qr_pot.py`
- `scripts/global_macro_research/tests/test_stage3_c4_module.py`
- Architecture decision: `docs/research/global_macro_trading/reports/stage3_c4_module_architecture.md`

The implementation uses the approved ten-instrument universe and H5/H20 cumulative-return targets. QR and POT-GPD are fitted separately per instrument × horizon × monthly expanding fold. No cross-asset predictor or trigger is added.

## 2. Quantile Regression

- Target: standardized cumulative loss `L = -R_H / s_EWMA,H`.
- Forecast: conditional 95th percentile of standardized loss, transformed to lower-return VaR(5%) by multiplying by the current causal H-horizon EWMA scale and changing sign.
- Fixed predictors:
  1. `log(RV5 / RV20)`;
  2. downside share of RV20;
  3. latest negative return standardized by causal EWMA daily volatility.
- The 20-return feature history must be contiguous and finite. Missing features are not imputed.
- Predictor means/scales are estimated on the training rows only.
- The linear quantile regression is solved as the exact pinball-loss linear program with SciPy HiGHS; no feature search or hyperparameter tuning.
- QR does not estimate ES. Its ES field is deliberately null with `NOT_ESTIMATED_BY_QR`; no arbitrary ES proxy is fabricated.

## 3. EVT / POT-GPD

- Target: the same train-only standardized H-horizon loss as QR.
- The numerical threshold is the 90th percentile of admissible training losses, estimated separately for each instrument/horizon/fold. The 90% quantile is fixed; no threshold sweep.
- Exceedance probability `p_u`, GPD shape `xi` and scale `beta` are estimated from that fold's training sample only.
- GPD is fitted by maximum likelihood with location fixed at zero for positive excesses.
- VaR(5%) is extrapolated from the fitted tail using the empirical `p_u`.
- ES is emitted only when `xi < 1` and the result is finite. If `xi >= 1`, VaR remains available while ES is null and marked `INFINITE_ES`.
- Threshold, GPD parameters and EWMA normalization are never fitted on OOS outcomes.
- The expanding-fold training selector enforces both `decision_date < fold_start` and strict `target_end_close_date < fold_start`, matching the C4 Data Gate's admissibility rule.

### Provisional numerical guards

- QR requires at least 100 complete training rows.
- POT requires at least 30 threshold exceedances and at least 60 finite training rows.

These are explicit numerical-estimation guards, not independent-tail-episode counts and not OOS pass criteria. They have not been approved as final inferential sufficiency thresholds. C4.4 must review and freeze their evaluation role before any OOS run; the code returns `INSUFFICIENT_*` rather than silently lowering them.

Overlapping H5/H20 targets remain dependent. This C4.3 point-estimation adapter does not claim independent exceedances or provide bootstrap confidence intervals. Dependence-aware inference remains part of the separately frozen C4.4 protocol.

## 4. One C4 module and bounded execution

The architecture is committed separately in `stage3_c4_module_architecture.md`.

- Ten instrument-level tasks are dispatched to a process pool capped at five workers.
- `threadpoolctl` is required; parent pooled fits and each worker are limited to one numerical-library thread. The runner fails fast if this dependency is missing.
- The parent computes the pooled Gaussian GARCH fit once per fold and the pooled Student-t GARCH fit once per fold. Their parameters are shared with all ten workers.
- Each worker handles one instrument, both horizons and all five model families.
- Parent loads/prepares data; workers receive compact instrument-level data and fold parameters.
- Worker failures are localized to the instrument and represented as failed rows. Other instrument tasks can complete.
- Execution metadata records submitted/completed tasks, worker PIDs, configured cap and observed peak concurrency.

The collector creates one canonical `C4_MARGINAL_TAIL_RISK` module with the fixed ten-instrument registry, two horizons and five model slots. Missing/failed/insufficient models remain explicit in the registry; no C4-per-instrument modules are emitted.

The research output carries all candidate forecasts. The Selector-facing field remains `NOT_PROMOTED` with no selected forecast until C4.4 and an explicit owner promotion decision.

## 5. Tests

Focused commands:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_qr_pot -v
    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_module -v

Combined C4 focused suite:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_data_gate scripts.global_macro_research.tests.test_stage3_c4_baselines scripts.global_macro_research.tests.test_stage3_c4_student_t scripts.global_macro_research.tests.test_stage3_c4_qr_pot scripts.global_macro_research.tests.test_stage3_c4_module -v

Coverage includes frozen feature calculations, missing-feature handling, QR fit/quantile sign/ES omission, 90% POT threshold, GPD VaR/ES and infinite-ES handling, explicit insufficient support, target-end purge, five-worker cap, ten-task execution, fixed ten-instrument assembly, duplicate-key rejection and strict JSON normalization.

## 6. Execution boundary

The user reported that the focused C4.3 QR/POT and canonical module test suites passed. This is user-run synthetic-test evidence; the assistant did not independently execute the local suite.

Not run: real SQLite processing, monthly fold model fitting, OOS VaR/ES comparison, dependence-aware bootstrap or Selector integration. Passing synthetic tests validates the tested code contracts only; it does not establish forecast quality or statistical survival.

The next stage is C4.4 under the frozen protocol `docs/research/global_macro_trading/designs/stage3_c4_4_frozen_oos_protocol.md`. No OOS run is authorized until the C4.4 runner and readiness checks are implemented and reviewed.
