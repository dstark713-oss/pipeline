# Stage 3 / C4.2 — Pooled Student-t GARCH(1,1)

**Status:** implementation and synthetic tests committed; user reported focused tests PASS on 2026-12-17. No fold fit or OOS experiment executed.  
**Date:** 2026-12-16  
**Parent:** C4.0 Data Gate PASS; C4.1 baseline adapters accepted after user reported all focused tests passed.

## Frozen model contract

The Student-t model changes the innovation distribution only. It retains:
- all ten instruments in the pooled fit;
- monthly expanding training cutoff and strict PIT;
- the H3-B pooled initial-variance convention;
- one shared omega, alpha and beta;
- the H3-B GARCH(1,1) conditional variance recursion;
- separate finite return segments per instrument;
- equal instrument weighting of each instrument's mean log-likelihood contribution;
- conditional path simulation for cumulative H5/H20 VaR and ES.

The additional parameter is one shared degrees-of-freedom value nu, estimated from training data with nu > 2. The optimizer uses the bounded numerical domain 2.05 <= nu <= 200. This is a numerical safeguard, not a second model or a data-selected threshold. Boundary estimates are exposed in fit diagnostics.

## Standardized Student-t innovations

For raw Student-t draw T with nu degrees of freedom and variance nu/(nu-2), the model innovation is:

    z = T * sqrt((nu - 2) / nu)

Therefore E[z]=0 and Var[z]=1. The conditional return model is:

    r_t = sqrt(h_t) * z_t
    h_t = omega + alpha * r_(t-1)^2 + beta * h_(t-1)

The likelihood uses the density of this unit-variance standardized Student-t, including the scale Jacobian. The Gaussian H3-B estimator is not modified.

## Pooled fit

fit_student_t_garch_fold(series, fold_start):
- uses only raw returns with source dates strictly before fold_start;
- retains finite segments and does not bridge gaps;
- calculates pooled initial variance with the same per-instrument mean-square aggregation as H3-B;
- constructs a pooled likelihood with one shared parameter set;
- averages each active instrument's mean negative log likelihood with equal instrument weight;
- optimizes omega, alpha, beta and shared nu under positivity and alpha+beta<0.999 constraints;
- returns explicit failure status and optimizer message rather than fallback.

The Student-t objective is the proper standardized Student-t likelihood, not Gaussian QMLE with a post-hoc t quantile.

## Conditional path simulation

student_t_garch_path_forecasts:
- filters the latest finite asset history with the existing H3-B GARCH filter;
- calculates the next conditional variance with the unchanged recursion;
- simulates standardized Student-t innovations using the fitted shared nu;
- recursively evolves variance with the same omega/alpha/beta;
- uses common paths for all requested horizons, including H5 and H20;
- reports lower 5% VaR, ES, forecast variance/scale, and batch Monte Carlo numerical-error diagnostics.

Failed fit statuses propagate. No Gaussian or EWMA fallback is permitted.

The initial implementation inherited C4.1's provisional 100,000 paths / 20 batches / seed 29. This was superseded by the owner-approved C4.4 contract: 500,000 paths per origin, exactly 20 batches × 25,000, base seed 29. The production runner enforces the fixed MC precision gate (VaR SE <=1%, ES SE <=2% of causal EWMA H-scale); failures become INSUFFICIENT_MC_PRECISION without path increase or rerun.

## Files

- scripts/global_macro_research/stage3_c4_student_t.py
- scripts/global_macro_research/tests/test_stage3_c4_student_t.py

Run:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_student_t -v

Combined C4 focused tests:

    python -m unittest scripts.global_macro_research.tests.test_stage3_c4_data_gate scripts.global_macro_research.tests.test_stage3_c4_baselines scripts.global_macro_research.tests.test_stage3_c4_student_t -v

## Synthetic test coverage

- standardized Student-t variance is approximately one;
- standardized density matches SciPy's Student-t density with the correct scale Jacobian;
- invalid nu is rejected;
- Student-t variance filter matches H3-B GARCH recursion;
- one-step Student-t path quantile matches the analytical distribution within Monte Carlo tolerance;
- deterministic simulation and explicit fit-failure propagation;
- insufficient training history returns an explicit status.

## Boundary

The user reported that the focused Student-t test suite passed without failures on 2026-12-17. This is user-run test evidence; the assistant did not independently execute the local suite. No real fold has been fitted, no Gaussian-vs-Student-t OOS comparison has been run, and no model verdict is claimed. C4.3 QR/POT remains the next implementation stage after C4.2 tests are reviewed.
