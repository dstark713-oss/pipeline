# H6 Shared Market State — M0

M0 builds the deterministic, observable point-in-time coordinate panel. It does not fit PCA, GMM or HMM and does not run inference or OOS model evaluation.

## Synthetic tests

~~~powershell
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_m0 -v
~~~

## Run M0

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.run_m0
~~~

Optional paths:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.run_m0 --processed-db PATH --decision-db PATH --output-dir PATH --report PATH
~~~

## Outputs

Machine-readable outputs (do not commit):

- data/gm_dataset/h6_shared_state/m0_raw_coordinates.csv
- data/gm_dataset/h6_shared_state/m0_availability.csv
- data/gm_dataset/h6_shared_state/m0_run_metadata.json

Human-readable report:

- docs/research/global_macro_trading/reports/h6_shared_market_state_report.md

The raw panel includes all ten target instruments at windows 1/5/20/60, DXY and Treasury context at windows 5/20, the US10Y-US5Y slope changes, source timestamps, continuity segments, PIT eligibility, freshness states and separate BTC/ETH Friday-to-Sunday auxiliary returns.

A stale observation is admitted only if every intervening date is explicitly marked CLOSED_WEEKEND by the canonical decision panel. Unknown holidays or unresolved weekdays are not inferred. No forward-fill, imputation or synthetic observations are used.

Train-only median/IQR scaling is exposed through fit_robust_scaler(train_frame); it must be fitted inside each outer fold. M0 itself performs no full-sample scaling.

Brent, Gold and Copper retain the VENDOR_CONTINUOUS_ASSUMPTION limitation.

## Coverage diagnostic

Run after M0 (uses the same processed and canonical decision databases):

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.diagnose_coverage
~~~

Optional paths:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.diagnose_coverage --processed-db PATH --decision-db PATH --output-dir PATH
~~~

The diagnostic writes its report and CSV artifacts under:

- docs/research/global_macro_trading/reports/h6_coverage_diagnostics/

The common-history denominator starts only after all ten targets have continuous H60 history, all four macro markers have H20 history, and the paired US10Y-US5Y slope has H20 history. PIT freshness is then measured separately. The date-level CSV keeps overlapping causes explicit; do not sum cause counts as a sequential waterfall.
