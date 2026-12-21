# H6 — EDA-States design proposal

**Date:** 2026-12-22  
**Status:** OWNER-APPROVED DESIGN — IMPLEMENTATION ARCHITECTURE PENDING  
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


## 12. Concrete EDA-States specification — proposed replacement for open design placeholders

This section makes the proposal operational. It supersedes the open-ended descriptor shortlist and the eight-block label construction in Sections 4–6. It is still a design proposal requiring owner approval; it does not authorize implementation.

### 12.1 State unit: ten instrument-local states, grouped into eight reporting blocks

Use **ten instrument-local state memberships**, one for each H6 target instrument. The eight market blocks remain the reporting taxonomy:

- US Equities: S&P 500 and Nasdaq 100, with two distinct local state memberships.
- IMOEX: one local state membership.
- Crypto: BTC and ETH, with two distinct local state memberships.
- CNY/RUB: one local state membership.
- RGBI: one local state membership.
- Brent: one local state membership.
- Gold: one local state membership.
- Copper: one local state membership.

Do not average S&P 500 with Nasdaq 100 or BTC with ETH before state construction. Separate memberships preserve internal divergence and allow one member's condition to explain another member's conditional outcome. No Cartesian joint-state ID is created.

### 12.2 Frozen descriptor dictionary: two descriptors per instrument

The same two descriptors are calculated independently for each of the ten instruments. This is intentional: it avoids instrument-specific feature shopping while allowing the train-only rank transforms to accommodate different scales and histories.

**Descriptor A — tail scale**
`tail_scale_63 = Q_{0.90}(|r|)` over the 63 most recent eligible, contiguous return observations strictly available before the decision timestamp.

Interpretation: scale of a typical large absolute move, less dominated by a single maximum than sample variance. Stage 4 found heavy tails across the asset universe; excess kurtosis was particularly large for RGBI, CNY/RUB, IMOEX, Brent, BTC, ETH, Gold and Copper. The descriptor is unsigned by design.

**Descriptor B — absolute-return persistence**
`abs_return_persistence_126 = mean(ACF_1(|r|), ..., ACF_5(|r|))` calculated over the 126 most recent eligible, contiguous returns strictly available before the decision timestamp.

Interpretation: whether large/small absolute moves tend to cluster rather than arrive independently. Stage 4 directly documented strong absolute- and squared-return dependence, including high short-lag absolute-return ACF for IMOEX, RGBI, CNY/RUB, S&P 500 and Nasdaq 100. This descriptor extends the same fixed diagnostic to all ten H6 assets; weak or unstable values remain data, not a reason to hand-select a replacement feature.

Both descriptors are computed on the original instrument return series, not block averages. No signed momentum, future return, target statistic, macro marker, volume proxy or M1-B feature is used.

### 12.3 Per-instrument descriptor registry

| H6 instrument | Descriptor 1 | Descriptor 2 | Stage 4 rationale |
|---|---|---|---|
| IMOEX | `tail_scale_63` | `abs_return_persistence_126` | Large temporal volatility change (first/second-half SD ratio 2.00), strong absolute-return dependence and heavy tails. |
| RGBI | Same | Same | Strong absolute-return dependence; extreme negative skew and excess kurtosis, making tail-scale characterization essential. |
| CNY/RUB TOM | Same | Same | Strong absolute-return dependence; positive skew and heavy tails, so absolute tail scale avoids assuming downside-only risk. |
| S&P 500 | Same | Same | Strong absolute/squared-return dependence; EDA also found a large high-|A| versus low-|A| change in its relationship with Nasdaq 100 and VIX. VIX remains excluded from H6 state inputs. |
| Nasdaq 100 | Same | Same | Strong absolute-return dependence and pronounced conditional dependence contrast with S&P 500; retain its state separately from S&P 500. |
| BTC | Same | Same | Heavy tails, material temporal volatility variation and a large conditional dependence contrast with ETH; retain a separate BTC state. |
| ETH | Same | Same | Heavy tails, larger first/second-half volatility shift than BTC in the EDA summary, and pronounced conditional dependence contrast with BTC. |
| Brent | Same | Same | Heavy tails and time-varying volatility; preserve VENDOR_CONTINUOUS_ASSUMPTION. |
| Gold | Same | Same | Heavy-tailed return distribution and time-varying volatility; DXY/US-rate relations remain descriptive context only. |
| Copper | Same | Same | Heavy tails and conditional cross-asset dependence variation; preserve VENDOR_CONTINUOUS_ASSUMPTION. |

The rationale column explains why the common descriptors are relevant; it does not create per-instrument feature variants or different windows. No descriptor is dropped or replaced because its observed OOS performance is weak.

### 12.4 Point-in-time and missing-data contract

For every decision timestamp and instrument:

