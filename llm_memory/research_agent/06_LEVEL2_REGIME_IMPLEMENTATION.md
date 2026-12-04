# Level 2 implementation checkpoint and reasoning standard

Updated: 2026-12-04

## User-approved research scope

Level 2 is a quantitative panel-state study. Macroeconomic variables, fundamentals, economic calendar effects, trader technical indicators, selector changes, sizing and portfolio testing are outside this stage.

The frozen classifier is Breadth × Dispersion:
- Breadth: trailing 20-session mean of daily PIT TOP50 positive-return share minus negative-return share.
- Dispersion: trailing 20-session median of daily cross-sectional MAD.
- High/low dispersion threshold: median of the previous 240 smoothed-dispersion observations, excluding the current date.
- Four deterministic states; no label during warm-up.
- No threshold tuning against selector outcomes.

The outcome is the paired date-level difference in Top-10 lift:
Target B + Ridge H20 minus frozen RS 240/60.
Use only wf1-wf4 and the same Stage 4 complete-case cohort. Exclude final_lockbox.

Inference:
- One primary 3-df HAC/Newey–West Wald omnibus test, lag 299.
- Three predeclared contrasts with Holm correction.
- Four conditional regime mean estimates, HAC uncertainty and Holm correction.
- Minimum cell count: 100 dates overall and 20 dates in each OOS fold.
- Moving-block bootstrap within folds, lengths 120/240/300, 1,000 replications.
- Treat effective block counts as a limitation, not independent observations.

Implementation paths:
- scripts/experiments/stock_picking/level2_regime.py
- scripts/experiments/stock_picking/cli/run_level2_regime.py
- scripts/experiments/stock_picking/tests/test_level2_regime.py
- Design: docs/research/models/LEVEL2_REGIME_DESIGN_01.md

The implementation reuses the existing PIT panel, read-only adjusted-price loader and Stage 4 daily metrics. It does not rebuild EDA2, earlier stages, panel data, or SQLite. Machine outputs remain ignored/local. The human report must be reviewed before it is committed.

## Reasoning quality standard requested by the user

The user explicitly praised the 2026-12-04 Level 2 design discussion and asked that its reasoning quality be treated as an example for future work. Preserve the following method, not a particular answer or conclusion:

1. Start with the exact research question and its decision relevance.
2. State scope boundaries and exclusions before designing tests.
3. Reuse existing evidence and infrastructure; do not rebuild work without a reason.
4. Distinguish a meaningful hypothesis from a merely elegant technical construction.
5. Freeze operational definitions, thresholds, sample and inference before looking at outcomes.
6. Make the statistical estimand explicit; choose inference that respects time dependence and the actual observational unit.
7. Keep engineering proportional to the question. Prefer one transparent, testable path over framework-building.
8. Add fail-closed checks where silent data mismatches could change the estimand.
9. Separate descriptive evidence, confirmatory evidence and economic interpretation.
10. Do not skip research sequence stages to create a premature portfolio result.
11. When evidence is unavailable, state the limitation plainly. Never imply that code was run on local user data when it was not.
12. After a negative or inconclusive result, propose the next economically/statistically meaningful hypothesis rather than endless diagnostics of a failed one.

Tone can remain direct and skeptical. Do not confuse confidence in a well-specified method with confidence in an unobserved empirical result.

## Current execution status

- Synthetic tests for regime warm-up, strictly historical threshold, paired selector date matching, lockbox exclusion and inference/bootstrap output passed in the assistant's isolated working environment.
- Full-data execution is pending the user's local environment because the local Parquet and adjusted SQLite files are not available in the assistant's current runtime.
- Do not record empirical Level 2 findings until the user runs the CLI and the resulting report is reviewed.
