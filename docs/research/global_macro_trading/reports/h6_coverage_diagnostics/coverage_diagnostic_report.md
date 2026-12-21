# H6 Coverage Diagnostic

- Common-history start: 2018-01-08
- Full decision calendar: 13,484
- Common-history denominator: 3,251

The full decision calendar is not used as the coverage denominator. The common-history start is determined by the first continuous H60 history for all ten targets, H20 history for all four macro markers, and H20 paired US10Y-US5Y slope history. PIT freshness is then evaluated separately on every decision date.

## Coverage

- complete_target_vector_h1: 2937 (90.3414% of common-history dates.)
- mean_available_blocks_h1: 7.7189 (Mean of eight blocks; paired block requires both members.)
- complete_target_vector_h5: 2809 (86.4042% of common-history dates.)
- mean_available_blocks_h5: 7.6583 (Mean of eight blocks; paired block requires both members.)
- complete_target_vector_h20: 2706 (83.2359% of common-history dates.)
- mean_available_blocks_h20: 7.5927 (Mean of eight blocks; paired block requires both members.)
- complete_target_vector_h60: 2538 (78.0683% of common-history dates.)
- mean_available_blocks_h60: 7.4885 (Mean of eight blocks; paired block requires both members.)
- complete_input_vector_h5: 2707 (83.2667% of common-history dates; all ten targets at this horizon plus all macro coordinates.)
- complete_input_vector_h20: 2622 (80.6521% of common-history dates; all ten targets at this horizon plus all macro coordinates.)
- complete_model_input_all_windows: 2471 (76.0074% of common-history dates; all ten targets at H1/H5/H20/H60 plus all macro coordinates.)

## Diagnostic files

- coverage_diagnostic_summary.csv: denominator, common start, and aggregate coverage.
- coverage_diagnostic_by_source.csv: freshness and window-status counts by source inside the common-history period.
- coverage_diagnostic_dates.csv: date-level missing blocks, instruments, statuses, and macro coordinates. Causes overlap; do not sum them as a sequential waterfall.

No imputation, forward-fill, calendar relaxation, model fitting, or OOS evaluation is performed.
