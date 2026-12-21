# H6 EDA-States — code architecture proposal

**Date:** 2026-12-22  
**Status:** IMPLEMENTATION COMMITTED — OWNER SYNTHETIC VALIDATION PENDING  
**Design authority:** `designs/h6_eda_states_design_proposal.md`, Section 12 and owner-approval record in Section 13.  
**Scope:** engineering architecture only. This document does not authorize implementation, test execution, real-data fitting, walk-forward or OOS runs.

## 1. Purpose and non-goals

Translate the approved EDA-States design into small, independently testable Python modules while reusing the accepted H6 data/PIT contract and avoiding changes to closed M0/M1 behavior.

This architecture builds the EDA-States research baseline only. It does not build an ML Selector, connect LogReg/EWMA outputs, choose trading models, create trading rules, size positions, or promote anything into a production/agent workflow. Selector integration is a later project and is not an implementation dependency.

No new descriptor, window, K, horizon, feature sweep or model challenger is introduced. The only configurations remain K=2/K=3 and H5/H20.

## 2. Existing code to reuse

The implementation should reuse, without changing their semantics:

- `data.py`: canonical `PanelInputs`, target IDs, source series and existing database loading.
- `coordinates.py::_series_anchor`: canonical source-anchor and PIT eligibility behavior.
- `m1_models.py::monthly_expanding_folds`: existing calendar-month expanding fold definition, after a small extraction into a neutral shared module if needed.
- `m1_walk_forward.py::select_profile_training_observations`: target-end purge and per-instrument source-close deduplication, after moving the helper to a neutral shared module if needed.
- Existing H6 target construction and continuity-segment rules. Do not fork a subtly different definition for EDA-States.

Before implementation, inspect the exact current implementations and tests. If shared helpers are extracted, preserve their public behavior and add equivalence/regression tests. Do not refactor M1 model logic, alter M1 artifacts, or rerun M1.

## 3. Proposed module layout

All modules remain in the existing package `scripts/global_macro_research/h6/shared_state/` to match current repository organization.

| Module | Responsibility | Main public interface |
|---|---|---|
| `h6_common.py` | Neutral shared fold/target/purge helpers extracted without semantic changes, only if required to avoid private cross-module imports | `monthly_expanding_folds`, `target_return`, `select_profile_training_observations` |
| `eda_states_features.py` | Build raw PIT descriptor panel for ten instruments | `build_eda_state_descriptors(inputs)` |
| `eda_states_membership.py` | Fit train-only ECDF references, create composite scores and K2/K3 soft memberships | `fit_membership_transform(train_raw)`, `transform_memberships(frame, transform)` |
| `eda_states_design.py` | Create stable additive source-membership design matrices and registered cell keys | `build_eda_design_matrix(frame, k)` |
| `eda_states_profiles.py` | Purged train reference profiles, OOS source-state ESS and target-cell stability gates | `build_eda_train_profiles(...)`, `build_eda_stability(...)` |
| `eda_states_inference.py` | OOS joint HAC/Wald tests, fixed 40-cell EDA registry and prospective-family interface | `joint_hac_wald(...)`, `build_eda_hypothesis_grid(...)` |
| `eda_states_walk_forward.py` | Fold orchestration, artifact assembly, metadata and diagnostics | `run_eda_states_walk_forward(...)` |
| `run_eda_states.py` | CLI entry point and path arguments only | `main()` |
| `tests/test_eda_states_*.py` | Synthetic tests by module and end-to-end contract | — |

Do not create a generic framework or abstract plugin layer. Keep functions typed, dataframes explicit, and transformation parameters serializable.

## 4. Raw descriptor builder

### Input and output

Input: existing `PanelInputs` from `data.py`.

Output: one row per canonical decision date, with the original date/grid preserved. For each of ten instrument IDs, emit:

- raw `tail_scale_63`;
- raw `abs_return_persistence_126`;
- descriptor availability/status fields;
- source anchor timestamp and continuity segment identifiers sufficient to audit PIT provenance.

No macro markers, volume proxies, targets, future returns, M1-B features or block-averaged inputs enter this module.

### Rolling calculations

For each decision date/instrument, obtain the latest eligible source anchor strictly before the canonical decision timestamp through the existing anchor helper. Use only return observations whose source intervals are available before that timestamp. Every window must be entirely within one approved continuity segment.

- Q90: 63 eligible contiguous absolute returns. Use a deterministic linear empirical quantile convention (`numpy.quantile(..., method="linear")`) so implementation/library defaults cannot silently change the statistic.
- ACF persistence: 126 eligible contiguous absolute returns. Center the full 126-value series by its own window mean. For lag k=1..5, compute the conventional biased sample ACF:
  `sum((x[t]-mean)*(x[t-k]-mean), t=k..n-1) / sum((x[t]-mean)^2, t=0..n-1)`.
  The descriptor is the unweighted arithmetic mean of the five lag values. Require at least 100 valid pairs at every lag. A zero/non-finite denominator makes the descriptor unavailable.