- Use the latest 63/126 return observations whose source intervals end strictly before the decision timestamp.
- Every observation in a rolling window must belong to the same approved continuity segment; no bridging across gaps.
- `tail_scale_63` requires all 63 eligible returns.
- `abs_return_persistence_126` requires all 126 eligible returns and at least 100 valid lag pairs for every lag 1–5; otherwise the descriptor is unavailable.
- Do not forward-fill, impute, winsorize or replace a missing descriptor with zero.
- If either descriptor is unavailable, that instrument's state membership is unavailable for that date. Other instruments' memberships remain available.
- Preserve the original canonical decision grid and missing positions for later HAC inference.
- The current decision-panel timestamp and source-anchor rules remain authoritative.

### 12.5 Train-only normalization and composite condition score

Within each monthly expanding fold, fit an empirical CDF separately for each descriptor and instrument using training observations only. Transform each descriptor to its train-referenced percentile:

- `u_tail`: train ECDF percentile of `tail_scale_63`;
- `u_persistence`: train ECDF percentile of `abs_return_persistence_126`.

Define one fixed, equal-weight condition score:

`risk_condition_score = 0.5 * u_tail + 0.5 * u_persistence`.

Equal weights are chosen ex ante to avoid tuning. This score represents a joint condition of large-move scale and volatility clustering; it is not a forecast and not a causal risk measure. OOS values use the frozen train ECDFs. Values beyond the training range saturate at the empirical CDF boundary; retain separate descriptor-range diagnostics.

### 12.6 State count and soft membership

Run exactly two fixed state-count configurations for every instrument:

- **K=2:** lower-pressure / higher-pressure.
- **K=3:** low-pressure / intermediate / high-pressure.

No instrument-specific K selection. No additional state counts.

Use **soft membership weights as the primary representation**, not hard-coded binary labels. These are deterministic fuzzy memberships derived from the train-only empirical percentile of `risk_condition_score`; they are not Bayesian posterior probabilities and do not imply a latent probabilistic model.

Let `u` be the train-ECDF percentile of the composite score, clipped to [0,1] only at the empirical support boundaries.

For K=2:
- `w_low = 1-u`
- `w_high = u`

For K=3:
- `w_low = max(1-2u, 0)`
- `w_mid = 1 - abs(2u-1)`
- `w_high = max(2u-1, 0)`

Weights are non-negative and sum to one. They change continuously with the score; there is no optimized threshold or arbitrary confidence cutoff. A hard label may be emitted as `argmax(w)` for plots and readable reports only. Hard labels do not enter the primary regression or create a separate test family.

This design gives an interpretable 0–1 degree of membership while avoiding a claim that the score is a calibrated probability of a true state.

### 12.7 Baseline statistical model and exact 40-test accounting

For each target instrument (10), horizon (H5/H20) and fixed K (2/3), estimate one OOS conditional model using all ten source-instrument membership vectors.

- K=2 contributes one membership coordinate per source instrument: 10 state coordinates.
- K=3 contributes two non-reference membership coordinates per source instrument: 20 state coordinates.
- Include an intercept and the fold-specific unconditional training reference, consistent with the existing H6 target/purge contract.
- No cross-instrument interactions, pairwise products, feature selection or extra controls.
- Preserve the canonical decision-grid positions even when any target or source membership is unavailable.

The confirmatory null for each target × horizon × K cell is that all 10 (K=2) or 20 (K=3) source-state membership coefficients are jointly zero. Use the existing Newey-West/Bartlett HAC convention with lag H−1 (4 for H5, 19 for H20).

This yields exactly 10 instruments × 2 horizons × 2 K values = **40 EDA-States hypotheses**. The hypothesis is a joint test of the ten-instrument condition configuration; it is not ten separate tests per source instrument.

### 12.8 Support and stability for fuzzy memberships

For each source instrument, K state and OOS period, compute Kish ESS from the OOS membership weights on dates with the relevant realized target available:

`ESS_k = (sum(w_k))^2 / sum(w_k^2)`.

ESS ≥60 passes; exact 60 passes. Do not substitute raw observation count for ESS.

For target profiles, use the same OOS date mask for the EDA-States model and unconditional reference. Preserve the existing requirements for period coverage, direction consistency, positive-contribution concentration and 2024+ relative MSE degradation. Their implementation must report source-instrument/state-level diagnostics and an explicit aggregate target-cell gate; no state can be silently dropped because it is inconvenient.

The existing six-of-twenty branch survival threshold, three-instrument minimum and both-horizons requirement remain proposed for EDA-States. The exact aggregation of the ten source-state diagnostics into a target-cell local pass must be frozen before implementation and is an owner-approval item.

### 12.9 HMM-B handoff

HMM-B receives the same 20 continuous EDA descriptors (`tail_scale_63` and `abs_return_persistence_126` for each of ten instruments), with train-only scaling. It does not receive EDA-States membership weights as input; those are reserved for the baseline and for the incremental HMM inference control.

