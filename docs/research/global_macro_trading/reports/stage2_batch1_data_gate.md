> **Superseded report:** this file contains the earlier broad inventory. The Stage 2 gate has since been narrowed to reuse the closed Stage 0 audit and calculate matched dates. Regenerate this report with the current `stage2_batch1_data_gate.py` before using its figures for Batch 1 decisions.

# Stage 2 / Batch 1 — narrow data availability gate

Read-only inventory. This report does not train models or assign a hypothesis verdict.

## Processed database

- Path: `C:\Users\Danil\Desktop\pipeline\data\gm_dataset\global_macro_processed.sqlite`
- processing_version: 2026-12-14-mox-working-saturday-v5
- sample_upper_bound_inclusive: 2026-12-01
- source_inventory_fingerprint: 49582c3549e38b221606f5a3261151bdc7ce025ca7f104fd9f95a4f58338876f
- observations schema required fields: OK
- yield_change_bps_from_prev_observation: present
- US13W: total=9297; usable=9257; dates=1990-01-02..2026-12-01; EXCLUDED=31, MASKED=9, USABLE=9257
- US5Y: total=9297; usable=9266; dates=1990-01-02..2026-12-01; EXCLUDED=31, USABLE=9266
- US10Y: total=9297; usable=9266; dates=1990-01-02..2026-12-01; EXCLUDED=31, USABLE=9266
- NASDAQ100_INDEX: total=9297; usable=9297; dates=1990-01-02..2026-12-01; USABLE=9297
- SP500_INDEX: total=9297; usable=9297; dates=1990-01-02..2026-12-01; USABLE=9297
- BTCUSDT_SPOT: total=4459; usable=4459; dates=2014-09-17..2026-12-01; USABLE=4459
- ETHUSDT_SPOT: total=3310; usable=3310; dates=2017-11-09..2026-12-01; USABLE=3310

## Decision panel

