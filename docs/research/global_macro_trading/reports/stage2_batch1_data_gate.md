# Stage 2 / Batch 1 — focused availability gate

Read-only, hypothesis-specific checks. Broad source-data quality and coverage are inherited from the closed Stage 0 audit and are not repeated here.

## Processing lineage

- processing_version: 2026-12-14-mox-working-saturday-v5
- panel source_processing_version: 2026-12-14-mox-working-saturday-v5
- sample_upper_bound_inclusive: processed=2026-12-01; panel=2026-12-01
- source_inventory_fingerprint: processed=49582c3549e38b221606f5a3261151bdc7ce025ca7f104fd9f95a4f58338876f; panel=49582c3549e38b221606f5a3261151bdc7ce025ca7f104fd9f95a4f58338876f
- decision_timestamp_rule: 00:05 UTC on D; features use only observations dated before D
- decision_points: n=13484; dates=1990-01-02..2026-12-02
- processed/panel lineage match: OK

## B1-A — rate-feature and matched-target availability

- features required schema: OK
- forward_targets required schema: OK
- feature freshness convention: 00:05 UTC on D; features use only observations dated before D
- PIT limitation: DATE_BASED_APPROXIMATION is the approved first-cycle convention, not certified publication-time PIT.

### Matched eligible decision dates

Counts below intersect each rate-feature availability cohort with a valid target row on the same decision date. Age caps are descriptive sensitivity cohorts (1/3/7/14 calendar days), not approved freshness rules.

