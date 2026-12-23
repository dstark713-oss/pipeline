# C9.2 — Comparative Feature Review and Integrated Recommendation

**Date:** 2026-12-23  
**Status:** FROZEN / OWNER APPROVED — 2026-12-23  
**Scope:** NQ FACTOR, NQ RESIDUAL, BTC FACTOR, BTC RESIDUAL; directional targets H5 and H20.  
**Decision boundary:** this document closes the four-version design review. It does not authorize C9.3 implementation, feature freeze, confirmatory OOS, or trading use.

## 1. Executive conclusion

The four proposals agree on a useful high-level distinction: the four component streams should not be forced into one identical feature vector. They disagree mainly on how much complexity the observed EDA can justify and how aggressively to interpret component-specific diagnostics.

The integrated recommendation is a **compact core plus explicitly isolated challengers**:

- use component-specific direction and scale descriptors;
- prefer normalized rolling ratios over raw volatility levels where the intended object is a change in scale;
- distinguish endpoint momentum from path trend, but do not put both into a small vector without an incremental-value test;
- treat NQ FACTOR–RESIDUAL cross-inputs as a hypothesis requiring lagged evidence, not as a consequence of contemporaneous covariance;
- investigate robust BTC RESIDUAL scale and downside asymmetry, but do not label the process jump-dominated from kurtosis and ACF alone;
- treat variance shares as decomposition-composition diagnostics, not as explained variance or R-squared;
- do not convert the count of non-overlapping H20 blocks into a mechanical feature-count rule.

No EDA result establishes sign predictability. Every proposed feature remains a hypothesis.

## 2. Four candidate versions

### Candidate 1 — Research Agent initial proposal

Each stream receives the same four features:
1. last completed component return;
2. cumulative return over 5 prior intervals;
3. cumulative return over 20 prior intervals;
4. realized volatility over 20 prior intervals.

**Strengths:** simple, transparent, low implementation ambiguity, useful as a common baseline and ablation reference. It separates one-step persistence, short/medium endpoint momentum, and recent scale.

**Weaknesses:** it is generic rather than component-aware; it does not represent the observed asymmetry between NQ FACTOR and BTC RESIDUAL; the last return and cumulative windows may be redundant; raw RV20 is scale-dependent and does not distinguish a high-volatility level from a rising volatility regime. It has no explicit path-shape, robust-tail, or cross-component hypothesis.

**Disposition:** retain as a simple baseline/challenger, not as the integrated production candidate.

### Candidate 2 — Independent Qwen proposal

Qwen proposes 16 features across four separate vectors:

| Stream | Qwen proposal |
|---|---|
| NQ FACTOR | standardized drift5; trend60; RV ratio20/120; dispersion of log(RV5) over 60; factor variance share252 |
| NQ RESIDUAL | own drift20; FACTOR drift20; RV ratio20/120; rolling FACTOR–RESIDUAL correlation252 |
| BTC FACTOR | trend60; RV ratio20/120; factor variance share126 |
| BTC RESIDUAL | jump proxy60; BPV ratio20/120; L1 downside share60; BPV-normalized trend60 |

**Strengths:** the most explicit stream-specific design; distinguishes endpoint from path; recognizes the possible role of expanding-beta estimation in RESIDUAL; proposes robust scale descriptors for BTC RESIDUAL; gives a concrete feature budget and horizon discussion; acknowledges that the negative NQ covariance is contemporaneous and does not prove a lagged relation.

**Weaknesses and corrections:**

1. **BPV ratio normalization.** With
   `BPV_k = (π/2) · k/(k−1) · Σ |r_i||r_{i−1}|`,
   the expectation under a stable scale is proportional to the window length. Therefore `BPV20/BPV120` has a baseline near 1/6, not 1. For a relative per-observation scale ratio use:
   `log((BPV20/20) / (BPV120/120))`.
   The same length normalization is required whenever comparing BPV windows of different sizes.