HMM-A retains the existing M0-derived PCA representation. Both HMM branches use the same folds, K=2/K=3, H5/H20 and filtered OOS posterior rule.

For each HMM hypothesis, the confirmatory test adds K−1 HMM posterior coordinates to the frozen EDA-States baseline regression and jointly tests the added HMM coefficients. This tests incremental information beyond the EDA baseline.

### 12.10 Required synthetic tests before any real-data run

At minimum:
1. Exact trailing-window boundaries and strict source-anchor-before-decision behavior.
2. No rolling calculation bridges continuity segments or missing observations.
3. q90 and ACF descriptors match hand-calculated fixtures.
4. ACF lag-pair minimum support is enforced.
5. Train ECDF and composite-score parameters never use OOS rows.
6. OOS values outside train support are handled deterministically and range diagnostics are retained.
7. K=2 and K=3 fuzzy memberships are bounded, sum to one and are monotone in the risk score.
8. Hard display labels equal membership argmax but are excluded from primary inference inputs.
9. Missing one instrument does not shift other instrument columns or compress the canonical grid.
10. Kish ESS is computed from soft OOS weights; exact ESS=60 passes.
11. Target-end purge and source-anchor deduplication remain intact.
12. HAC tests retain original decision-grid gaps and use fixed H−1 lags.
13. Exactly 40 EDA-States hypotheses are emitted; no descriptor/threshold variants are generated.
14. HMM incremental design matrix includes baseline membership terms and only then the HMM posterior coordinates.

### 12.11 Owner approval still required

The owner must explicitly approve:
1. Ten instrument-local states grouped into eight reporting blocks, rather than eight aggregated block labels.
2. The fixed two-descriptor dictionary and exact windows (q90 |r| over 63; mean ACF(|r|) lags 1–5 over 126).
3. Equal-weight train-percentile composite condition score.
4. K=2/K=3 fuzzy membership formulas as the primary representation; hard labels are report-only.
5. The 40-test joint baseline specification and ten-instrument additive condition vector.
6. The fuzzy-membership Kish ESS and target-cell stability aggregation rule.
7. HMM-B's use of the same 20 continuous descriptors and the incremental HMM test.

No feature values have been calculated and no labels, tests, model fits or OOS results have been generated by this proposal.


## 13. Owner approval — 2026-12-22

The owner approved the concrete EDA-States design in Section 12, including the following fixed decisions:

- Ten instrument-local state memberships, reported through the eight existing market blocks. S&P 500/Nasdaq 100 and BTC/ETH remain separate.
- Exactly two descriptors per instrument: `tail_scale_63 = Q90(|r|)` over 63 eligible contiguous returns, and `abs_return_persistence_126 = mean(ACF_1..ACF_5(|r|))` over 126 eligible contiguous returns.
- The descriptor definitions and windows are frozen. No horizon/window sweep, feature substitution, or feature shopping is permitted.
- Train-only descriptor ECDF transforms and the fixed equal-weight composite score are accepted.
- K=2 (low/high pressure) and K=3 (low/intermediate/high pressure) are the only configurations.
- Soft membership weights are the primary representation; hard argmax labels are report/plot-only.
- The 40-test EDA-States joint baseline, ten-instrument additive source-membership vector, and HMM-B continuous 20-descriptor handoff are approved.
- HMM-A/HMM-B must test incremental information conditional on the frozen EDA-States baseline.

### Support/stability aggregation rule

All ten source-instrument membership vectors remain in every target-cell design; no source instrument or state may be silently dropped. For a target × horizon × K cell, the aggregate support gate passes only when every source-instrument membership state used by that configuration meets the period ESS requirement in at least three of the four registered historical periods. Each individual source-state ESS is calculated from OOS soft membership weights on dates with the relevant realized target, with ESS ≥60 passing. The remaining direction, contribution-concentration and 2024+ degradation gates apply at the target-cell level as already specified. A failed source-state support requirement fails the aggregate target-cell support gate; it does not trigger feature removal or model refitting.

This is a deliberately strict complete-input rule: the inferential model is specified to use all ten instruments, so its support gate must not quietly change the input vector after results are seen.

### Scope and authorization boundary

Approval covers the research design only. It does **not** authorize implementation, synthetic test execution, real-data fitting, walk-forward or OOS runs. The next deliverable is a code architecture proposal for owner review. Implementation begins only after that architecture is separately approved.

The ML Selector is **not** recorded as an existing or completed component of this H6 workflow. Selector integration is a future downstream use case, not an assumption of the EDA-States design or a current dependency. Existing LogReg/EWMA outputs may be considered later as candidate context only after their actual interfaces and integration status are verified; no completed Selector is presumed.
