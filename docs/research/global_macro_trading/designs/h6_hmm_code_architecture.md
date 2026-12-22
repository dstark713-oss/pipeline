# H6 HMM — code architecture proposal

**Date:** 2026-12-22  
**Status:** OWNER-APPROVED ARCHITECTURE — IMPLEMENTATION COMMITTED / SYNTHETIC VALIDATION PENDING  
**Stage:** HMM-A/HMM-B architecture only. No implementation, synthetic execution, real-data fit, WF or OOS run is authorized.

## 1. Purpose and research boundary

Implement two matched Gaussian-HMM representations to test whether explicit temporal state persistence contributes information beyond the frozen EDA-States baseline:

- **HMM-A:** HMM on the existing M0-derived PCA representation.
- **HMM-B:** HMM on the twenty continuous EDA-States descriptors (two descriptors × ten instruments).

The branches share the same monthly expanding folds, target construction, K values, horizons, inference convention and stability gates. They differ only in their registered input representation.

HMM is not a direction predictor, volatility/VaR model, trading signal, sizing rule, PnL optimizer or Selector. The output is a filtered state-membership vector and its conditional statistical association with subsequent instrument returns.

## 2. Frozen experiment matrix and hypothesis budget

For each branch:
- K ∈ {2, 3};
- target instrument ∈ the ten H6 instruments;
- horizon ∈ {H5, H20};
- one joint incremental test per target × horizon × K.

This gives exactly 40 hypotheses per branch and **80 HMM hypotheses total**. There are no state-specific univariate tests, no separate transition-matrix tests, no PCA-only tests, no K sweep and no extra feature variants.

The prospective multiplicity family remains:
- EDA-States: 40 raw joint-test p-values;
- HMM-A: 40 raw joint-test p-values;
- HMM-B: 40 raw joint-test p-values;
- M3: 20 hypotheses;
- total: 140 hypotheses.

The already generated intermediate Holm(40) EDA report is descriptive/intermediate only. The eventual Holm(140) calculation must use the original raw EDA p-values, not the EDA-adjusted p-values.

## 3. Shared inputs and branch-specific transformations

### 3.1 HMM-A — M0-derived PCA

- Reuse the canonical M0-derived input panel and its existing PIT/missingness contract. Do not rebuild a parallel feature definition.
- Fit the existing M0 median/IQR scaler on each fold's training observations only.
- Fit PCA on the scaled training observations only.
- Retain the minimum number of components explaining at least 90% of train variance, capped at eight; if eight components do not reach 90%, retain eight.
- Transform OOS rows using the unchanged train-fitted scaler and PCA.
- PCA is solely an input transform inside HMM-A. It has no separate hypothesis family or promotion gate.

### 3.2 HMM-B — continuous EDA descriptors

Use exactly the frozen twenty descriptor columns:
- tail_scale_63 for each of the ten instruments;
- abs_return_persistence_126 for each of the ten instruments.

Rules:
- Use the original continuous descriptor values, not ECDF percentiles, composite scores, fuzzy memberships or hard labels.
- Fit a per-coordinate robust scaler (training median and IQR) on each fold's training rows only; apply unchanged parameters to OOS.
- Do not add or remove descriptors, alter windows, add macro markers, or substitute M1-B features.
- If any required descriptor is unavailable, the row is ineligible for HMM-B input; preserve its position as a gap on the canonical decision grid.

The two branches must retain separate fitted transforms and separate input fingerprints. No cross-branch distance or state-centroid comparison is meaningful.

## 4. Canonical sequence construction and missingness

HMM transitions are defined between adjacent eligible observations, not merely adjacent rows after filtering.

- Preserve the full canonical decision grid and integer decision positions.
- A row is eligible only when the complete branch-specific input vector is finite and valid.
- Split eligible rows into maximal runs of consecutive canonical decision positions.
- Every missing/ineligible row terminates a run. Never concatenate across a gap, forward-fill, insert synthetic observations or infer a transition over missing dates.
- Pass train runs as explicit sequence lengths to the HMM fitting routine.
- A one-row sequence contributes an emission observation but no transition count.
- For OOS filtering, continue the final train sequence only if the first OOS row is the immediate next canonical eligible position. Otherwise initialize a new sequence from the fitted train initial-state distribution.
- Any gap inside OOS resets the filter to the fitted initial-state distribution. The stale posterior must not cross a gap.