2. **Trend normalization.** The proposed `60 · OLS_slope(S60) / σ̂120` uses a per-interval scale in the denominator while the numerator is a 60-interval path displacement. For a horizon-standardized quantity, use a denominator on the matching horizon scale, e.g. `σ̂120 · sqrt(60)`, or define an alternative path statistic and document its scale. The BTC robust version must likewise state precisely whether its denominator estimates total variation over 120 intervals and why that matches the numerator.

3. **Variance-share semantics.** `Var(FACTOR)/Var(target)` is a component variance share relative to the target variance. Since `Var(Y)=Var(F)+Var(R)+2Cov(F,R)`, it is not automatically an explained-variance share or R²; it may exceed 1. Rename and interpret it as a decomposition-composition descriptor.

4. **Jump-dominated diagnosis is not established.** High kurtosis, negative skew and a comparatively low lag-1 absolute-return ACF motivate a jump-robust challenger. They do not identify a jump process. Regime mixtures, rare extremes, data construction and other heavy-tail mechanisms remain possible.

5. **Finite-sample jump proxy.** `1 − BPV/RV` is not guaranteed to lie in [0,1] in finite samples. Clipping should not silently erase the raw value or estimator diagnostics. Preserve the raw estimate and a flag; any bounded transform must be explicitly specified as a separate feature.

6. **Feature budget.** 428 versus 94 non-overlapping H20 blocks is useful context, not a theorem mapping sample size to exactly 5/4/3/4 features. Dependence, overlapping labels, purging, feature stability and the actual validation design determine effective information.

7. **Contemporaneous versus lagged cross-component relation.** The observed NQ correlation is contemporaneous. It motivates testing a lagged FACTOR input but cannot establish predictive value. The proposed coupling252 feature is descriptive conditioning, not independent evidence that factor drift predicts residual drift.

**Disposition:** strongest and most differentiated candidate. Retain several ideas as challengers, with the corrections above. Do not accept its complete 16-feature vector unchanged.

### Candidate 3 — Scientific/literature-grounded proposal

| Stream | Scientific proposal |
|---|---|
| NQ FACTOR | RV60; RV ratio20/60; volatility-of-volatility60; 60-interval trend slope |
| NQ RESIDUAL | RV20; 20-interval slope; own momentum60 |
| BTC FACTOR | own momentum60; own momentum20; RV60 |
| BTC RESIDUAL | volatility-of-volatility20; RV20; RV ratio20/60; 20-interval slope |

**Strengths:** multi-scale volatility is motivated by HAR-RV literature; volatility-of-volatility has empirical precedent in some settings; momentum has evidence in futures markets; the proposal is explicit that evidence transfer to daily component returns and crypto is uncertain. It also correctly warns that residual momentum in cross-sectional stock portfolios is not automatically transferable to a single time-series residual.

**Weaknesses:** the literature supports candidate families, not these exact windows or these four component mappings. Some evidence is high-frequency or cross-sectional, not daily time-series. Momentum evidence in crypto is mixed. Raw RV levels and raw price-level slopes need careful normalization. Momentum and slope can be redundant. VoV needs a precise definition of its input series and whether it measures dispersion of levels or variation in changes.

**Disposition:** retain the feature families as scientifically motivated candidates, not as validated features. The literature is a prior for hypothesis generation, not a substitute for C9-specific tests.

### Candidate 4 — Owner proposal

| Stream | Owner proposal |
|---|---|
| NQ FACTOR | RV60; volatility ratio20/60; VoV60; 60-interval linear-regression price slope |
| NQ RESIDUAL | RV20; 20-interval linear-regression slope; own momentum60 |
| BTC FACTOR | own momentum60; own momentum20; RV60 |
| BTC RESIDUAL | VoV20; RV20; volatility ratio20/60; 20-interval linear-regression slope |

**Strengths:** compact, interpretable intuition: describe volatility where it dominates and look for direction in the other component. It also recognizes that the four streams have different empirical profiles.

**Weaknesses:** raw RV levels can encode scale rather than scale change; price-level slope is not defined for a component return stream unless a synthetic cumulative path is explicitly constructed; momentum and slope may overlap; VoV is underspecified; BTC RESIDUAL's ordinary RV and VoV may be unduly influenced by extreme observations.

