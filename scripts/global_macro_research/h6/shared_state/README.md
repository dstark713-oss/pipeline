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

The common-history denominator starts on the first canonical PIT decision date strictly after the latest source-history-ready date (all ten targets H60, all four macro markers H20, and paired US10Y-US5Y slope H20). A decision on the source-ready date itself is excluded because its features may use only observations dated before that decision. The diagnostic reports raw completeness separately from monthly expanding train-only scaled completeness. For the latter, each month's robust scaler is fitted only on dates before that month; no model is fitted. Additional CSVs enumerate every continuity-segment transition and each unresolved non-weekend calendar date behind FRESHNESS_UNVERIFIED anchors. Crypto is excluded from calendar-gap attribution because its current freshness policy marks stale anchors unverified independently of the exchange calendar.


## M1 implementation status

M1-B feature construction is implemented in `m1_features.py`:

- `build_m1b_raw_features(inputs)` creates point-in-time, segment-safe raw metrics from the canonical decision panel anchors.
- `fit_m1b_scaler(train_frame)` estimates instrument-level log-RV reference medians and robust feature medians/IQRs from the supplied training rows only.
- `transform_m1b_features(frame, scaler)` returns the fixed 22-column scaled vector plus `complete_model_input`.
- DXY and Treasury markers are intentionally absent from the M1-B input.

Synthetic tests:

```powershell
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_m1_features -v
```

M1 engineering modules currently available:

- `m1_features.py`: PIT-safe construction and train-only scaling for the 22 M1-B features.
- `m1_models.py`: calendar-month expanding fold indices, fold-local M0 scaling for M1-A, train-only PCA (90% variance target, maximum 8 components), M1-B fold preparation, and registered diagonal GMM fitting for K=2/K=3.
- `m1_alignment.py`: fold-to-fold centroid mapping for M1-A and M1-B in the newer fold's train-scaled coordinate space; global minimum-cost one-to-one assignment; optional posterior agreement on explicitly identical ordered dates.
- M1-A PCA centroids are inverted through retained PCA axes, reconstructed to raw M0 inputs using the previous fold scaler, then transformed with the newer fold scaler. M1-B centroids are unscaled, their instrument-level log-RV references are rebased, and the newer fold's feature scaler is applied.
- The alignment distance is RMS coordinate distance (Euclidean distance divided by the square root of the coordinate dimension). Matching is performed separately within each registered branch and K; cross-branch costs are not comparable.
- `tests/test_m1_features.py`, `tests/test_m1_models.py` and `tests/test_m1_alignment.py`: synthetic checks for feature construction, train-only transformations, fold chronology, PCA selection/fallback, GMM posterior behavior, centroid mapping and date-safe posterior agreement.

Run the M1 synthetic suites:

```powershell
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_m1_features scripts.global_macro_research.h6.shared_state.tests.test_m1_models scripts.global_macro_research.h6.shared_state.tests.test_m1_alignment -v
```

**Owner-reported local validation (2026-12-21): PASS** for the combined `test_m1_features`, `test_m1_models` and `test_m1_alignment` synthetic unittest suites after the paired-volatility centroid inversion fix. This records the owner's local test result; no CI or real-data/OOS run is implied.

This is still a set of reusable fold/model primitives, not the end-to-end M1 runner. Centroid alignment primitives are now implemented but not yet connected to an end-to-end fold runner. Support/stability diagnostics, posterior artifact assembly, conditional profiles and the final OOS reporting pipeline are not implemented. No real-data folds or OOS model fits have been run by the Research Agent; local test execution remains with the owner.