| Rate feature cohort | Target | Horizon | Rate dates | Target dates | Matched dates |
|---|---|---:|---:|---:|---:|
| US13W age≤1d | NASDAQ100_INDEX | H5 | 9224 | 13475 | 9219 |
| US13W age≤1d | NASDAQ100_INDEX | H20 | 9224 | 13454 | 9204 |
| US13W age≤1d | SP500_INDEX | H5 | 9224 | 13475 | 9219 |
| US13W age≤1d | SP500_INDEX | H20 | 9224 | 13454 | 9204 |
| US13W age≤1d | BTCUSDT_SPOT | H5 | 9224 | 4454 | 3055 |
| US13W age≤1d | BTCUSDT_SPOT | H20 | 9224 | 4439 | 3045 |
| US13W age≤3d | NASDAQ100_INDEX | H5 | 13166 | 13475 | 13158 |
| US13W age≤3d | NASDAQ100_INDEX | H20 | 13166 | 13454 | 13137 |
| US13W age≤3d | SP500_INDEX | H5 | 13166 | 13475 | 13158 |
| US13W age≤3d | SP500_INDEX | H20 | 13166 | 13454 | 13137 |
| US13W age≤3d | BTCUSDT_SPOT | H5 | 13166 | 4454 | 4357 |
| US13W age≤3d | BTCUSDT_SPOT | H20 | 13166 | 4439 | 4342 |
| US13W age≤7d | NASDAQ100_INDEX | H5 | 13439 | 13475 | 13431 |
| US13W age≤7d | NASDAQ100_INDEX | H20 | 13439 | 13454 | 13410 |
| US13W age≤7d | SP500_INDEX | H5 | 13439 | 13475 | 13431 |
| US13W age≤7d | SP500_INDEX | H20 | 13439 | 13454 | 13410 |
| US13W age≤7d | BTCUSDT_SPOT | H5 | 13439 | 4454 | 4445 |
| US13W age≤7d | BTCUSDT_SPOT | H20 | 13439 | 4439 | 4430 |
| US13W age≤14d | NASDAQ100_INDEX | H5 | 13446 | 13475 | 13438 |
| US13W age≤14d | NASDAQ100_INDEX | H20 | 13446 | 13454 | 13417 |
| US13W age≤14d | SP500_INDEX | H5 | 13446 | 13475 | 13438 |
| US13W age≤14d | SP500_INDEX | H20 | 13446 | 13454 | 13417 |
| US13W age≤14d | BTCUSDT_SPOT | H5 | 13446 | 4454 | 4452 |
| US13W age≤14d | BTCUSDT_SPOT | H20 | 13446 | 4439 | 4437 |
| US5Y age≤1d | NASDAQ100_INDEX | H5 | 9234 | 13475 | 9229 |
| US5Y age≤1d | NASDAQ100_INDEX | H20 | 9234 | 13454 | 9214 |
| US5Y age≤1d | SP500_INDEX | H5 | 9234 | 13475 | 9229 |
| US5Y age≤1d | SP500_INDEX | H20 | 9234 | 13454 | 9214 |
| US5Y age≤1d | BTCUSDT_SPOT | H5 | 9234 | 4454 | 3065 |
| US5Y age≤1d | BTCUSDT_SPOT | H20 | 9234 | 4439 | 3055 |
| US5Y age≤3d | NASDAQ100_INDEX | H5 | 13178 | 13475 | 13170 |
| US5Y age≤3d | NASDAQ100_INDEX | H20 | 13178 | 13454 | 13149 |
| US5Y age≤3d | SP500_INDEX | H5 | 13178 | 13475 | 13170 |
| US5Y age≤3d | SP500_INDEX | H20 | 13178 | 13454 | 13149 |
| US5Y age≤3d | BTCUSDT_SPOT | H5 | 13178 | 4454 | 4369 |
| US5Y age≤3d | BTCUSDT_SPOT | H20 | 13178 | 4439 | 4354 |
| US5Y age≤7d | NASDAQ100_INDEX | H5 | 13447 | 13475 | 13439 |
| US5Y age≤7d | NASDAQ100_INDEX | H20 | 13447 | 13454 | 13418 |
| US5Y age≤7d | SP500_INDEX | H5 | 13447 | 13475 | 13439 |
| US5Y age≤7d | SP500_INDEX | H20 | 13447 | 13454 | 13418 |
| US5Y age≤7d | BTCUSDT_SPOT | H5 | 13447 | 4454 | 4453 |
| US5Y age≤7d | BTCUSDT_SPOT | H20 | 13447 | 4439 | 4438 |
| US5Y age≤14d | NASDAQ100_INDEX | H5 | 13447 | 13475 | 13439 |
| US5Y age≤14d | NASDAQ100_INDEX | H20 | 13447 | 13454 | 13418 |
| US5Y age≤14d | SP500_INDEX | H5 | 13447 | 13475 | 13439 |
| US5Y age≤14d | SP500_INDEX | H20 | 13447 | 13454 | 13418 |
| US5Y age≤14d | BTCUSDT_SPOT | H5 | 13447 | 4454 | 4453 |
| US5Y age≤14d | BTCUSDT_SPOT | H20 | 13447 | 4439 | 4438 |
| US10Y age≤1d | NASDAQ100_INDEX | H5 | 9234 | 13475 | 9229 |
| US10Y age≤1d | NASDAQ100_INDEX | H20 | 9234 | 13454 | 9214 |
| US10Y age≤1d | SP500_INDEX | H5 | 9234 | 13475 | 9229 |
| US10Y age≤1d | SP500_INDEX | H20 | 9234 | 13454 | 9214 |
| US10Y age≤1d | BTCUSDT_SPOT | H5 | 9234 | 4454 | 3065 |
| US10Y age≤1d | BTCUSDT_SPOT | H20 | 9234 | 4439 | 3055 |
| US10Y age≤3d | NASDAQ100_INDEX | H5 | 13178 | 13475 | 13170 |
| US10Y age≤3d | NASDAQ100_INDEX | H20 | 13178 | 13454 | 13149 |
| US10Y age≤3d | SP500_INDEX | H5 | 13178 | 13475 | 13170 |
| US10Y age≤3d | SP500_INDEX | H20 | 13178 | 13454 | 13149 |
| US10Y age≤3d | BTCUSDT_SPOT | H5 | 13178 | 4454 | 4369 |
| US10Y age≤3d | BTCUSDT_SPOT | H20 | 13178 | 4439 | 4354 |
| US10Y age≤7d | NASDAQ100_INDEX | H5 | 13447 | 13475 | 13439 |
| US10Y age≤7d | NASDAQ100_INDEX | H20 | 13447 | 13454 | 13418 |
| US10Y age≤7d | SP500_INDEX | H5 | 13447 | 13475 | 13439 |
| US10Y age≤7d | SP500_INDEX | H20 | 13447 | 13454 | 13418 |
| US10Y age≤7d | BTCUSDT_SPOT | H5 | 13447 | 4454 | 4453 |
| US10Y age≤7d | BTCUSDT_SPOT | H20 | 13447 | 4439 | 4438 |
| US10Y age≤14d | NASDAQ100_INDEX | H5 | 13447 | 13475 | 13439 |
| US10Y age≤14d | NASDAQ100_INDEX | H20 | 13447 | 13454 | 13418 |
| US10Y age≤14d | SP500_INDEX | H5 | 13447 | 13475 | 13439 |
| US10Y age≤14d | SP500_INDEX | H20 | 13447 | 13454 | 13418 |
| US10Y age≤14d | BTCUSDT_SPOT | H5 | 13447 | 4454 | 4453 |
| US10Y age≤14d | BTCUSDT_SPOT | H20 | 13447 | 4439 | 4438 |

