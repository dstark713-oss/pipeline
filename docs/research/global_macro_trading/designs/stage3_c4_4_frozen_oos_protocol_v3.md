# Stage 3 / C4.4 — Frozen OOS protocol v3: Student-t inverse-CDF implementation

**Status:** FROZEN / OWNER DIRECTED IMPLEMENTATION REVISION  
**Revision date:** 2026-12-18  
**Parent statistical/compute protocol:** `stage3_c4_4_frozen_oos_protocol_v2.md`

## 1. Scope of this revision

This version changes only the numerical implementation used to transform the Student-t GARCH model's existing scrambled Sobol uniforms into standardized Student-t innovations.

All statistical rules and all v2 compute settings remain in force:
- Same ten instruments, H5/H20, five model families and own-history information set.
- Same monthly expanding folds, PIT/purge rules, fitted pooled Student-t parameter `nu`, and standardized Student-t distribution.
- Same 40,960 paths per origin, 20 independent scrambled Sobol replicates × 2,048 paths, deterministic seeds and common uniforms with Gaussian GARCH.
- Same GARCH recursion, VaR/ES estimators, MC precision gates, scoring, support gates, bootstrap, Holm families and verdict criteria.
- No changes to the Selector contract or promotion state.

## 2. Numerical transform

For each pooled monthly fold, `nu` is fixed and shared across all instruments/origins in that fold. The exact target transform remains:

`epsilon = sqrt((nu - 2) / nu) * t_ppf(u; nu)`

The implementation uses a cubic spline approximation of `t_ppf(u; nu)` in normal-score coordinates `z = Phi^{-1}(u)` only on the central probability interval:

`u ∈ [0.001, 0.999]`

The spline grid has 4,097 equally spaced z nodes. It is built from exact `scipy.special.stdtrit(nu, Phi(z))` values and evaluated with the cubic coefficients using vectorized Horner evaluation.

For uniforms outside the central interval, the implementation calls exact `scipy.special.stdtrit`. There is no extrapolation into either tail. The existing clipping to the open floating-point interval remains unchanged.

## 3. Numerical acceptance gate

Each table is built once per distinct pooled `nu` per worker process and cached. Before use, it is checked against exact SciPy inverse-CDF values on a deterministic grid of 4,097 probabilities spanning the full central interval.

Required condition:

`max(abs(t_ppf_spline(u; nu) - stdtrit(nu, u))) <= 1e-9`

If the check fails, table construction raises an error and the worker task fails explicitly; it does not silently use an unvalidated approximation. The production readiness check performs the same validation for a representative `nu=8.0`.

Each Student-t forecast records the transform backend, maximum absolute error from table validation, and number of uniforms sent through exact tail fallback.

The transform error is in raw Student-t quantile units; standardized innovation error is no larger because `sqrt((nu-2)/nu) <= 1`.

## 4. Numerical reference and fallback

Exact `scipy.special.stdtrit` remains the reference implementation and the production fallback for tail uniforms. Tests compare the accelerated transform with exact SciPy across the supported `nu` range, including boundary values 2.05 and 200, and include extreme uniforms that must take the exact path.

No Cornish-Fisher approximation, fitted distribution substitution, tail extrapolation, alternate degrees-of-freedom estimate or random-number change is permitted.

## 5. Execution and governance

This is a numerical implementation revision, not a change to the Student-t model or C4.4 inferential protocol. It is explicitly versioned because the numerical implementation is part of reproducibility provenance.

The implementation must pass the focused Student-t tests and the full C4 readiness suite before another OOS run. The actual runtime improvement and the one-hour target remain unverified until a complete user-side run. No speedup is inferred from microbenchmarks alone.