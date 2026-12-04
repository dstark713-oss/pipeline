# Current next steps

## Layer 3 — Volatility direction forecast (implementation committed; local validation pending)

- Frozen selector remains RS 240/60 TOP10.
- Primary portfolio comparator is **pure equal-weight RS TOP10 (10% per name)**, not Layer 2 B. Layer 2 B is a cash-heavy variance-suppression mapping and failed to establish superior CAGR/Sharpe/Calmar; it is not the portfolio success benchmark.
- Layer 3 implementation lives in `scripts/experiments/rs_rv_direction/`; report/output locations are documented in its README.
- First action: run synthetic tests, inspect any failures, then execute full-history pipeline locally and push generated aggregate artifacts for review. Do not claim code publication equals test/full run.
- Forecast gate: paired OOS Brier skill vs fold prevalence baseline, block bootstrap and Holm correction; AUC is secondary.
- Economic gate: dynamic forecast allocation vs equal-weight RS and exact date-wise randomized permutation of the dynamic weight multiset across the same RS names (preserves each date's invested/cash and weights, randomizes name assignment).
- If predictive skill exists without economic improvement, record predictive information but no portfolio value. If only lower exposure/volatility, do not call it forecasting success.
- Layer 4 remains deferred. No parameter/feature mining to rescue a failed Layer 3.