**Disposition:** preserve the economic intuition. Replace ambiguous price-level slopes with explicitly defined component-path statistics, and prefer scale-normalized measures.

## 3. What the EDA supports — and what it does not

The descriptive profile motivating different vectors is:

- NQ FACTOR accounts for 89.20% of target variance under the reported decomposition accounting; NQ RESIDUAL accounts for 27.52%, with a negative covariance contribution.
- BTC RESIDUAL accounts for 92.36% of target variance; BTC FACTOR accounts for 5.14%.
- Lag-1 signed-return ACFs are weak. Lag-1 absolute-return ACFs are positive in all four streams, strongest for BTC FACTOR (+0.342) and NQ RESIDUAL (+0.323).
- BTC RESIDUAL has the largest reported standard deviation (3.6204%), excess kurtosis (17.598), and negative skew (−0.934), but the lowest lag-1 absolute-return ACF (+0.179).
- Implied contemporaneous FACTOR–RESIDUAL correlations are approximately −0.169 for NQ and +0.057 for BTC.

These facts support hypotheses about scale dependence, asymmetry, tail robustness and cross-component structure. They do **not** establish return-sign predictability, jump dominance, causality, or an optimal feature count. Rolling windows overlap; descriptive statistics are not inferential tests.

## 4. Integrated recommendation

This is the Research Agent's own synthesis, not a mechanical union. The recommendation separates a small core from challenger tests. Feature names below are conceptual identifiers; exact code-level API names are not frozen.

### 4.1 NQ FACTOR

**Core candidates**
1. **Short endpoint momentum, 5 intervals:** `MOM5 = Σ(r[t−4:t]) / (σ̂120 · sqrt(5))`. Motivated by the strongest negative signed lag-1 ACF among the streams (−0.081), but this is weak descriptive evidence and must be tested at H5.
2. **Long path trend, 60 intervals:** construct `S_j = Σ r` within the trailing window; fit OLS slope of S against interval index; standardize the 60-interval displacement scale by `σ̂120 · sqrt(60)`. This tests path persistence beyond the endpoint. Compare against simple `MOM60`; do not include both by default.
3. **Scale ratio, 20/60:** `log(RV20/RV60)`, where each RV is the mean squared return over its own window. This captures changing scale rather than the absolute level.

**Challenger only**
- Dispersion of `log(RV5)` over 60 observations. Call it log-RV dispersion, not canonical volatility-of-volatility, until the exact estimator is validated. It overlaps conceptually with the scale ratio and is the first NQ FACTOR feature to remove if redundancy is high.
- Rolling factor variance share252 may be tested as a separate regime descriptor, but must be named `factor_variance_share`, never “explained variance”. It requires synchronized target/component data and may be slow or epoch-proxying. It is not in the core.

**Do not include by default:** raw RV60 as a separate feature when the scale ratio already captures the intended relative change; raw price-level slope.

### 4.2 NQ RESIDUAL

**Core candidates**
1. **Own endpoint momentum, 20 intervals:** standardized by `σ̂120 · sqrt(20)`. This is a control feature, not a claim that the residual has directional memory.
2. **Scale ratio, 20/60:** `log(RV20/RV60)`. The strong absolute-return ACF (+0.323) motivates scale-state information, not a directional forecast.

**Challenger, gated by a prior-only test**
- **Lagged FACTOR momentum20:** standardized using the FACTOR's own trailing scale. Test its incremental value over own residual momentum and scale ratio. The contemporaneous correlation −0.169 is not sufficient justification to include it in the final core.
- **Rolling FACTOR–RESIDUAL coupling252:** descriptive condition for whether the cross-component relation is stable. Use only if it adds information beyond the lagged FACTOR feature and is estimated strictly from observations available at the forecast origin.

**Required interpretation control:** RESIDUAL includes the expanding OLS intercept. Any own-residual drift feature may partly reflect intercept estimation drift. Report sensitivity to the residual's trailing mean/intercept behavior; do not silently demean away the object being studied.

### 4.3 BTC FACTOR

