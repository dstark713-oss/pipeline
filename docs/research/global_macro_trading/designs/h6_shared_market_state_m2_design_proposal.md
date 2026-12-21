# H6 M2 — Gaussian HMM design proposal

**Date:** 2026-12-22  
**Status:** SUPERSEDED AS IMPLEMENTATION PLAN — SEE EDA-STATES-FIRST DESIGN  
**Stage:** M2 design only. No M2 implementation, model fit, real-data walk-forward, or OOS evaluation is authorized until this proposal is approved.

## 1. Purpose and boundary

M2 tests whether explicitly modeling temporal persistence improves the identification of reproducible shared market states relative to the memoryless M1 GMM specification.

M2 remains inside the registered H6 scope:
- identify shared market states from the eight market blocks;
- estimate instrument-specific H5/H20 conditional response profiles;
- assess state support, temporal reproducibility, domain shift and profile stability.

M2 does **not** create a direction predictor, volatility forecast, VaR/ES estimate, trading signal, position-sizing rule, PnL optimizer, portfolio weight or Selector promotion.

The M1 result does not authorize feature or parameter adaptation. M2 is the next pre-registered architecture in the fixed M0 → M1 → M2 → M3 sequence.

## 2. Model input and fixed configuration matrix

### 2.1 Input representation

Use the same M0-derived, train-only PCA representation as M1-A:
- complete M0 input vector only; no imputation;
- fold-local M0 median/IQR scaling fitted on train rows only;
- PCA fitted on train rows only;
- minimum number of components explaining at least 90% of train variance, capped at 8; if 90% is not reached, use 8;
- OOS observations transformed by the unchanged fold-fitted scaler and PCA.

M2 is a **single PCA-HMM branch**. M1-B's 22-feature pack is not an M2 input branch. This preserves the already registered M2 architecture and avoids selecting M2 inputs in response to M1 results.

### 2.2 Closed configuration matrix

Only:
- K=2 and K=3;
- H5 and H20 profiles.

Exactly four configurations: H5/K2, H5/K3, H20/K2 and H20/K3. The state model is fitted once per fold and K; the same filtered state probabilities feed both horizons. No K sweep, BIC selection, alternate horizon, feature variant, initialization-count sweep or adaptive expansion is allowed.

## 3. Sequence construction and missing observations

The HMM must receive explicit sequence boundaries. Concatenating observations across missing model-input dates would create fictitious one-step transitions.

Proposed rule:
1. Preserve the canonical ordered decision-date grid and its original row positions.
2. A row is eligible only when the complete M0-derived vector is available and valid under the existing PIT/quality contract.
3. Split eligible observations into maximal contiguous runs on the canonical decision grid. Any excluded/incomplete decision-grid row terminates the current run. Never bridge a gap by treating the next eligible row as the immediate successor.
4. Pass each train run as a separate sequence (lengths) to HMM fitting. A run of length one contributes an emission observation but no transition count.
5. OOS filtering continues a train sequence only when the first OOS observation is the immediate next eligible position after the final train observation. If a gap intervenes, initialize a new sequence using the fitted start-state distribution.
6. Apply the same rule to gaps inside OOS. After a gap, restart from the fitted start-state distribution; do not carry a stale posterior across the gap.

No synthetic rows, forward-fill, zero-return insertion or inferred transitions across gaps are permitted.

## 4. Gaussian HMM specification

Proposed fixed model:
- Gaussian HMM with diagonal emission covariance;
- K ∈ {2,3};
- transition matrix and initial-state distribution learned from train sequences only;
- EM maximum iterations: 500;
- convergence tolerance: 1e-3;
- five deterministic initializations with fixed seeds 29, 30, 31, 32 and 33;
- diagonal covariance floor: 1e-5, subject to confirmation of the chosen library's exact parameter semantics before implementation.

For each initialization:
- fit only on the train sequences of the current fold;
- retain only converged fits with finite parameters, valid probability vectors/matrices and finite train log-likelihood;
- select the converged candidate with the highest train log-likelihood;
- if none of the five candidates converges validly, mark that fold/K fit invalid. Do not silently increase iterations, change seeds, relax tolerance or retry with alternative covariance structures.

No BIC, AIC or OOS metric is used to select K or initialization. Choosing the highest train likelihood among the five pre-registered deterministic initializations is an optimizer-initialization rule, not an OOS model search.

