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
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_m1_features scripts.global_macro_research.h6.shared_state.tests.test_m1_models scripts.global_macro_research.h6.shared_state.tests.test_m1_alignment scripts.global_macro_research.h6.shared_state.tests.test_m1_diagnostics -v
```

**Owner-reported local validation (2026-12-21): PASS** for the combined `test_m1_features`, `test_m1_models` and `test_m1_alignment` synthetic unittest suites after the paired-volatility centroid inversion fix. This records the owner's local test result; no CI or real-data/OOS run is implied.

**Owner-reported local validation (2026-12-21): PASS** for the full combined `test_m1_features`, `test_m1_models`, `test_m1_alignment` and `test_m1_diagnostics` synthetic unittest suites. The two timestamp-window regression tests also passed after normalizing Pandas source timestamps to nanoseconds before comparing with the UTC decision timestamp. This records the owner's local test result; no CI or real-data/OOS run is implied.

This is still a set of reusable fold/model primitives, not the end-to-end M1 runner. Centroid alignment primitives are now implemented but not yet connected to an end-to-end fold runner. Support/confidence/domain diagnostic primitives and the non-OOS period availability audit are implemented; posterior artifact assembly, conditional profiles, confirmatory inference and final OOS reporting remain unimplemented. No real-data folds or OOS model fits have been run by the Research Agent; local test execution remains with the owner.


## M1 support, confidence and domain diagnostics

Implemented in m1_diagnostics.py:

- state_support_diagnostics(train_posterior) reports posterior mass/share, hard occupancy/share, Kish ESS and UNSUPPORTED_STATE per train state. The gate is posterior mass share below 5% OR Kish ESS below 60.
- posterior_confidence_diagnostics(oos_posterior) reports low-confidence share using max posterior thresholds K2=0.60 and K3=0.50.
- distribution_shift_diagnostics(train_values, oos_values) reports nearest-train RMS distances and out-of-domain share. Its threshold is the train-only 95th percentile of leave-one-out nearest-neighbour distances. Use the same branch/fold coordinate space; M1-A and M1-B distance values are not comparable.
- diagnose_gmm_fold(...) bundles train support, OOS confidence and distribution-shift diagnostics for one branch/fold; row-level LOW_CONFIDENCE and OUT_OF_DOMAIN flags are retained.
- OOD and low-confidence shares are diagnostics, not standalone family survival gates.

## Non-OOS period availability audit

Run after M0 inputs are available:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.m1_period_availability
~~~

The audit applies train-only scaling inside monthly expanding folds and reports model-input eligibility plus potential profile observations for pre-2020, 2020–2021, 2022–2023 and 2024 onward. Future target availability checks only source timestamps after the 00:05 UTC decision time, finite H5/H20 changes and continuity-segment integrity. It does not calculate realized future returns, fit PCA/GMM, or produce OOS results.

Local outputs are written under data/gm_dataset/h6_shared_state/m1_period_availability/; the human report is written to docs/research/global_macro_trading/reports/h6_shared_market_state_m1_availability.md. These machine outputs are not committed.

Synthetic tests:

~~~powershell
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_m1_diagnostics -v
~~~

The M1 implementation remains a collection of reusable primitives plus the non-OOS availability audit, not an end-to-end fold runner. Posterior artifact assembly, conditional profiles, confirmatory inference and final OOS reporting remain unimplemented. No local tests or real-data audit have been run by the Research Agent.


## Detailed non-OOS period availability review

After running `m1_period_availability.py`, read the generated profile-count CSV locally and create a compact Markdown review:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.m1_period_availability_report
~~~

Optional paths:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.m1_period_availability_report --input PATH --report PATH
~~~

The reader validates the full 4-period × 3-branch × 10-instrument × 2-horizon grid, duplicate keys, count bounds and supplied shares. It reports period/branch distributions, instrument × horizon bottlenecks, H20-vs-H5 coverage attrition and M1-A-vs-M1-B availability differences. It does not choose support minima or infer model quality. The report is written to:

`docs/research/global_macro_trading/reports/h6_shared_market_state_m1_period_availability_review.md`

Synthetic reader tests:

~~~powershell
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_m1_period_availability_report -v
~~~


## M1 period-support gate

Owner decision (2026-12-21): a period-specific state/instrument/horizon profile is adequately supported only when its posterior-weighted Kish ESS is at least 60. Compute ESS separately for each state × instrument × horizon × period using the corresponding posterior weights. Exactly 60 passes. This is distinct from the train-state support gate and cannot be replaced by raw observation counts.

The existing period stability rules remain unchanged: at least three supported periods, at least two periods confirming a same-direction effect, no single period contributing more than 60% of total positive contribution, and a separate 2024-onward degradation check.


## M1 monthly expanding walk-forward runner (engineering implementation)

The first end-to-end fold runner is implemented in `m1_walk_forward.py`. It performs the fixed M1 model fits and writes fold-level artifacts; it is not the final statistical evaluation/reporting layer.

Run synthetic tests first:

~~~powershell
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_m1_walk_forward -v
~~~

After tests pass, the owner may run the real-data monthly expanding WF explicitly:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.m1_walk_forward
~~~

Optional paths:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.m1_walk_forward --processed-db PATH --decision-db PATH --output-dir PATH --report PATH
~~~

Outputs (machine-readable files remain local; commit only the Markdown report if requested):

- `data/gm_dataset/h6_shared_state/m1_walk_forward/m1_oos_posterior_and_targets.csv`
- `data/gm_dataset/h6_shared_state/m1_walk_forward/m1_train_state_support.csv`
- `data/gm_dataset/h6_shared_state/m1_walk_forward/m1_fold_diagnostics.json`
- `data/gm_dataset/h6_shared_state/m1_walk_forward/m1_state_alignment.json`
- `data/gm_dataset/h6_shared_state/m1_walk_forward/m1_walk_forward_metadata.json`
- `docs/research/global_macro_trading/reports/h6_shared_market_state_m1_walk_forward.md`

The runner:
- uses the same monthly expanding date folds for both branches and fits M1-A PCA-GMM and M1-B GMM independently for K2/K3;
- skips only branch/folds without the minimum train history needed by the fixed PCA/GMM contracts;
- fits all transformations, PCA, GMM and OOD reference distributions on each fold's train partition only;
- computes OOS posterior only on branch-specific complete test rows;
- aligns state identities across folds with the approved Hungarian centroid mapping and composes mappings to stable first-fitted-fold state IDs;
- retains train-state support, OOS low-confidence and OOD diagnostics;
- attaches H5/H20 future target outcomes only after model fitting, using source observations strictly after the 00:05 UTC decision timestamp and requiring finite, segment-contiguous changes;
- does not use target outcomes in scaling, PCA, GMM, state alignment or OOD calculations.

This stage does **not** aggregate conditional profiles, calculate period Kish ESS, execute the confirmatory 140-hypothesis family/Holm correction, or produce SURVIVED/KILLED verdicts. No real-data WF is run by the Research Agent; the owner runs it locally after reviewing and passing the synthetic tests.


## M1 profile artifacts and target purge

The WF runner now also writes `m1_profile_train_posterior_and_targets.csv`. For every fold/branch/K it contains train posterior weights, future target values/end dates, and instrument-specific source-close anchors. This is separate from the OOS posterior artifact.

Run the profile aggregation synthetic tests:

~~~powershell
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_m1_profiles scripts.global_macro_research.h6.shared_state.tests.test_m1_walk_forward -v
~~~

After the real-data WF artifacts have been generated locally, build profile artifacts:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.m1_profiles
~~~

The profile stage writes:

- `m1_purged_train_profiles.csv`: fold-specific historical profiles. For each instrument/horizon it keeps only targets whose end date is strictly before the first OOS decision date, deduplicates repeated source-close anchors for that instrument by retaining the latest decision snapshot, and applies posterior weights rather than hard state labels.
- `m1_train_profile_period_descriptives.csv`: descriptive train-profile breakdown by registered period. These rows do not determine the approved period ESS gate.
- `m1_oos_period_profile_support.csv`: realized OOS conditional outcome summaries and period ESS. Period ESS is computed only from OOS posterior weights on OOS decision dates with an available realized target in that period; Kish ESS >= 60 passes.

Weighted mean, median, q25 and q75 are descriptive profile statistics. Weighted quantiles use the inverse weighted empirical CDF. No iid standard errors are substituted for overlapping-horizon returns; uncertainty and confirmatory inference belong to the separate HAC joint-test layer.

This stage does not compute HAC joint tests, Holm adjustment, direction-consistency gates, the 2024 degradation test, or family SURVIVED/KILLED verdicts. Machine-readable outputs remain local and are not committed.


## M1 confirmatory inference and fixed Holm family

The registered M1 inference layer is implemented in `m1_inference.py`. It reads the local WF OOS posterior/target artifact and the fold-specific train posterior/target artifact.

Synthetic tests:

~~~powershell
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_m1_inference -v
~~~

After the owner has run the real-data monthly expanding WF and profile aggregation locally, run the confirmatory test layer:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.m1_inference
~~~

Outputs:

- `data/gm_dataset/h6_shared_state/m1_walk_forward/m1_confirmatory_140_tests.csv`
- `docs/research/global_macro_trading/reports/h6_shared_market_state_m1_inference.md`

The implementation:
- fits a pooled OOS regression separately for every M1 branch × instrument × horizon × K cell;
- uses the realized OOS cumulative target less the fold-specific unconditional train mean, with the same strict target-end purge and instrument-specific source-close deduplication used by profile construction;
- includes an intercept and K-1 fold-aligned posterior coordinates (the Kth is redundant because probabilities sum to one);
- applies a Bartlett-kernel Newey-West covariance with lag H-1 (4 for H5, 19 for H20);
- preserves the canonical decision-grid index in HAC lag calculations, so unavailable target dates do not compress temporal gaps;
- tests the joint null that all K-1 posterior coefficients are zero using a two-sided Wald chi-square test;
- constructs the complete fixed 140-test family: 80 M1 tests, 40 unavailable M2 placeholders and 20 unavailable M3 placeholders;
- assigns p=1 to unavailable tests and applies Holm step-down FWER 5% to all 140 hypotheses.

A singular design/covariance, insufficient sample or unavailable train baseline is retained as an unavailable M1 test with p=1; it is not silently dropped from the family. The layer does not yet apply period-direction consistency, the 60% positive-contribution concentration gate, the 2024+ degradation gate, local profile gates or branch-level SURVIVED/KILLED verdicts. Do not interpret Holm rejection alone as a survived profile.


## M1 local profile stability gates

The registered local period-stability criteria are implemented in `m1_stability.py`. The module consumes the real-data WF OOS posterior/target artifact and the purged train posterior/target artifact; it does not run the WF itself.

Synthetic tests:

~~~powershell
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_m1_stability -v
~~~

After the owner has run the real-data WF, profile aggregation and confirmatory inference, run:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.m1_stability
~~~

The module writes `m1_local_profile_stability_gates.csv` and `h6_shared_market_state_m1_stability.md`. It applies:
- period conditional excess as the OOS posterior-weighted mean of realized target minus the corresponding fold-specific purged unconditional train mean;
- period support at Kish ESS >= 60, with at least three supported periods;
- same-direction confirmation in at least two supported periods, with zero effects not counted;
- positive contribution as ESS_period × max(conditional excess, 0), with maximum period share <= 60%;
- 2024-onward relative OOS MSE degradation of the posterior-weighted mixture of fold-specific purged train state means versus the unconditional train-fold-mean forecast, with a maximum relative increase of 5%.

A missing/undefined 2024+ comparison fails that local gate; it is not silently treated as zero degradation. The MSE comparison is one branch/K/instrument/horizon forecast check, repeated across that configuration's state rows. The module reports local gates only: Holm significance and branch-level SURVIVED/KILLED verdicts remain separate. No real-data WF/OOS execution is implied by these engineering tests.

### M1 local profile stability gate tests — owner-reported PASS (2026-12-21)

The owner ran:

~~~powershell
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_m1_stability -v
~~~

Result: **PASS**, reported by the owner on 2026-12-21. This confirms the synthetic tests for the registered period contribution formula, relative MSE degradation calculation, period ESS/direction gates, and concentration boundary behavior. It does not imply a real-data WF/OOS run or a statistical survival verdict.

## EDA-States implementation

The approved EDA-States implementation is in:

- h6_common.py: neutral monthly folds, target construction and train-profile purge helpers. M1 modules are not modified.
- eda_states_features.py: ten instrument-local PIT descriptors (tail_scale_63, abs_return_persistence_126).
- eda_states_membership.py: fold-local train ECDF references and deterministic K2/K3 fuzzy memberships.
- eda_states_design.py: fixed additive 10-coordinate K2 / 20-coordinate K3 source-membership matrix, plus the EDA-baseline + K−1 HMM posterior design contract (no HMM fitting).
- eda_states_profiles.py: purged train profiles, source-state soft-weight Kish ESS and target-cell stability gates.
- eda_states_inference.py: 40 registered EDA joint HAC tests and guarded prospective 140-family registry.
- eda_states_walk_forward.py: monthly expanding orchestration and local artifact/report writing.
- run_eda_states.py: CLI entry point.
- eda_states_report.py: standalone reader that rebuilds the complete Markdown report from machine-readable artifacts.

Run the complete synthetic suite in one pass:

~~~powershell
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_eda_states_common scripts.global_macro_research.h6.shared_state.tests.test_eda_states_features scripts.global_macro_research.h6.shared_state.tests.test_eda_states_membership scripts.global_macro_research.h6.shared_state.tests.test_eda_states_inference scripts.global_macro_research.h6.shared_state.tests.test_eda_states_profiles scripts.global_macro_research.h6.shared_state.tests.test_eda_states_walk_forward -v
~~~

The synthetic suite does not load the real databases or execute real-data WF/OOS. The real-data command remains a separate stage and must not be run until synthetic validation is accepted and the owner separately authorizes it:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.run_eda_states
~~~

Local machine artifacts are written under data/gm_dataset/h6_shared_state/eda_states/; they are not intended for Git. fold_memberships.parquet contains OOS memberships only (K2/K3 rows); train membership panels are not retained. Exact sorted ECDF references are stored as compressed per-fold NPZ files under ecdf_references/ and indexed from run_metadata.json. The Markdown report is written to docs/research/global_macro_trading/reports/h6_eda_states_report.md.

The report is generated from the machine-readable run artifacts by `eda_states_report.py` at the end of every WF run. It includes all 40 raw HAC test results (status, OOS N, lag, Wald statistic, degrees of freedom, raw p-value and coefficient vector), all 40 target-cell gate rows, per-K gate totals, and source-state support failures. It explicitly distinguishes test execution from significance and stability. To rebuild the report without rerunning the WF:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.eda_states_report
~~~

Optional artifact and report paths:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.eda_states_report --input-dir PATH --output PATH
~~~

**Current validation status:** implementation and synthetic tests are committed; the test suite has not been executed in the Research Agent environment. Owner-run synthetic PASS is pending. No real-data WF/OOS has been run or authorized.

### EDA-States runtime optimization and progress

The runner now emits a terminal progress bar from 0% to 100%, including PIT descriptor construction, monthly folds, HAC inference, stability evaluation and artifact writing. Design columns are assembled in one block concatenation rather than repeated DataFrame inserts. Train source-profile weighted means and Kish ESS are computed as vectorized matrix operations; stability checks use NumPy arrays and fold-block predictions. HAC lag pairing uses vectorized canonical-position lookup and still preserves missing-date gaps.

Only the known DataFrame fragmentation source was removed. Warnings are not globally suppressed: unexpected numerical, data, or dependency warnings must remain visible. No methodological definitions or statistical gates were changed.


## M3 — Continuous Factor State

M3 uses the registered M0 coordinate vector and the same fold-local PCA selection rule as HMM-A. The selected continuous factor scores are standardized using training rows only. For each of ten target instruments and H5/H20, three L2-ridge quantile surfaces are fitted at q25/q50/q75 with fixed alpha=1.0. The intercept is not penalized. No alpha search is performed.

The M3 primary inference is separate from the quantile-profile fit: exactly 20 OOS joint HAC tests assess whether continuous factor-score coefficients explain mean cumulative log returns relative to the fold-specific unconditional training mean. HAC lag is H-1 (4 for H5, 19 for H20). q25/q50/q75 profile quality and domain diagnostics do not create extra hypotheses.

Profile training applies the existing strict target-end purge and per-instrument source-close deduplication. Train factor scaling, PCA and quantile surfaces are fold-local. PCA bases are orthogonally Procrustes-aligned across adjacent folds using train-fitted loadings only; the alignment basis is stored in fold checkpoints. Factor-dimension changes hard-fail, and alignment cosines are reported as descriptive diagnostics. OOS points outside the coordinate-wise training range are retained with `OUT_OF_DOMAIN` status and a domain-distance diagnostic, not presented as in-domain profiles.

Each completed monthly fold is atomically checkpointed. Resume is automatic. The checkpoint manifest binds the run to input fingerprints, fold boundaries, model settings, library versions and production-source fingerprint. A manifest mismatch, corrupt checkpoint or non-contiguous history is a hard error. Use a new output directory after any input, dependency or production-code change.

Synthetic validation:

~~~powershell
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_m3_quantile scripts.global_macro_research.h6.shared_state.tests.test_m3_inference scripts.global_macro_research.h6.shared_state.tests.test_m3_checkpoint -v
~~~

Before M3, both support and factor-stability minima must be frozen from a pre-OOS diagnostic. It fits only train-fold PCA transforms, counts unique target-end-purged observations with complete M0/PCA input availability, and reports adjacent-fold factor-subspace alignment. It does not fit target quantile models, inspect OOS performance or emit hypothesis tests:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.diagnose_m3_support
~~~

Review `period_support_summary.csv` and choose the minimum complete training observations required in a historical period. Review `factor_alignment.csv` and choose the minimum adjacent-fold principal cosine required for factor stability. Both thresholds must be frozen before opening M3 OOS results.

Run M3 only after the owner has reviewed the synthetic suite, approved the support minimum and explicitly authorized real-data execution:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.run_m3 --minimum-period-support N --minimum-factor-subspace-cosine C
~~~

Replace `N` with the owner-approved positive integer and `C` with the owner-approved value in [0, 1]. Both thresholds are recorded in the checkpoint manifest and run metadata; changing either requires a new output directory.

Optional paths:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.run_m3 --processed-db PATH --decision-db PATH --output-dir PATH --report PATH --minimum-period-support N --minimum-factor-subspace-cosine C
~~~

Machine outputs remain local under `data/gm_dataset/h6_shared_state/m3/`; the report is written to `docs/research/global_macro_trading/reports/h6_m3_report.md`. The 20 raw M3 p-values remain unadjusted until the single registered Holm(140) step with raw EDA-States 40, HMM-A 40 and HMM-B 40 p-values.