**Core candidates**
1. **Horizon-matched endpoint momentum:** MOM20 for the H5 model and MOM60 for the H20 model, each standardized by its horizon noise scale. Treat these as horizon-specific alternatives, not two automatically coexisting inputs in one small model.
2. **Scale ratio, 20/60:** `log(RV20/RV60)`. The absolute-return ACF (+0.342) motivates scale-state information, but does not imply directional predictability.

**Challenger only**
- 60-interval path trend as an alternative to MOM60, not an automatic addition.
- Factor variance share126 as a decomposition-reliability descriptor. The low full-sample factor variance share (5.14%) and its relative rolling drift motivate inspection, but do not make it a strong directional feature. It must not be described as “how much the model explains”.

**Do not include by default:** raw RV60 alongside a normalized ratio; VoV without evidence that it adds beyond the ratio.

### 4.4 BTC RESIDUAL

**Core candidates**
1. **Jump-robust scale ratio, 20/120:** `log((BPV20/20)/(BPV120/120))`, using the same continuity segment and valid adjacent pairs. BPV is a candidate robust scale estimator at this sampling frequency, not a guaranteed clean separation of jumps and continuous variation.
2. **Long path trend, 60 intervals:** use a cumulative component-return path and normalize by a matching 60-interval robust noise scale. Explicitly account for the RESIDUAL intercept and short effective sample.
3. **Downside L1 share, 60 intervals:** `Σ|r_i| I(r_i<0) / Σ|r_i|`. This is a descriptive asymmetry feature motivated by skew −0.934. It is not a forecast of negative returns.

**Challenger only**
- **Jump proxy60:** compare RV60 with BPV60, preserving the raw value and diagnostics. Do not silently clip to [0,1]. Validate sensitivity to continuity breaks, sparse adjacent pairs and finite-sample behavior before admitting it to the core.
- Compare the L1 downside share with a downside semivariance challenger only if the latter adds information beyond the jump proxy.
- Do not include VoV20 by default; it may largely restate the impact of isolated extremes and is not supported by the observed absolute-return ACF as a persistent scale process.

**Horizon note:** H20 is the better-motivated initial horizon for the long path/asymmetry features. H5 is the least-supported cell in the design. Do not compensate by adding more features. Report the H5 limitation explicitly.

## 5. Comparative decision matrix

| Feature family | Research Agent | Qwen | Scientific | Owner | Integrated decision |
|---|---|---|---|---|---|
| Last return / short momentum | Yes | MOM5 NQ F | — | — | Keep short MOM5 as NQ F H5 candidate; baseline elsewhere |
| Medium/long momentum | MOM5/MOM20 | MOM20/60 trend | MOM60 | MOM20/60 | Horizon-specific; avoid redundant duplicates |
| Path trend | — | Yes | Slope | Slope | Keep as alternative to endpoint momentum; define on cumulative component path |
| Relative scale | RV20 | RV ratios | RV20/60 | Ratios | Keep normalized ratios; RV means must be length-consistent |
| Raw RV level | RV20 | No core | RV20/60 | RV20/60 | Baseline/diagnostic only unless scale level adds incremental value |
| Volatility-of-volatility | — | log-RV dispersion | VoV | VoV | Challenger only; specify level-dispersion vs change-dispersion |
| NQ cross-component channel | — | FACTOR MOM20 + coupling | — | — | Challenger; contemporaneous covariance does not establish lagged prediction |
| Variance composition share | — | Yes | — | — | Challenger diagnostic; never call it R²/explained variance |
| BPV / jump proxy | — | Yes | — | — | BTC RESIDUAL challenger; no jump-dominance claim |
| Downside asymmetry | — | L1 share | — | — | BTC RESIDUAL challenger/core candidate after robustness check |

## 6. Measurement and PIT contract required before implementation

The following are design requirements, not optional implementation polish.