These conventions operationalize the approved Q90 and mean-ACF definitions; they do not add alternative estimators or parameter variants.

If a window is incomplete, crosses a continuity break, contains invalid required observations, or fails the ACF support/denominator condition, mark only that instrument's relevant descriptor unavailable. The instrument membership later becomes unavailable if either descriptor is unavailable. Never fill, winsorize, bridge, or substitute zero. Preserve the canonical date row and all other instruments' values.

## 5. Train-only membership transformation

Fit a separate empirical CDF for each descriptor and instrument using only eligible rows in the current fold's training partition. Transform raw descriptors to `u_tail` and `u_persistence`. The fixed composite is:

`risk_condition_score = 0.5 * u_tail + 0.5 * u_persistence`.

Fit a second train-only empirical CDF to the composite score for each instrument. Its output `u` is the input to the approved fuzzy memberships. Use deterministic right-rank ECDF semantics: `searchsorted(sorted_train, x, side="right") / n_train`; values outside train support saturate at 0/1 and range flags are retained. The same fitted references transform OOS rows; no OOS refitting.

K=2:
- `w_low = 1-u`
- `w_high = u`

K=3:
- `w_low = max(1-2u, 0)`
- `w_mid = 1-abs(2u-1)`
- `w_high = max(2u-1, 0)`

Validate finite weights, [0,1] bounds and row sum 1 within fixed numerical tolerance. These are fuzzy memberships, never posterior probabilities. Hard `argmax` labels may be emitted in a separate display-only field and must not enter the design matrix or inference.

The transform object must persist sorted train reference arrays, sample counts, tie/range metadata and a deterministic schema/version. Do not persist fitted parameters from full-sample data.

## 6. Baseline design matrix

For each target instrument × horizon × K cell, use all ten source instruments' memberships additively.

- K=2: ten non-redundant membership coordinates (one per source instrument; the other category is the reference).
- K=3: twenty non-reference coordinates (two per source instrument).
- Include intercept and the fold-specific unconditional training reference exactly as required by the approved H6 target/profile contract.
- No interactions, products, feature selection, source dropping, extra controls or per-instrument model variants.

Column order is fixed by the canonical ten-instrument order, then membership category order. Missing source membership makes that target-date design row unavailable; it must not shift columns or compress the canonical time grid.

## 7. Profiles, support and stability

Train profiles use the existing target-end purge and source-anchor deduplication contract. For each fold, target instrument and H5/H20, retain the unconditional train reference and the membership-weighted state mean plus soft-weight Kish ESS for every source instrument/state. For the target-cell 2024+ relative-MSE gate, fit the registered additive OLS design (intercept plus all source-membership coordinates) on purged train observations and evaluate it OOS against the unconditional train-mean forecast. This keeps the forecast terms identical to the confirmatory baseline; it does not introduce a separate model-selection family.

OOS support:
- For every source instrument, membership state and OOS historical period, calculate Kish ESS from the soft OOS weights on dates where the relevant target is realized and valid.
- ESS = (sum w)^2 / sum(w^2); ESS ≥60 passes.
- A source-state is supported in a period if its ESS passes.
- Aggregate target-cell support passes only if every membership state from every one of the ten source instruments used by that K configuration is supported in at least three of the four registered periods. No source or state may be silently dropped.

The remaining direction-consistency, positive-contribution concentration and 2024+ relative-MSE degradation gates apply at target-cell level, with the definitions and thresholds in the approved design. Undefined required comparisons fail rather than being treated as zero. Persist both source-state diagnostics and the aggregate target-cell gate reason codes.

The branch-level survival rule remains six unique instrument/horizon pairs out of twenty, spanning at least three target instruments and both horizons, with the complete statistical and stability gate. The same pair is counted once per K only according to the already registered aggregation rule; do not inflate survival by counting multiple source instruments as separate target hypotheses.

## 8. Confirmatory inference and multiplicity

Each target × horizon × K cell produces one joint test of all source-membership coefficients:

- K2: joint null of ten coefficients.
- K3: joint null of twenty coefficients.
- Newey-West HAC with Bartlett kernel and lag H−1: 4 for H5, 19 for H20.
- Preserve original canonical decision-grid positions when observations are unavailable. HAC lag distances refer to grid positions, not compressed valid-row indices.

The EDA branch contains exactly 40 registered hypotheses (10 targets × 2 horizons × 2 K). No descriptor-level tests, source-instrument subtests, hard-label tests or extra pairwise tests are generated.

