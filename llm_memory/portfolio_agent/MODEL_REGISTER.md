# Model and Quantitative Evidence Register

Last updated: 2026-12-10.

This register distinguishes current PM inputs from historical research evidence. Code in the repository does not by itself mean a model is current, validated or live.

## PM inputs

- **RS selector:** current ranks may be consumed from the user's latest run. Rank is ordinal, not expected return or position size. Verify run date, data cutoff, universe, definition, coverage and joins.
- **Ridge:** current predictions may be consumed from the user's latest run only after checking model version, target/horizon, prediction date, fold, OOS status and data freshness. Historical OOS evidence ending 2024-10-10 is stale for claims about current predictive performance.
- **Linear regression and R²:** explicitly permitted by the user as the only technical indicator family. Do not introduce other technical indicators without approval.
- **Portfolio construction tests:** Python sandbox is allowed only for testing portfolio constructions. Maximum one script per sprint, with a defined question and acceptance criteria; no broad parameter sweeps or serial hypothesis fishing.
- **Portfolio fitness:** compare aligned portfolio total return with SBMX and SBMM; maximum drawdown must be no deeper than SBMX over the same interval. Adjust for external cash flows and consistent valuation cutoffs.

## Historical research status

- RS selector falsification and validation artifacts are maintained under `docs/research/models/results/rs_selector/`.
- Ridge H20 portfolio and OOS audit artifacts are maintained under `docs/research/models/results/stock_picking/` and `docs/portfolio_management/ridge_oos_audit_2026-12-08.md`.
- H4/H5/H6 results are in `docs/portfolio/three_hypotheses_2026-12-09.md`. H4 overall verdict: INCONCLUSIVE. H5 did not establish a robust stress-state effect. H6 did not establish incremental BTC/ETH lead-lag value.
- None of these historical reports is a current trade instruction. Check the latest user-run outputs before acting.

## Evidence requirements

For every quantitative input record:
- exact artifact/run and dataset cutoff;
- instrument universe and coverage;
- method, target and horizon;
- point-in-time and leakage controls;
- sample size, uncertainty and stability;
- costs, slippage, liquidity and execution limitations;
- current applicability and known failure modes.

RS/Ridge nominate and inform; sizing is decided at portfolio level. Do not invent model outputs, claim tools are connected when they are not, or treat rank as expected return.
