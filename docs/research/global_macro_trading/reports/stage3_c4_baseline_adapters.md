# Stage 3 / C4.1 — EWMA-Gaussian and Gaussian GARCH baseline adapters

**Status:** implementation committed; user reported focused synthetic tests passed; C4.1 accepted. No OOS experiment executed.  
**Date:** 2026-12-16  
**Parent gate:** C4.0 Data Gate PASS (user-run report).

## Scope

C4.1 implements only the two approved distributional baselines:
- EWMA(0.94) + Gaussian innovation mapping;
- existing pooled Gaussian GARCH(1,1) + conditional Gaussian path simulation.

No Student-t likelihood, QR, POT-GPD, model comparison, OOS scoring, bootstrap inference, portfolio metric or Risk Manager integration is included.

## EWMA-Gaussian adapter

The adapter calls the existing H3-B _ewma_forecast and does not implement a second EWMA recursion. For horizon H it obtains the existing cumulative variance forecast V_H, sets s_H = sqrt(V_H), then returns lower-tail return VaR and ES:

- VaR_0.05 = s_H × Phi^-1(0.05)
- ES_0.05 = -s_H × phi(Phi^-1(0.05)) / 0.05

The initial pooled variance is recomputed from raw returns strictly before the monthly fold start using the same H3-B per-instrument mean-square aggregation. At each origin, the EWMA history is cut at that instrument's source close available before the decision timestamp.

## Gaussian GARCH adapter

Fold fitting calls the unchanged H3-B _fit_pooled_garch(series, fold_start, rolling_years=None). This is the monthly expanding pooled Gaussian quasi-likelihood fit: one shared omega/alpha/beta and pooled initialization; instrument sequences remain separate in the likelihood/filter. It is not a new GARCH estimator.

For an origin, the adapter:
1. takes only that instrument's returns through the source close;
2. filters its latest finite segment with the existing H3-B _garch_filter;
3. calculates the next conditional variance from the last observed return and filtered variance;
4. simulates Gaussian shocks recursively through the GARCH(1,1) variance equation;
5. accumulates the same paths to H5 and H20 and estimates the lower 5% VaR and conditional ES from simulated cumulative returns.

A failed pooled GARCH fit produces a failed/missing GARCH forecast status. It is never replaced with EWMA output.

## Initial simulation controls

The initial adapter used 100,000 paths, 20 equal batches, seed 29. This provisional default was superseded by the owner-approved C4.4 contract: 500,000 paths per origin, 20 batches × 25,000, base seed 29. Each origin's stream is deterministically keyed by the base seed, instrument ID and decision date. The same simulated path generates H5 and H20 outcomes.

Batch-to-batch standard errors for VaR and ES are reported as Monte Carlo numerical-error diagnostics. They are not statistical confidence intervals for the true conditional quantile/ES.

The frozen C4.4 runner enforces the 500,000-path contract and the owner-approved MC precision tolerances (VaR SE <=1%, ES SE <=2% of causal EWMA H-scale). Failed precision becomes INSUFFICIENT_MC_PRECISION; no path increase or rerun is permitted. The lower path-count arguments remain only for small synthetic unit tests.

## Files

- scripts/global_macro_research/stage3_c4_baselines.py
- scripts/global_macro_research/tests/test_stage3_c4_baselines.py

Focused test command:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_baselines -v

Combined C4.0/C4.1 focused tests:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_data_gate scripts.global_macro_research.tests.test_stage3_c4_baselines -v

## Test coverage

Synthetic tests cover:
- Gaussian lower-tail VaR/ES sign and ordering;
- exact reuse of the H3-B EWMA variance forecast;
- preservation of EWMA failure status;
- Gaussian GARCH constant-variance limiting case;
- deterministic simulation;
- propagation of failed GARCH fit status without fallback;
- rejection of invalid/nonstationary GARCH parameters;
- per-origin output for both models and both horizons.

## Boundary

The user reported that the focused synthetic test suite passed without failures. C4.1 is accepted as an implementation stage. No model is promoted and no OOS experiment is authorized by this implementation note.