The sequence builder must be a pure, independently testable component shared by HMM-A and HMM-B.

## 5. Gaussian HMM model layer

Implemented common model:
- Gaussian emissions with diagonal covariance;
- K ∈ {2, 3};
- fold-local train-only estimation of emission parameters, initial-state distribution and transition matrix;
- finite-parameter and probability-simplex validation;
- converged train fit selected only by train log-likelihood.

**Owner-frozen model configuration:**
1. Exactly five deterministic starts with seeds `29, 30, 31, 32, 33`.
2. Each start uses train-only KMeans initialization (`n_init=1`, Lloyd algorithm, seed equal to the registered start seed).
3. Maximum EM iterations: `200`; relative convergence tolerance: `1e-4`.
4. Diagonal covariance floor: `1e-6` in the fold-transformed input coordinate system.
5. All starts are attempted. Only converged, finite fits are eligible; select the eligible fit with the highest final training log-likelihood. If all five fail, mark that fold/K invalid and emit no posterior. No silent retries or expanded settings.

These are optimizer/reproducibility settings, not scientific hyperparameters. No OOS likelihood, profile quality, stability or p-value may select an initialization.

No BIC/AIC, OOS likelihood, visual state quality or stability statistic may choose K or an initialization.

## 6. Causal OOS filtering

The only OOS state output is the **filtered** posterior P(S_t | x_1,...,x_t). Smoothed probabilities and any operation using future OOS observations are prohibited.

Implement and expose a one-step forward-filter primitive in log space:
- propagate the previous filtered distribution through the train-fitted transition matrix;
- combine with the current observation's emission likelihood;
- normalize stably;
- emit the current filtered posterior.

At the train/OOS boundary, use the final train filtered posterior only when continuity is preserved; otherwise restart from the train-fitted initial distribution. Apply the same reset rule after every OOS gap. Persist the reset reason and sequence/run identifiers for audit.

## 7. State identity across expanding folds

State labels are arbitrary. Align adjacent monthly fits **within each branch and K only** using a global Hungarian assignment.

- HMM-A: map each fold's emission means back through its train-fitted PCA and M0 scaler into the common M0 base-coordinate space.
- HMM-B: map emission means back through its train-fitted robust scaler into the original twenty-descriptor coordinate space.
- Express prior-fold centroids in the current fold's coordinate system using the current fold's fitted transform before calculating costs.
- Build the full RMS Euclidean cost matrix (distance divided by square root of the common coordinate dimension), solve the one-to-one assignment, and compose canonical state IDs.
- Save both transforms' provenance, full cost matrix, mapping, matched distances and assignment summary.

Do not align HMM-A states to HMM-B states or to EDA fuzzy labels. EDA memberships are regression controls, not latent-state identity labels. The incremental joint test is invariant to a permutation of the HMM posterior coordinates when the full K−1 coordinate set is tested.

## 8. Incremental profiles and confirmatory inference

For each fold, target, horizon and matching K, construct the OOS design matrix with:

1. intercept;
2. the existing fold-specific unconditional training reference required by the H6 target contract;
3. **all ten frozen EDA-States source-membership vectors** for the matching K (K2: ten non-reference coordinates; K3: twenty non-reference coordinates);
4. HMM filtered posterior coordinates (K−1 non-reference coordinates).

No interactions, products, feature selection, source removal or extra controls are allowed.

The confirmatory null tests only the incremental HMM contribution:

H0: all K−1 HMM posterior coefficients are jointly zero.

The EDA membership coefficients are nuisance/control terms and are not included in the tested restriction. This directly asks whether HMM state information adds conditional association beyond the corresponding EDA-States representation.

For each target × horizon × K × HMM branch:
- one joint Newey–West/Bartlett HAC Wald test;
- lag H−1 (4 for H5, 19 for H20);
- preserve canonical decision-grid positions and missing gaps; lag distance must never be computed on a compressed valid-row index;
- report raw p-value, Wald statistic, degrees of freedom, sample size, HAC lag, tested coefficient coordinates and model status.