1. **Forecast origin:** at origin t, every feature uses only completed observations available through t. Labels begin after t and cover the explicitly defined future H5/H20 intervals.
2. **Continuity:** rolling windows and adjacent BPV pairs must not bridge missing intervals or continuity-segment breaks. Exact matching rules remain those of C9.1.
3. **Scale definitions:** distinguish `RV_k = mean(r²)` from realized variance `Σr²`. Ratios of means across windows are length-normalized. Do not mix the two silently.
4. **BPV:** state the exact finite-sample correction, adjacent-pair eligibility and missing-pair behavior. Compare BPV per observation, not raw BPV totals, across different window lengths.
5. **Trend:** define the synthetic cumulative component path, OLS time index, intercept handling and horizon-matched normalization. It is not an asset price and is not directly tradable.
6. **Denominator floors:** estimate any floor from the training fold only. No full-sample quantiles, future windows or global winsorization. If the denominator is unsupported, emit missing plus a reason flag rather than an invented stable value.
7. **Transformations:** any clipping, winsorization, centering or scaling parameters are fit on training data only and then applied unchanged to validation/test.
8. **Residual intercept:** preserve the original residual definition. Add sensitivity diagnostics rather than silently removing its mean/intercept component.
9. **Feature redundancy:** measure within-vector redundancy using training-only or strictly expanding diagnostics; do not infer independence from different names or theoretical definitions.
10. **Overlapping labels:** H5/H20 forward labels overlap. Validation must purge at least the overlapping label horizon at split boundaries and apply the agreed embargo. Non-overlapping block counts are descriptive sample-size context, not independent-sample guarantees.
11. **Feature budget:** no hard rule of features-per-block. Start with the compact vectors above; add a challenger only if there is a specific hypothesis and the validation protocol can evaluate its incremental contribution without selection leakage.
12. **No causal/trading interpretation:** feature association or model improvement does not establish causal mechanism, economic value, tradability or a portfolio rule.

## 7. Recommended evaluation sequence

1. Freeze only the **candidate definitions** after owner review; do not freeze empirical winners.
2. Build feature-level diagnostics first: coverage, distribution, tails, within-vector correlation, missingness, continuity behavior, fold stability and PIT audit.
3. Evaluate each feature against the appropriate simple baseline, separately for H5 and H20.
4. Test challenger increments one at a time and in predeclared groups: NQ cross-component channel; BTC RESIDUAL BPV/jump family; log-RV dispersion; variance-share descriptors.
5. Use purged walk-forward evaluation and the already specified C9 inference/multiple-testing discipline. Do not select windows or features using final holdout performance.
6. Report negative results and removed features. A feature that does not survive is a useful result, not a reason to expand the search indefinitely.

## 8. Final recommendation and approval boundary

**Recommended compact core:**

| Stream | Core candidate set | Main horizon emphasis |
|---|---|---|
| NQ FACTOR | MOM5; trend60 (alternative to MOM60); log(RV20/RV60) | MOM5: H5; trend60: H20 |
| NQ RESIDUAL | own MOM20; log(RV20/RV60) | H20; H5 directional evidence weak |
| BTC FACTOR | MOM20 for H5 or MOM60/trend60 for H20; log(RV20/RV60) | horizon-specific |
| BTC RESIDUAL | BPV per-observation ratio20/120; robust trend60; downside L1 share60 | primarily H20 |

The following remain **challengers**, not approved core inputs: NQ FACTOR log-RV dispersion; NQ RESIDUAL lagged FACTOR momentum20 and coupling252; BTC FACTOR factor variance share126 and alternative trend60; BTC RESIDUAL jump proxy60 and downside semivariance.

This is the Research Agent's integrated recommendation for owner review. **Nothing is frozen. C9.3 remains blocked.** Owner approval or requested revisions are required before the feature specification is frozen or implementation begins.


## 9. OWNER FREEZE — 2026-12-23

**Status: FROZEN / OWNER APPROVED.** The owner approved the integrated composition. This section supersedes all earlier "proposed", "candidate", "challenger", "awaiting review" and "not frozen" wording in this document. The four candidate versions remain historical design inputs only.

### Frozen feature matrix

Feature names below are canonical. No feature may be added, removed, substituted, re-windowed, re-normalized, re-ranked or selected again without a new explicit owner decision. No feature search, hyperparameter search, feature ablation campaign or data-driven replacement is authorized.

