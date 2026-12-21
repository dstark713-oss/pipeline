# H6 — EDA-States design proposal

**Date:** 2026-12-22  
**Status:** PROPOSED — OWNER APPROVAL REQUIRED  
**Stage:** EDA-States research design only. No feature calculation, label generation, synthetic implementation, real-data model fit, walk-forward, or OOS evaluation is authorized by this proposal.

## 1. Purpose

Build an interpretable, EDA-derived baseline for describing market conditions before asking HMM to discover latent temporal states.

The design addresses a gap in the original H6 sequence: M0 supplied an unconditional reference, while M1 tested two GMM specifications without an independent, conditional-statistics-based regime baseline. M1-A and M1-B were both KILLED under the registered inference and stability rules. That result applies to those GMM specifications; it does not establish that the broader market-regime concept is invalid.

EDA-States is not an attempt to rehabilitate M1 or to pre-label the answers that HMM must reproduce. It is an independently interpretable baseline built from the completed Stage 4 EDA evidence. HMM must later demonstrate incremental value beyond this baseline.

## 2. Research boundary

The work is restricted to the existing H6 universe and its approved point-in-time contract:

- Ten target instruments: IMOEX, RGBI, CNY/RUB, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold and Copper.
- Eight market blocks: US Equities (S&P 500 + Nasdaq 100), IMOEX, Crypto (BTC + ETH), CNY/RUB, RGBI, Brent, Gold and Copper.
- Internal divergence within US Equities and Crypto must remain observable; neither pair may be reduced to an average that erases disagreement between its members.
- DXY, US10Y, US5Y and US13W remain descriptive macro context only. They do not enter EDA-States labels or the later HMM-B model input unless a separate owner-approved change is made.
- VIX is excluded from the H6 state universe.
- CNYRUBF and IMOEXF remain volume proxies, not price inputs.
- Brent, Gold and Copper retain VENDOR_CONTINUOUS_ASSUMPTION.

The accepted canonical PIT decision panel, decision timestamp, continuity rules, freshness/status rules and target construction remain unchanged. This work does not reopen Stages 1–3 data audits.

## 3. Stage 4 EDA evidence and its limits

Primary provenance:
- `docs/research/global_macro_trading/EDA_DESIGN.md`
- `docs/research/global_macro_trading/reports/eda/eda_atlas.md`
- `docs/research/global_macro_trading/reports/eda/eda_for_review.md`
- Existing Stage 4 machine outputs where they are present and traceable.

Relevant observations in the committed EDA synthesis include:
- absolute- and squared-return dependence across multiple series, motivating investigation of volatility persistence rather than assuming independent observations;
- substantial variation in rolling-volatility scale across series;
- differences in cross-asset dependence between high- and low-amplitude conditions;
- retrospective volatility-state contrasts;
- asymmetric and heavy-tailed return distributions for several instruments.

These are descriptive observations only. The Stage 4 reports explicitly contain no p-values, multiplicity correction, OOS validation or causal claims. Their historical volatility-state thresholds are retrospective full-sample thresholds and must not be reused as deployable labels. Every threshold and transformation used in EDA-States must be reconstructed point-in-time inside each train fold.

The EDA audit must distinguish findings actually supported by the H6 ten-instrument/eight-block universe from findings involving excluded markers or other instruments. A broad EDA statistic is not automatically relevant to every H6 block.

## 4. EDA-States representation

### 4.1 Local block labels

EDA-States is a shared market-configuration baseline composed of **eight contemporaneous block-level condition labels**. At each decision date, every eligible block receives one local label under the selected fixed state-count configuration:

- S1: K=2 local labels per block;
- S2: K=3 local labels per block.

The eight labels are retained as an ordered configuration vector. They are not concatenated into a categorical joint state with 2^8 or 3^8 possible combinations. Such a Cartesian state space would create severe sparsity and is not the intended baseline.

The labels describe each block's own EDA-supported condition. The baseline model uses their categorical effects additively, without cross-block interaction expansion. This preserves a common market-date representation while keeping the local interpretation visible.

### 4.2 Descriptor audit before feature freeze

The exact descriptor dictionary is **not yet approved**. It must be derived in a bounded read-only review of Stage 4 EDA and then presented for owner approval before any feature calculation.

Candidate descriptive families to inspect, not an automatic inclusion list:
1. volatility level or expansion;
2. persistence of absolute/squared returns;
3. downside/upside asymmetry or tail concentration;
4. conditional cross-asset coupling or dispersion where Stage 4 EDA provides direct evidence and exact interval matching is possible;
5. directional persistence only where the completed EDA provides a direct, economically interpretable basis.