## 5. Causal OOS state probabilities

The only permitted OOS state output is the **filtered posterior**:

P(S_t | x_1…x_t)

Smoothed probabilities using future observations are prohibited.

Filtering uses the standard forward recursion in numerically stable log space. For the first OOS observation:
- if it directly follows the final train observation in the same contiguous sequence, initialize from the final train filtered posterior and propagate once through the fitted transition matrix before evaluating the first OOS emission;
- otherwise start a new sequence from the fitted train initial-state distribution.

For every subsequent contiguous OOS observation, propagate the previous filtered posterior through the transition matrix and update with the current emission likelihood. Missing/incomplete observations break the recursion as specified in Section 3.

The implementation must expose a testable one-step filtering primitive. It must not call a full-sequence smoothing/predict API for OOS output.

## 6. State identity across expanding folds

State labels are arbitrary and may permute between monthly fits. Use the already approved global Hungarian assignment principle.

For adjacent folds:
1. Take the previous fold's HMM emission means in its PCA coordinates.
2. Invert the previous PCA and previous train-only M0 scaler to reconstruct the corresponding M0 base-coordinate centroids.
3. Apply the new fold's M0 scaler and new fold's PCA to express those centroids in the current fold's PCA coordinate space.
4. Compare with current-fold HMM emission means using the full RMS Euclidean distance matrix (Euclidean distance divided by sqrt(current PCA dimension)).
5. Find the global minimum-cost one-to-one assignment with the Hungarian algorithm.
6. Compose the previous-to-current assignment into stable canonical state IDs.

Retain the complete cost matrix, mapping, matched distances, total/mean cost and coordinate dimension. Do not compare absolute alignment costs with M1-B or interpret low alignment cost as a statistical survival test.

Posterior columns must be reordered to canonical IDs before writing OOS artifacts or computing agreement diagnostics.

## 7. Train support, confidence and HMM-specific diagnostics

Retain the registered state support gates without modification:
- train posterior mass share ≥5%;
- train Kish ESS ≥60;
- a state failing either criterion is unsupported.

Retain registered OOS confidence thresholds:
- K=2: max filtered posterior ≥0.60;
- K=3: max filtered posterior ≥0.50.

Retain the existing train-to-OOS nearest-neighbour RMS distance definition and train-only leave-one-out q95 reference in the current PCA coordinate space. OOD remains diagnostic only; no new OOD cutoff or automatic KILLED rule is introduced.

HMM-specific descriptive diagnostics:
- fitted train transition matrix, with rows and columns mapped to canonical state IDs;
- train initial-state probabilities;
- expected geometric state duration in **eligible consecutive decision observations**, calculated as 1/(1 − A_kk) when A_kk < 1;
- empirical train transition counts and empirical run-length summaries, with sequence breaks respected;
- filtered posterior occupancy and transition summaries clearly separated from Viterbi path diagnostics.

These are descriptive diagnostics. No minimum self-transition probability, duration threshold or persistence-based survival gate is added. Viterbi labels must not replace filtered posterior weights in profiles or confirmatory inference.

## 8. Profiles and confirmatory inference

Use the existing M1 profile and inference contract unchanged:
- ten instruments × H5/H20;
- posterior-weighted profiles, not hard-label-only profiles;
- target-end purge and source-close deduplication for train profile observations;
- period ESS computed from OOS filtered posterior weights on target-available observations;
- period-support minimum ESS ≥60;
- existing direction-consistency, positive-contribution concentration and 2024+ relative MSE degradation gates;
- Newey-West HAC with Bartlett kernel and lag H−1, preserving the original decision-grid positions when target observations are missing;
- fixed 140-hypothesis family and Holm FWER 5%.

M2 contributes exactly 40 registered hypotheses: 10 instruments × 2 horizons × 2 K values. M2 does not create additional tests for transition probabilities, durations, Viterbi paths, state occupancy or initialization diagnostics.

A state/profile is not statistically confirmed unless its registered joint posterior test passes Holm and all applicable local support/stability gates pass. Branch-level SURVIVED/KILLED thresholds remain those already registered in the main H6 specification. No gate is relaxed because M1 was killed.

## 9. Fold and artifact contract

One monthly expanding WF:
- train data strictly precede the OOS month;
- train scaler, PCA, HMM, transition matrix, initial-state distribution and OOD reference are fitted using train data only;
- OOS filtering is causal and uses frozen train parameters;
- no future target enters fitting, state alignment, filtering or OOD calculation.