| Stream | H5 feature vector | H20 feature vector |
|---|---|---|
| NQ FACTOR | MOM5; TREND60; RV_RATIO20_60 | MOM5; TREND60; RV_RATIO20_60 |
| NQ RESIDUAL | MOM20; RV_RATIO20_60 | MOM20; RV_RATIO20_60 |
| BTC FACTOR | MOM20; RV_RATIO20_60 | MOM60; RV_RATIO20_60 |
| BTC RESIDUAL | BPV_RATIO20_120; ROBUST_TREND60; DOWNSIDE_L1_60 | BPV_RATIO20_120; ROBUST_TREND60; DOWNSIDE_L1_60 |

### Canonical measurement definitions

All inputs are the already accepted C9 component return streams, ordered by exact common interval. A rolling feature at origin i uses only completed component observations strictly prior to the first future label interval. No feature may consume a return included in its own forward label.

- `RV_k(i) = mean(r²)` over the latest k eligible, contiguous component returns available at origin i. `RV_RATIO20_60 = log(RV_20/RV_60)`. This is a ratio of per-observation mean squares, not sums of squares.
- `MOM_k(i) = sum(r)` over the latest k eligible, contiguous component returns, divided by `sqrt(RV_120(i) × k)`. Use k=5 for NQ FACTOR, k=20 for NQ RESIDUAL and BTC FACTOR H5, and k=60 for BTC FACTOR H20.
- `TREND60`: form the trailing cumulative component-return path from the latest 60 eligible contiguous returns; fit OLS of cumulative path level on integer time index 0…59; take fitted endpoint displacement `59 × slope`; divide by `sqrt(RV_120 × 60)`. This is a standardized path-trend statistic, not a price slope.
- `BPV_k(i) = (π/2) × k/(k−1) × Σ(|r_j| × |r_{j−1}|)` over valid adjacent pairs inside the latest k eligible contiguous BTC RESIDUAL returns. `BPV_RATIO20_120 = log((BPV_20/20)/(BPV_120/120))`. The two windows must use the same uninterrupted continuity segment; no pair crosses a gap.
- `ROBUST_TREND60`: same cumulative-path OLS construction as TREND60, but normalize the 60-interval endpoint displacement by `sqrt((BPV_120/120) × 60)`. Use BTC RESIDUAL only.
- `DOWNSIDE_L1_60 = Σ(|r_j| × I(r_j<0))/Σ|r_j|` over the latest 60 eligible contiguous BTC RESIDUAL returns. A zero denominator yields missing with an explicit reason, never zero-imputation.

### Continuity, warm-up and failure behavior

- "Contiguous" means adjacent rows in the canonical C9 common-interval sequence with no missing/invalid component row, non-OK decomposition or explicit continuity break. A BTC-only interval excluded upstream because it has no exact common-factor match (notably a weekend-only interval) is not a missing row in this sequence and does not reset feature history. Calendar distance between retained common intervals is not by itself a continuity break. Never bridge an invalid row present in the canonical sequence; do not silently shorten a window.
- A feature is missing until its full declared lookback and denominator history are available. No imputation, forward fill, clipping, winsorization or fallback estimator.
- Non-finite values, zero/unsupported scale denominators, insufficient BPV adjacent pairs, or continuity breaks produce missing feature values and explicit reason codes.
- Rolling statistics are computed once from past data and reused across H5/H20 wherever the frozen definitions coincide.
- No feature transformations are fit globally. Any model preprocessing belongs to the later train-only model stage and does not alter these frozen feature definitions.
- Preserve the original FACTOR/RESIDUAL component values, including the expanding OLS intercept in RESIDUAL.

### Approval boundary

C9.2 is CLOSED. The feature composition and formulas above are FROZEN. C9.3 is authorized to implement only these features, construct H5/H20 labels, and report support/coverage and PIT diagnostics. C9.3 may fix implementation defects to match this specification, but may not alter the feature set or definitions. C9.4 confirmatory OOS remains separately gated and is not authorized by this freeze.