**All-three-rate joint cohort, age≤1d:** 9224 decision dates.
- NASDAQ100_INDEX H5: matched=9219
- NASDAQ100_INDEX H20: matched=9204
- SP500_INDEX H5: matched=9219
- SP500_INDEX H20: matched=9204
- BTCUSDT_SPOT H5: matched=3055
- BTCUSDT_SPOT H20: matched=3045

**All-three-rate joint cohort, age≤3d:** 13166 decision dates.
- NASDAQ100_INDEX H5: matched=13158
- NASDAQ100_INDEX H20: matched=13137
- SP500_INDEX H5: matched=13158
- SP500_INDEX H20: matched=13137
- BTCUSDT_SPOT H5: matched=4357
- BTCUSDT_SPOT H20: matched=4342

**All-three-rate joint cohort, age≤7d:** 13439 decision dates.
- NASDAQ100_INDEX H5: matched=13431
- NASDAQ100_INDEX H20: matched=13410
- SP500_INDEX H5: matched=13431
- SP500_INDEX H20: matched=13410
- BTCUSDT_SPOT H5: matched=4445
- BTCUSDT_SPOT H20: matched=4430

**All-three-rate joint cohort, age≤14d:** 13446 decision dates.
- NASDAQ100_INDEX H5: matched=13438
- NASDAQ100_INDEX H20: matched=13417
- SP500_INDEX H5: matched=13438
- SP500_INDEX H20: matched=13417
- BTCUSDT_SPOT H5: matched=4452
- BTCUSDT_SPOT H20: matched=4437

## B1-B — volatility-state data availability

- features columns: crypto_weekend_end_date, crypto_weekend_interval_days, crypto_weekend_return, crypto_weekend_start_date, crypto_weekend_status, decision_date, feature_age_days, feature_change_end_date, feature_change_interval_days, feature_change_start_date, feature_close, feature_return, feature_status, feature_turnover, feature_volume, feature_yield_change_bps, instrument_id, pit_eligibility, source_observation_date
- forward_targets columns: decision_date, horizon_observations, instrument_id, target_anchor_age_days, target_end_close_date, target_interval_calendar_days, target_return, target_start_close_date, target_status, target_yield_change_bps
- explicit source-volatility feature columns: NONE
- explicit future-variance target columns: NONE
- B1-B status: BLOCKED at panel-schema availability. The current canonical decision panel does not expose explicit source-volatility features or future-variance targets; do not infer their availability from price/return columns.
- Next B1-B task: define and build a narrow, separately tested panel extension from prior close-to-close returns, plus H5/H20 future variance targets, preserving the existing date-based convention and strict-prior feature rule.

## Gate interpretation

- Stage 0 already owns broad source-data quality, coverage, timestamp and continuity audit. This script deliberately does not repeat those row-level inventories.
- A lineage mismatch blocks both B1-A and B1-B.
- Matched-date counts are descriptive availability diagnostics, not OOS sample sizes; walk-forward train minimums, purge/embargo and matched OOS dates must still be applied in the frozen experiment design.
- The age-cap cohorts do not select a stale-feature policy. Approve one explicit rule before freezing B1-A.
- DATE_BASED_APPROXIMATION remains the accepted first-cycle timing convention; it must not be described as certified publication-time PIT.
- No model fitting, hypothesis testing, tuning, verdict or portfolio metric is produced.