Proposed artifacts:
- m2_oos_filtered_posterior_and_targets.csv;
- m2_train_state_support.csv;
- m2_fold_diagnostics.json;
- m2_state_alignment.json;
- m2_transition_diagnostics.json;
- m2_profile_train_posterior_and_targets.csv;
- m2_walk_forward_metadata.json;
- profile, inference, stability and final verdict Markdown reports.

All machine-readable run artifacts remain local/ignored unless separately requested. Human-readable reports are committed under docs/research/global_macro_trading/reports/.

## 10. Required synthetic tests before any real-data run

At minimum:
1. sequence splitting breaks on every excluded canonical decision-grid row;
2. no transition is counted across a sequence boundary;
3. a one-observation sequence contributes no transition;
4. filtering recursion matches a hand-calculated small Gaussian-HMM example;
5. first OOS filtered posterior correctly propagates the final train posterior when contiguous;
6. first OOS observation after a gap restarts from fitted start probabilities;
7. future OOS observations cannot alter earlier filtered posterior values;
8. the OOS path never invokes smoothing;
9. fixed five seeds and train-likelihood initialization selection are deterministic;
10. non-converged/invalid initializations are rejected, and all-invalid candidates mark the fold/K fit invalid;
11. fold-to-fold Hungarian state mapping preserves canonical identity under a synthetic label permutation and changed PCA/scaler;
12. posterior columns are reordered before profile/inference outputs;
13. transition matrix rows sum to one and canonical remapping is applied consistently;
14. target values are excluded from all HMM fitting/filtering/alignment/OOD inputs;
15. the fixed 140-hypothesis family receives exactly 40 M2 tests, with unavailable M3 placeholders retained until M3 is implemented.

The user must report local synthetic-test PASS before any real-data M2 run is considered.

## 11. Owner decisions requested

Please approve or amend these items before implementation:
1. **Sequence boundaries:** excluded canonical decision-grid rows break HMM sequences; no transitions across gaps.
2. **OOS initialization:** carry the final train filtered posterior only across a directly contiguous train/OOS boundary; otherwise restart from fitted start probabilities.
3. **Initialization policy:** five deterministic seeds 29–33; choose the valid converged fit with the highest train log-likelihood.
4. **Covariance floor:** proposed 1e-5; confirm after the library API semantics are checked.
5. **State alignment:** reuse the approved inverse-PCA/inverse-scaler/re-transform plus Hungarian assignment protocol.
6. **Persistence diagnostics:** transition matrix and duration summaries are descriptive only; no extra survival gate.

**No M2 code, real-data fit, OOS run or hypothesis evaluation is authorized until the owner approves the design and the covariance-floor/library detail is fixed.**


## 12. Owner-approved architecture correction — 2026-12-22

The owner approved a redesign of the M2 path before implementation. This original PCA-only M2 proposal is retained as historical design context and is **not** an executable implementation specification.

The approved direction is now:

1. Build **EDA-States** first: derive interpretable local condition labels for each of the eight H6 market blocks from the completed Stage 4 EDA evidence; specify, implement and synthetically validate the baseline before HMM.
2. Then evaluate two Gaussian HMM representations under matched folds and registered criteria:
   - HMM-A: M0-derived PCA representation.
   - HMM-B: continuous EDA-derived descriptor representation underlying EDA-States.
3. No standalone PCA significance or validation test family. PCA is assessed only as HMM-A's input representation.
4. EDA-States is a genuine statistical baseline. Each HMM branch must demonstrate incremental statistical information conditional on the EDA-States baseline, not merely reproduce its conditional profiles.
5. The prospective hypothesis budget and Holm family are specified in the EDA-States design proposal. The previous historical M1 family is not silently rewritten.
6. No HMM implementation or real-data/OOS run is authorized until EDA-States is designed, implemented, synthetically tested and owner-reported PASS.

The earlier five-seed proposal (29–33), covariance-floor proposal and remaining HMM implementation details are not owner-approved by this correction. They must be reconsidered in the redesigned HMM specification.

The detailed current proposal is docs/research/global_macro_trading/designs/h6_eda_states_design_proposal.md. This addendum supersedes conflicting input-branch and sequencing statements above; other technical details remain historical candidates, not current authorization.
