> **Completed historical implementation contract (2026-12-09).** The run is reported in `three_hypotheses_2026-12-09.md`. Do not rerun mechanically; this document is retained for reproducibility, not as a current PM allocation method.

# Three-hypothesis research pass — implementation contract

One runner implements H4 (Ridge H20 volatility overlay), H5 (global macro stress state), and H6 (BTC/ETH lead-lag). The rejected 2026-12-08 hypotheses 1A/1B/2A are not rerun.

## Ridge fold policy
The user explicitly authorized consuming the Ridge final_lockbox. The runner includes every Ridge Target B / H20 fold present in the prediction artifact, including final_lockbox. This is a one-time historical research choice. The lockbox is no longer an untouched holdout. No model is retrained.

## H4
Select Ridge TOP10 by stored prediction within each date and fold. Compute trailing 60-observation realized volatility from adjusted closes, rank within the PIT TOP50, and remove names above the 80th percentile. Compare baseline equal-weight TOP10, a filtered strategy retaining original 10% name weights with the residual invested in SBMM when its adjusted-close history is available, and a filtered strategy renormalized to full exposure. If SBMM history is absent, the residual cash is marked at zero and the report flags that lower-bound approximation. Use overlapping H20 observations for inference and a separately thinned non-overlapping H20 path for drawdown diagnostics.

## H5
Predefined stress state: VIX five-observation return and US10Y five-observation yield change are both above expanding prior-only 80th percentiles, after a 252-observation warm-up. Feature windows must stay inside one continuity segment and be no more than four calendar days stale. Compare forward H1/H5/H20 returns across seven index/crypto/MOEX series; report HAC intervals, block-bootstrap intervals, and Holm-adjusted p-values.

## H6
Baseline OLS uses the target market's own lag-1 return, VIX lag-1, and US10Y lag-1. Extended OLS adds BTC and ETH lags 1–3. Train-only standardization; expanding walk-forward with 50% initial history and four chronological test blocks; purge before each test block. Outcomes H1/H5. Report OOS RMSE, OOS R² delta, HAC inference on paired squared-error improvement, block bootstrap, and Holm adjustment.

## Inputs and outputs
Read-only inputs: data/processed/top50/top50_panel.parquet; data/processed/moex_daily_adjusted.sqlite; data/interim/stock_picking/models/combined_model_predictions.parquet; data/gm_dataset/global_macro_decision_panel.sqlite.

Outputs: docs/portfolio/three_hypotheses_2026-12-09.md and data/portfolio_research/three_hypotheses_2026-12-09.json (Git-ignored).

The runner vectorizes PIT volatility ranking, date-level portfolio aggregation, bootstrap sampling, and OLS matrix solves with pandas/NumPy and numpy.linalg.lstsq. No C++ extension is introduced because the remaining loops are over a small number of folds/models, not a heavy inner numerical loop; a compiled extension would add build and maintenance cost without a credible runtime win.

## Deterministic decision gates

- H4 fold PASS requires the cash-retaining overlay to lower annualized volatility and improve maximum drawdown versus Ridge TOP10, while the 100%-exposure control improves Sharpe versus baseline. Overall H4 PASS requires at least 3 of 4 walk-forward folds to PASS and the consumed final_lockbox not to REJECT. A failed fold is reported, not averaged away.
- H5 PASS requires a positive stress-state return difference, positive HAC and block-bootstrap lower bounds, and Holm-adjusted p < 0.05. REJECT if the difference is non-positive or the HAC upper bound is below zero; otherwise INCONCLUSIVE.
- H6 PASS requires positive OOS MSE improvement, positive HAC and block-bootstrap lower bounds, positive incremental OOS R², and Holm-adjusted p < 0.05. REJECT if OOS MSE improvement or incremental OOS R² is non-positive; otherwise INCONCLUSIVE.
- H6 incremental OOS R² is calculated against the common test-sample mean reference; RMSE and paired squared-error improvement are the primary model-comparison statistics.

Missing artifacts or schema failures produce a BLOCKED diagnostic rather than a fabricated result.

## Boundaries
Macro decision timestamps are date-based approximations, not intraday publication-time certification. Forward horizons count usable observations, not certified exchange sessions. No transaction costs, slippage, market impact, or verified futures execution/roll series are modeled. No allocation, position size, or trade is generated.


## First-run debugging checkpoint (2026-12-09)

The first user-run attempt stopped during H4 report assembly with `AttributeError: 'DataFrame' object has no attribute 'exposure'`. The vectorized daily aggregation had `n_kept` but had not materialized the derived exposure column still used by the fold report. Fixed in runner commit `2ad33824574479abd59f29080421d5f7d0f52a8b`: `daily["exposure"] = daily["n_kept"] / 10`; the residual SBMM sleeve uses `1 - exposure`. Regression test added in `2120c9627f5ae4ab92410b9bb547fed9292e6662`.

This is a code correction only. The first run remains BLOCKED/INVALID; no H4/H5/H6 result exists until the corrected local unit tests and full runner complete successfully.


## Second-run debugging checkpoint (2026-12-09)

The second user-run attempt stopped in H5/H6 with `DatabaseError: no such table: observations`. The runner was connected to `global_macro_decision_panel.sqlite`, which intentionally exposes `decision_points`, `features`, and `forward_targets`; it does not contain the raw processed `observations` table. The runner was querying the wrong schema through the correct connection.

Fixed in runner commit `f8ad7d44b31d43e77bbac6ee4ce11c30eae17b07`: `obs_lags` now reads the PIT `features` table, using `feature_return` / `feature_yield_change_bps` and exact interval endpoints. Continuity segments are reconstructed from `feature_change_start_date` matching the prior `source_observation_date`. Tests were migrated to the decision-panel schema and expanded to assert that a break invalidates multi-lag continuity (`bedb9668baba1c71a97eac0bf2baa154442752a3`, `8721f22e2d67647aab952e3b5e00f21e9d8e8a91`).

No local tests or full data run have been performed by the agent. No H4/H5/H6 conclusions exist yet. Pull main and rerun the focused unit suite before the full pass.


## Third debugging checkpoint: corrected test fixture (2026-12-09)

The user-reported focused test run failed only in test_lags_strictly_prior_and_segment_safe: the fixture did not contain the expected .04 observation, and a prior attempted extension duplicated source date 2020-01-04. The test fixture was corrected to contain unique dates and an explicit continuity break at 2020-01-05, followed by a valid .04 change ending 2020-01-06. The final decision date 2020-01-08 tests strict prior-only availability. Assertions now check lag 1 .04, lag 2 null, and lag 3 null (the latter proves that the lag calculation does not cross the segment break).

Commits: c10b097b621d25dea612bcc9204b41d470952d29; 19d12ff9a253d1fbc6f919c7e34678a57b40be2f. No local test execution by agent. User must pull and rerun tests before full runner.
