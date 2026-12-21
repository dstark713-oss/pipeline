# H6 Coverage Diagnostic

- Latest source-history-ready date: 2018-01-08
- First PIT common-history decision date: 2018-01-09
- Full decision calendar: 13,484
- PIT common-history denominator: 3,250

The common-history denominator begins at the first canonical decision date strictly after every target has continuous H60 source history, every macro marker has H20 source history, and the paired US10Y-US5Y slope has H20 source history. The source-ready date itself is not a decision date eligible to use that same date's close.

## Raw completeness versus train-only scaled completeness

- complete_target_vector_h1: 2936 (90.3385% of PIT common-history dates.)
- mean_available_blocks_h1: 7.7188 (Mean of eight blocks; paired block requires both members.)
- complete_target_vector_h5: 2808 (86.4000% of PIT common-history dates.)
- mean_available_blocks_h5: 7.6582 (Mean of eight blocks; paired block requires both members.)
- complete_target_vector_h20: 2705 (83.2308% of PIT common-history dates.)
- mean_available_blocks_h20: 7.5926 (Mean of eight blocks; paired block requires both members.)
- complete_target_vector_h60: 2538 (78.0923% of PIT common-history dates.)
- mean_available_blocks_h60: 7.4886 (Mean of eight blocks; paired block requires both members.)
- complete_raw_input_vector_h5: 2706 (83.2615%; all target coordinates at this horizon plus all macro coordinates.)
- complete_raw_input_vector_h20: 2621 (80.6462%; all target coordinates at this horizon plus all macro coordinates.)
- complete_raw_input_all_windows: 2471 (76.0308%; raw targets at H1/H5/H20/H60 plus all raw macro coordinates.)
- complete_scaled_model_input_monthly_train_only: 2452 (75.4462%; each month scaled only from rows strictly before that month. Diagnostic walk-forward, no model fit.)
- dates_without_train_only_scaler: 23 (Initial month(s) with no prior rows for a train-only scaler.)
- dates_with_invalid_scaler_coordinates: 23 (Dates whose preceding-month training sample yields at least one invalid/zero-IQR scaler coordinate.)

Scaled completeness is evaluated by monthly expanding folds: each month's scaler is fitted only on dates strictly before that month, then applied to that month's raw rows. This is a deterministic coordinate-availability diagnostic only; no PCA/GMM/HMM or OOS response evaluation is performed.

## Diagnostic files

- coverage_diagnostic_summary.csv: denominator and aggregate raw/scaled coverage.
- coverage_diagnostic_by_source.csv: freshness and window-status counts by source.
- coverage_diagnostic_dates.csv: PIT dates, source anchors, continuity segment IDs, missing targets/blocks, macro statuses, raw and scaled completeness.
- coverage_diagnostic_continuity_boundaries.csv: every segment transition with adjacent source dates, segment IDs, timestamps, closes and calendar gap.
- coverage_diagnostic_unresolved_calendar.csv: each non-weekend intervening calendar date behind a FRESHNESS_UNVERIFIED anchor, with the canonical calendar state.

Calendar and continuity counts may overlap. No cause counts should be summed as a sequential waterfall.

No imputation, forward-fill, calendar relaxation, model fitting, or OOS evaluation is performed.