- Path: `C:\Users\Danil\Desktop\pipeline\data\gm_dataset\global_macro_decision_panel.sqlite`
- source_processing_version: 2026-12-14-mox-working-saturday-v5
- source_inventory_fingerprint: 49582c3549e38b221606f5a3261151bdc7ce025ca7f104fd9f95a4f58338876f
- sample_upper_bound_inclusive: 2026-12-01
- decision_timestamp_rule: 00:05 UTC on D; features use only observations dated before D
- decision_points: n=13484; dates=1990-01-02..2026-12-02
- features schema: OK
- feature_yield_change_bps: present
- US13W features [FRESH_PREVIOUS_CALENDAR_DAY / DATE_BASED_APPROXIMATION]: n=9257; with_yield_change=9224; mean_age_days=1.0; max_age_days=1; source_dates=1990-01-02..2026-12-01; mean_change_interval_days=1.4479618386817
- US13W features [NO_PRIOR_USABLE_OBSERVATION / DATE_BASED_APPROXIMATION]: n=1; with_yield_change=0; mean_age_days=None; max_age_days=None; source_dates=None..None; mean_change_interval_days=None
- US13W features [STALE_ASOF / DATE_BASED_APPROXIMATION]: n=4226; with_yield_change=4222; mean_age_days=2.602934216753431; max_age_days=14; source_dates=1990-01-05..2026-11-27; mean_change_interval_days=1.0369493131217433
- US5Y features [FRESH_PREVIOUS_CALENDAR_DAY / DATE_BASED_APPROXIMATION]: n=9266; with_yield_change=9234; mean_age_days=1.0; max_age_days=1; source_dates=1990-01-02..2026-12-01; mean_change_interval_days=1.4479098982022958
- US5Y features [NO_PRIOR_USABLE_OBSERVATION / DATE_BASED_APPROXIMATION]: n=1; with_yield_change=0; mean_age_days=None; max_age_days=None; source_dates=None..None; mean_change_interval_days=None
- US5Y features [STALE_ASOF / DATE_BASED_APPROXIMATION]: n=4217; with_yield_change=4213; mean_age_days=2.5861987194688165; max_age_days=7; source_dates=1990-01-05..2026-11-27; mean_change_interval_days=1.0370282459055304
- US10Y features [FRESH_PREVIOUS_CALENDAR_DAY / DATE_BASED_APPROXIMATION]: n=9266; with_yield_change=9234; mean_age_days=1.0; max_age_days=1; source_dates=1990-01-02..2026-12-01; mean_change_interval_days=1.4479098982022958
- US10Y features [NO_PRIOR_USABLE_OBSERVATION / DATE_BASED_APPROXIMATION]: n=1; with_yield_change=0; mean_age_days=None; max_age_days=None; source_dates=None..None; mean_change_interval_days=None
- US10Y features [STALE_ASOF / DATE_BASED_APPROXIMATION]: n=4217; with_yield_change=4213; mean_age_days=2.5861987194688165; max_age_days=7; source_dates=1990-01-05..2026-11-27; mean_change_interval_days=1.0370282459055304
- forward_targets schema: OK
- NASDAQ100_INDEX H5 [NO_FUTURE_HORIZON]: n=8; with_return=0; target_dates=None..None
- NASDAQ100_INDEX H5 [NO_PRIOR_ANCHOR]: n=1; with_return=0; target_dates=None..None
- NASDAQ100_INDEX H5 [OK]: n=13475; with_return=13475; target_dates=1990-01-02..2026-12-01
- NASDAQ100_INDEX H20 [NO_FUTURE_HORIZON]: n=29; with_return=0; target_dates=None..None
- NASDAQ100_INDEX H20 [NO_PRIOR_ANCHOR]: n=1; with_return=0; target_dates=None..None
- NASDAQ100_INDEX H20 [OK]: n=13454; with_return=13454; target_dates=1990-01-02..2026-12-01
- SP500_INDEX H5 [NO_FUTURE_HORIZON]: n=8; with_return=0; target_dates=None..None
- SP500_INDEX H5 [NO_PRIOR_ANCHOR]: n=1; with_return=0; target_dates=None..None
- SP500_INDEX H5 [OK]: n=13475; with_return=13475; target_dates=1990-01-02..2026-12-01
- SP500_INDEX H20 [NO_FUTURE_HORIZON]: n=29; with_return=0; target_dates=None..None
- SP500_INDEX H20 [NO_PRIOR_ANCHOR]: n=1; with_return=0; target_dates=None..None
- SP500_INDEX H20 [OK]: n=13454; with_return=13454; target_dates=1990-01-02..2026-12-01
- BTCUSDT_SPOT H5 [NO_FUTURE_HORIZON]: n=5; with_return=0; target_dates=None..None
- BTCUSDT_SPOT H5 [NO_PRIOR_ANCHOR]: n=9025; with_return=0; target_dates=None..None
- BTCUSDT_SPOT H5 [OK]: n=4454; with_return=4454; target_dates=2014-09-17..2026-12-01
- BTCUSDT_SPOT H20 [NO_FUTURE_HORIZON]: n=20; with_return=0; target_dates=None..None
- BTCUSDT_SPOT H20 [NO_PRIOR_ANCHOR]: n=9025; with_return=0; target_dates=None..None
- BTCUSDT_SPOT H20 [OK]: n=4439; with_return=4439; target_dates=2014-09-17..2026-12-01
- ETHUSDT_SPOT H5 [NO_FUTURE_HORIZON]: n=5; with_return=0; target_dates=None..None
- ETHUSDT_SPOT H5 [NO_PRIOR_ANCHOR]: n=10174; with_return=0; target_dates=None..None
- ETHUSDT_SPOT H5 [OK]: n=3305; with_return=3305; target_dates=2017-11-09..2026-12-01
- ETHUSDT_SPOT H20 [NO_FUTURE_HORIZON]: n=20; with_return=0; target_dates=None..None
- ETHUSDT_SPOT H20 [NO_PRIOR_ANCHOR]: n=10174; with_return=0; target_dates=None..None
- ETHUSDT_SPOT H20 [OK]: n=3290; with_return=3290; target_dates=2017-11-09..2026-12-01

## Gate interpretation

- This inventory is descriptive only. It does not certify publication-time availability beyond the repository's date-based decision convention.
- Compare processed and decision-panel source metadata; any mismatch blocks the experiment.
- Rate markers with insufficient PIT coverage or stale observations must be excluded before the frozen feature subset is approved; do not silently substitute another rate series.
- A missing rate-change feature is not imputed. The exact eligible marker subset and common OOS dates must be fixed before model design is frozen.
- H5/H20 target coverage must be checked on matched dates for all target assets.
- No model fitting, hypothesis testing, tuning or portfolio metrics are performed by this script.