For each proposed descriptor, the design review must document:
- exact Stage 4 source table/report and finding;
- economic interpretation and expected ordering, if ordinal;
- exact trailing formula and window;
- minimum valid support;
- continuity and exact-interval requirements;
- PIT availability at the decision timestamp;
- treatment of missing or degenerate values;
- why it is not redundant with another selected descriptor.

The final pack must be compact, with a hard cap of two continuous descriptors per block unless the owner explicitly approves an exception. The paired US Equities and Crypto blocks must retain member-level divergence in their descriptor construction.

### 4.3 Explicit exclusions

Do not copy or repurpose:
- the M1-B 22-feature pack;
- H6 Layer 1 or Layer 2 feature pools;
- features from Selector, H1/H3/C4/C5/C9 or other later modeling stages;
- feature-importance rankings or model-selected features from other experiments;
- full-sample moments, retrospective thresholds or future-conditioned labels.

No generic feature sweep, automated feature selection, threshold sweep or alternative feature-pack competition is permitted. The descriptor pack is chosen from Stage 4 provenance and economic interpretability, then frozen before inferential testing.

## 5. Label construction and PIT rules

For each monthly expanding fold:

1. Build descriptor observations only from data available by the canonical decision timestamp.
2. Enforce existing source continuity and exact interval matching. No forward-fill, synthetic observations, zero substitution or bridging of missing rows.
3. Fit all centering, scaling, reference distributions and label thresholds on the training partition only.
4. Apply frozen train transformations and thresholds to OOS observations.
5. Do not use future H5/H20 targets, future returns, OOS profile statistics or OOS quantiles to create or revise labels.
6. If a descriptor vector is incomplete, mark the block label unavailable; do not impute it.
7. Preserve the canonical decision grid and missing positions for later HAC inference.
8. Persist descriptor values, train-fitted parameters, thresholds, local labels, status and provenance for every fold/date.

The precise K=2/K=3 thresholding rule must be frozen after the descriptor audit. It must not be selected by OOS profile quality. Label names are assigned by the descriptor's pre-defined economic ordering, not by inspecting future returns.

## 6. EDA-States baseline estimand

For each target instrument and horizon, the baseline estimates the conditional future cumulative log-return profile using the eight block-level labels.

The primary inferential test is a joint null that all block-label contrasts are zero:
- K=2: up to eight block-label contrasts;
- K=3: up to sixteen block-label contrasts.

The regression includes an intercept and only the pre-registered EDA-States terms. No instrument-specific covariates, interactions or additional controls may be added after seeing results.

The target remains the existing H5/H20 cumulative log return. The unconditional train-fold mean remains the reference. This is conditional association, not causality or a trading signal.

The model is deliberately additive. Cross-block interactions are excluded from this baseline; discovering nonlinear combinations and temporal persistence is part of the later HMM question.

## 7. Walk-forward and inference

Use the existing monthly expanding walk-forward framework:
- train dates strictly precede each OOS month;
- train-only descriptor transformations and label thresholds;
- target-end purge and source-anchor deduplication for train profiles;
- OOS labels generated causally from frozen train parameters;
- original decision-grid positions retained when targets or labels are missing.

Confirmatory inference:
- Newey-West HAC with Bartlett kernel;
- lag H−1: 4 for H5 and 19 for H20;
- joint Wald test of all registered block-label contrasts;
- no iid standard errors for overlapping H5/H20 outcomes;
- no p-value fishing across descriptor variants, windows, thresholds or periods.

Support and stability must be reported by block label, target instrument, horizon and historical period. Existing numerical thresholds should be reused where their definitions apply: train state mass/support, period Kish ESS ≥60, direction consistency, positive-contribution concentration ≤60%, and 2024+ relative MSE degradation ≤5%. Because EDA-States uses hard labels rather than posterior weights, its support calculation and local profile gate require a precise adaptation in the implementation spec; raw counts must not be mislabeled as posterior ESS.

The EDA-States branch-level survival threshold should remain comparable to the registered H6 rule: at least six unique instrument/horizon pairs out of twenty, spanning at least three instruments and both horizons, must pass the complete statistical and stability gate. The owner must approve this adaptation before implementation.

## 8. Registered hypothesis budget