The prospective multiplicity family is 140 hypotheses: EDA-States 40 + HMM-A 40 + HMM-B 40 + M3 20. The historical M1 family remains separate and immutable. EDA-States implementation may calculate/store its raw p-values, but must not claim a final prospective Holm verdict before the complete prospective family is available. Apply the registered Holm FWER 5% procedure once to the complete prospective 140 family. Do not make a program-wide FWER claim across historical and prospective families.

## 9. Walk-forward orchestration and artifacts

Use monthly expanding folds with train-only transformations. One fold must follow this order:

1. Build or load the immutable raw descriptor panel.
2. Select fold train/test rows from the canonical date grid.
3. Fit descriptor ECDFs and composite ECDFs on train rows only.
4. Transform train and OOS rows with the frozen fold transforms.
5. Produce both K2 and K3 memberships.
6. Build fold-specific purged train profiles and OOS target outcomes.
7. Assemble OOS rows, retaining canonical grid positions and missingness.
8. Calculate target-cell joint HAC tests and support/stability diagnostics.
9. Write fold metadata and deterministic artifacts.

Proposed local output root:

`data/gm_dataset/h6_shared_state/eda_states/`

Machine artifacts (not committed):
- `raw_descriptors.parquet` or CSV if project dependencies do not support Parquet;
- `fold_memberships.parquet` containing OOS memberships only (both K2/K3); train memberships are consumed fold-locally and discarded;
- `fold_train_profiles.parquet` containing fold-specific purged regression profiles;
- `source_state_support.parquet`;
- `target_cell_inference.csv`;
- `target_cell_stability.csv`;
- `run_metadata.json` with code commit, input fingerprints, fold boundaries, descriptor/membership schema versions and configuration;
- `ecdf_references/fold_YYYY-MM.npz` with exact sorted train-only ECDF references, written and released one fold at a time.

Human report:
`docs/research/global_macro_trading/reports/h6_eda_states_report.md`.

All machine artifacts remain local and out of Git. The report must distinguish unavailable cells from failed gates and must not imply that a statistical association is causal or directly tradable.

## 10. Synthetic test architecture

Tests are split by module and use small deterministic fixtures; no real market dataset is needed.

1. Descriptor windows end strictly before decision timestamp.
2. Q90 matches hand-calculated linear quantile fixture.
3. ACF lags 1–5 match hand-calculated biased sample ACF fixture.
4. Exact 63/126 boundaries and invalid/missing observations.
5. Segment breaks are never bridged.
6. ACF valid-pair minimum and zero-denominator behavior.
7. Train ECDF references contain no OOS observations.
8. ECDF ties and below/above-range saturation are deterministic.
9. K2/K3 weights are bounded, sum to one and monotone in u.
10. Hard labels are display-only and absent from model columns.
11. Missing instrument does not shift other columns or canonical positions.
12. Target-end purge and source-anchor deduplication are preserved.
13. Kish ESS uses soft weights; exact ESS=60 passes.
14. Aggregate support gate requires every source-state and at least three periods.
15. Target-cell stability gates fail on undefined required 2024+ comparisons.
16. HAC uses canonical grid distances and exact lags 4/19.
17. Exactly 40 EDA hypotheses; no descriptor/source subtest expansion.
18. Prospective family builder requires exactly 140 registered hypotheses before final Holm adjustment.
19. HMM incremental design includes the EDA baseline terms before HMM posterior coordinates.

Modules and tests are implemented as one coherent batch. The owner runs the complete synthetic suite once and reports PASS/FAIL. No CI, local execution or test PASS is claimed by this architecture document.

## 11. Implementation and validation sequence

Owner approved the architecture on 2026-12-22 and explicitly selected a batch implementation workflow: implement all modules and synthetic tests in one coherent pass, then run the complete synthetic suite once. Do not pause between modules for individual owner-run test cycles.

Implemented modules are listed in the repository README. Shared fold/target/purge helpers were added in `h6_common.py`; closed M1 modules were not modified. The complete synthetic suite is committed as six test modules. The runner streams expanding folds: it does not retain train panels across folds, keeps only compact train fits/profiles, and stores OOS rows once per K. Exact ECDF references are compressed to per-fold NPZ artifacts. The owner runs that suite locally, reports PASS/FAIL, and the Research Agent fixes failures before any real-data execution.

Real-data monthly WF/OOS remains a separate stage requiring explicit owner authorization after synthetic PASS. HMM architecture/design and implementation remain downstream and blocked until EDA-States implementation and synthetic validation are accepted.

## 12. Owner approval and implementation record

Owner approved the architecture and batch implementation workflow on 2026-12-22. The implementation and synthetic tests are committed. This approval does not constitute a synthetic PASS or authorize real-data WF/OOS.

**Current status:** code committed; owner-run synthetic validation pending; real-data/OOS execution not run and not authorized.