The HMM target/profile calculations must use the existing H6 target purge, source-anchor deduplication and fold-specific unconditional reference. No future target may enter input fitting, HMM filtering, state alignment or model selection.

## 9. Support, stability and invalid-fold handling

Reuse the already registered H6 support/stability definitions without relaxing thresholds or inventing HMM-specific exemptions:
- train-state support diagnostics: each filtered train-state posterior must have mass ≥5% and Kish ESS ≥60; failures are reported without deleting states or refitting a reduced K;
- OOS source-state/target support based on filtered posterior weights and realized-target availability;
- the existing four historical periods and ESS ≥60 rule;
- direction consistency, positive-contribution concentration ≤0.60 and 2024+ relative MSE degradation ≤5%, with the approved undefined-value behavior;
- all required states and input coordinates remain present; failed support is a failed gate, not a reason to drop a state or refit a smaller model.

A fold/K with no valid converged fit is explicitly marked invalid. Do not interpolate posterior values or bridge its dates. The exact aggregation of invalid fold coverage into target-cell and branch-level verdicts must use the registered H6 availability and survival contract; it must not be improvised after OOS results.

## 10. Module architecture

Implemented modules under `scripts/global_macro_research/h6/shared_state/`:

| Module | Responsibility |
|---|---|
| hmm_inputs.py | Load canonical M0 inputs and frozen EDA descriptors; fit/apply fold-local transforms for HMM-A/HMM-B. |
| hmm_sequences.py | Build contiguous train/OOS runs, sequence lengths, boundary continuity and reset metadata. |
| hmm_model.py | Gaussian diagonal HMM fitting, deterministic multi-start orchestration, fit validation and filtered one-step recursion. |
| hmm_alignment.py | Transform-aware centroid reconstruction and Hungarian state alignment within branch/K. |
| hmm_profiles.py | Fold-specific purged target profiles, posterior-weighted support and existing stability gates. |
| hmm_inference.py | EDA-baseline-plus-HMM design matrix, incremental joint HAC tests and guarded 80-test registry. |
| hmm_walk_forward.py | Matched monthly expanding-fold orchestration; streams folds and releases train panels. |
| run_hmm.py | CLI, provenance, artifact writing and automatic Markdown report generation. |

Reuse h6_common.py for canonical folds/targets/purge where exact equivalence is demonstrated. Reuse EDA-States membership outputs or deterministic fold-local membership builder as the frozen baseline. Do not modify closed M0/M1 behavior. Keep branch-specific transforms, models and artifacts separate.

## 11. Memory and artifact contract

Use the EDA-States streaming lesson:
- never retain expanding train panels across folds;
- process one fold and K at a time;
- retain OOS filtered posteriors, compact train parameters/profiles and small diagnostics only;
- write per-fold transform/model metadata as compact artifacts;
- release large temporary matrices immediately after each fold;
- never write full in-sample train posterior panels unless a separately approved diagnostic requires them.

Local machine artifacts:
- branch-specific fold transform references;
- fold/K HMM parameters and transition matrices;
- OOS filtered posterior panel with canonical positions and reset flags;
- state-alignment matrices and canonical mappings;
- target-cell inference and stability CSV/Parquet;
- run metadata with code commit, input fingerprints, library/version, fold boundaries and full frozen configuration.

Human-readable reports must be generated from those machine artifacts by the runner. CSV/Parquet must not be the only place where gate outcomes exist. Reports must show all 80 HMM tests, invalid folds, support/stability gates and branch summaries. The final 140-family Holm remains blocked until M3's 20 tests are available.

## 12. Synthetic test contract

Before any real-data run, the owner-run synthetic suite must cover at least:

1. Train-only scaling/PCA and descriptor scaling; OOS rows never affect fitted parameters.
2. Exact M0/PCA reconstruction and HMM-B inverse scaling in common alignment coordinates.
3. Sequence splitting at every missing canonical position; no fictitious transition across gaps.
4. One-row sequences contribute emissions but no transition counts.
5. Filtered posterior matches a hand-computed forward recursion fixture.
6. Filter output at time t is invariant to adding/changing future OOS observations after t (no smoothing/lookahead).
7. Train/OOS boundary continuation only when canonical positions are adjacent.
8. OOS gaps reset to the train initial distribution.
9. Posterior vectors are finite, bounded and sum to one.
10. Invalid/non-converged fits are marked invalid; no silent retry or fallback.
11. Multi-start selection uses train log-likelihood only.
12. Hungarian assignment is globally optimal and stable under known label permutations.
13. Alignment is branch/K-local and uses reconstructed common coordinates.
14. Incremental design contains all matching EDA baseline coordinates plus exactly K−1 HMM coordinates.
15. Joint restriction tests only the HMM coordinates.
16. Target purge/source-anchor deduplication and canonical HAC gap distances are preserved.
17. HAC lags are exactly 4/19 for H5/H20.
18. Exactly 40 hypotheses per branch and 80 total are emitted.
19. Prospective Holm refuses to issue a final verdict until all 140 raw p-values, including M3, are present.
20. Report generator emits complete gate summaries directly from machine-readable outputs.

No test PASS is claimed until the owner runs the suite and reports it.

## 13. Owner approval, implementation and execution gates

The owner approved this architecture and explicitly retained the five seeds `29–33`. The model configuration above is frozen for this implementation.

Implementation is committed under `scripts/global_macro_research/h6/shared_state/`:
- `hmm_inputs.py`, `hmm_sequences.py`, `hmm_model.py`, `hmm_alignment.py`;
- `hmm_profiles.py`, `hmm_inference.py`, `hmm_walk_forward.py`, `hmm_report.py`, `run_hmm.py`;
- synthetic tests in `scripts/global_macro_research/h6/shared_state/tests/test_hmm_*.py`.

Runtime artifacts default to `data/gm_dataset/h6_shared_state/hmm/`; the generated human-readable report defaults to `docs/research/global_macro_trading/reports/h6_hmm_report.md`.

**Current gate:** implementation and synthetic test code are committed. The owner must run the full synthetic suite and report PASS/FAIL. Any failures are fixed before the next gate. The real-data monthly WF/OOS run remains separately blocked and requires a distinct explicit owner authorization after synthetic PASS.

No real-data fit, monthly WF or OOS execution has been performed by the Research Agent.


## 14. Mandatory fold checkpoint and resume rule

**Mandatory operational rule for every H6 HMM walk-forward run:** each fully completed monthly fold must be durably checkpointed before the runner advances to the next fold. A restart must restore completed folds and continue from the first missing fold; it must never recompute a valid completed fold merely because a later fold, aggregation, report or process failed.

Implementation contract:
- One checkpoint per completed outer monthly fold, containing that fold's OOS panels, fold/K fit diagnostics, transform metadata, state-alignment records, compact fold-local target-model records, and the previous-model state required to align the next fold.
- Checkpoint writes are atomic: write a temporary file, flush/fsync, then replace the final checkpoint path. An incomplete temporary file is never treated as a completed fold.
- A run manifest binds checkpoints to the exact input fingerprints, ordered fold boundaries, frozen HMM configuration, library versions and production-source fingerprint.
- Resume validates the manifest before loading any checkpoint. A mismatch or corrupt checkpoint is a hard error; never silently mix runs, delete checkpoints or recompute under changed inputs/settings.
- Checkpoint payloads are restored in fold order. Final inference, support/stability aggregation and report generation are rebuilt from restored plus newly completed fold outputs.
- Checkpoints remain local runtime artifacts under `data/gm_dataset/h6_shared_state/hmm/checkpoints/`; they are not committed to Git.
- A fresh run with different inputs/code/configuration must use a new output directory. Any intentional restart must be explicit and must not overwrite an incompatible checkpoint set.

This durability rule does not alter model fitting, seed selection, state alignment, OOS filtering, target construction, inference, multiplicity or stability gates. It only makes execution restartable and prevents completed folds from being lost to late-stage failures.