The previous 140-hypothesis family is historical and remains unchanged for the completed M1 evaluation. M1's 80 tests produced zero Holm rejections; M2/M3 placeholders in that historical report are not silently reused as if the redesigned hypotheses had already been registered.

For the redesigned prospective stage, the proposed family is:

| Branch | Hypotheses |
|---|---:|
| EDA-States baseline | 40 |
| HMM-A: PCA representation | 40 |
| HMM-B: EDA-derived continuous representation | 40 |
| M3: continuous-factor challenger | 20 |
| **Prospective family total** | **140** |

Each 40-test branch contains 10 instruments × 2 horizons × 2 fixed state counts (K=2/K=3). M3 retains its existing 20-test allocation. The historical M1 80 tests bring the full H6 research inventory to 220 hypothesis slots.

**No standalone PCA significance tests are added.** PCA is evaluated only as the input representation of HMM-A. No extra test family is created for explained variance, component count, PCA reconstruction or PCA alone.

Apply Holm FWER 5% to the complete prospective 140-hypothesis family, frozen before any EDA-States/HMM OOS results are inspected. The completed historical M1 family is reported separately. A program-wide FWER claim across both historical and prospective families is not made by simply adding the two 5% statements; any such claim requires a separate alpha-allocation/gatekeeping decision.

### Incremental HMM estimand

To prevent HMM from being declared useful merely because it rediscovers effects already captured by EDA-States, each HMM branch's primary joint test is incremental:

- baseline terms: the frozen EDA-States block-label contrasts;
- added terms: K−1 canonical HMM filtered-posterior coordinates;
- tested null: all added HMM posterior coefficients are jointly zero conditional on the EDA-States baseline terms.

Thus HMM-A and HMM-B each receive 40 tests, not 40 standalone tests plus another 40 pairwise-comparison tests. No separate PCA tests or post-hoc pairwise superiority family is added. HMM posterior output remains filtered-only; smoothing is prohibited.

## 9. HMM architecture handoff

After EDA-States is built, checked and frozen, two HMM branches are proposed:

- **HMM-A:** existing M0-derived PCA representation, train-only scaling/PCA, Gaussian HMM.
- **HMM-B:** continuous EDA-derived descriptor space underlying EDA-States labels, with train-only scaling and the same Gaussian HMM family.

Both use the same monthly folds, K=2/K=3, H5/H20, sequence-gap handling, filtered OOS posterior rule, support/stability gates and inference family. No separate PCA validation experiment is run.

The prior M2 PCA-only proposal is superseded as an implementation plan. Its technical choices (sequence splitting, causal filtering, fold alignment and persistence diagnostics) may be retained only after review against this redesigned architecture. The five-seed policy 29–33 and covariance-floor semantics remain unresolved design decisions; this document does not approve them.

No HMM implementation or real-data run is authorized by this proposal.

## 10. Required EDA-States deliverables

1. Read-only EDA provenance audit and bounded descriptor shortlist.
2. Owner-approved descriptor registry with formulas, windows, PIT rules and exclusions.
3. Frozen local-label construction rule for K=2/K=3.
4. Baseline regression/profile specification and exact support/stability adaptation.
5. Prospective 140-hypothesis registry and Holm procedure.
6. Synthetic test plan covering PIT causality, continuity breaks, train-only thresholds, missingness, label ordering, canonical grid preservation, profile purge, HAC indexing and family accounting.
7. Engineering implementation and synthetic tests, one module at a time.
8. Owner-run synthetic test PASS.
9. Only then, explicit owner authorization for real-data WF/OOS execution.

No implementation, test run, real-data fit or OOS evaluation is authorized until the relevant design and descriptor registry are approved.

## 11. Owner decisions requested

1. Approve the EDA-States concept as an eight-block vector of local condition labels, with additive baseline effects and no Cartesian joint-state expansion.
2. Approve the bounded Stage 4 EDA provenance audit and the candidate descriptor families as a shortlist only.
3. Approve the hard cap of two continuous descriptors per block, subject to paired-member divergence preservation.
4. Approve the proposed prospective 140-hypothesis family and the separate reporting of the already completed historical M1 family.
5. Approve the incremental HMM test: HMM posterior terms must add statistically significant information conditional on EDA-States labels.
6. Approve reuse/adaptation of the existing support and stability gates for hard EDA labels.
7. Confirm that HMM implementation remains blocked until EDA-States is implemented, synthetically tested and owner-reported PASS.

**Status:** proposal only. No features have been calculated, no labels generated, no tests run and no HMM code written as part of this proposal.
