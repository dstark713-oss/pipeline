# H6 — Shared Cross-Market State Space: Independent Design Proposal

**Author:** ChatGPT Research Agent  
**Date:** 2026-12-19  
**Status:** PROPOSED / NOT OWNER-APPROVED / NO IMPLEMENTATION AUTHORIZED  
**Scope:** Conceptual and model architecture only. No tests, experiment thresholds, statistical test family, or runtime protocol are frozen here.

## 1. Research question

Can a common, point-in-time representation of the state of the ten research instruments and the surrounding macro environment provide useful information about an instrument's future behavior that is not already contained in its own recent history?

The intended H6 output is not a buy/sell signal and not a universal market label. It is a compact state description with:
- common coordinates that allow observations from different instruments and dates to be compared;
- instrument identity and instrument-specific state retained explicitly;
- an instrument- and horizon-specific conditional response to that state;
- an uncertainty / novelty / data-availability description.

The central hypothesis is **shared representation, heterogeneous response**. It is not assumed that instruments share the same return distribution, volatility scale, trading calendar, economic mechanism, or response coefficients.

## 2. My central design choice

I would not define H6 as merely converting each asset's own features into historical percentiles and then applying one pooled Logistic Regression. That is a useful baseline, but it does not really test whether a shared cross-market state exists: it mostly creates ten separate historical coordinate systems and places their ranks side by side.

Instead, I propose a two-part representation:

1. **Observable common state:** a small, interpretable vector of cross-market conditions calculated from the contemporaneous information set. It includes breadth, dispersion, common volatility, common correlation and macro-context coordinates.
2. **Latent common state:** a low-dimensional factor representation extracted from a deliberately compact panel of standardized market features, with loadings estimated on the training history only.

The observable coordinates make the state explainable. The latent coordinates allow shared co-movement patterns to emerge without predefining every possible relationship. Neither is allowed to erase the original instrument-level features.

The model receives three distinct inputs:
- (G_t): common/global state at decision time;
- (A_{i,t}): the target instrument's own state;
- (I_i): instrument identity and data-quality metadata.

The response model estimates (P(Y_{i,t,H}=1 mid G_t,A_{i,t},I_i)), with common parameters plus controlled instrument-specific deviations.

## 3. Research universe and timing

### 3.1 Tradable research instruments

Use the existing ten-instrument panel:
- IMOEX
- RGBI
- CNY/RUB
- S&P 500
- Nasdaq 100
- BTC
- ETH
- Brent
- Gold
- Copper

### 3.2 Context markers

The five existing markers may contribute to the global state, but they are context variables, not extra target instruments:
- VIX
- DXY
- US10Y
- US5Y
- US13W

CNYRUBF and IMOEXF remain volume-only proxies. They are not price-return series. I would exclude them from the first H6 representation rather than let two special volume fields silently change the meaning of the common state.

### 3.3 Point-in-time convention

Retain the established decision-time approximation of 00:05 UTC on date D. Every input must be available strictly before D. The state builder must preserve:
- source observation timestamp;
- age of the latest observation at decision time;
- whether the source is fresh, stale, unavailable or invalid;
- continuity segment and missingness.

No synthetic bars, forward-filled prices, zero-return imputation or future-informed alignment. A market that has not closed must not be represented as if its latest observation were contemporaneous with a market that has closed. Asynchronous availability is a feature of the information set, not a nuisance to be hidden.

The existing vendor-continuous caveat for Brent, Gold and Copper remains. H6 cannot upgrade those series into verified same-contract futures returns.

## 4. Target: one narrow first use case

A representation cannot be evaluated in a vacuum. For the first H6 research question I would use one target already defined and studied in H3-A:

For instrument (i), decision date (t), and horizon (H in {5,20}), let (RV^{future}_{i,t,H}) be the sum of squared usable future daily log returns over the next H observations, and (RV^{past}_{i,t,H}) the comparable preceding H-observation realized variance.

`Y=1` when (RV^{future}_{i,t,H} > RV^{past}_{i,t,H}); otherwise `Y=0`. Equality belongs to class 0. H5 and H20 are separate targets. Use the existing H3-A target construction and continuity rules rather than inventing a subtly different label.

Why this target:
- H3-A is an existing SURVIVED classification specification, so it provides a real benchmark rather than a made-up benchmark.
- It asks whether the market is entering a volatility-expansion phase, a state-sensitive problem.
- It does not conflate state recognition with return direction or portfolio PnL.
- It allows a direct test of whether cross-market context adds to own-history information.

This is deliberately narrower than the eventual H6 ambition. A successful H6 volatility-state representation would not automatically prove usefulness for return, tail-risk or portfolio-allocation tasks. Those would require separate target-specific validation after the representation itself is understood.

## 5. Feature architecture

Features are grouped by economic/statistical meaning. The initial candidate set is intentionally small. All features are computed PIT and transformed inside each training fold only.

### 5.1 Instrument-local state (A_{i,t})

Retain a compact own-history vector so the common representation is not rewarded merely for rediscovering the target asset's own volatility.

**Volatility level and term structure**
- `log_rv_5`
- `log_rv_20`
- `log_rv_63`
- `log_rv_5 - log_rv_20`
- `log_rv_20 - log_rv_63`

**Shock and downside**
- `abs_return_1`
- `squared_return_1`
- latest negative return standardized by a strictly trailing volatility estimate;
- downside share of RV20, where the existing H3/C4 definition is available and consistent.

**Trend / persistence descriptors**
- cumulative own return over 5, 20 and 60 usable observations;
- sign persistence over a short trailing window, defined as the fraction of returns sharing the sign of the trailing cumulative return.

The trend features are state descriptors, not technical indicators and not directional trading rules. Do not add RSI, MACD, moving-average crossovers or discretionary technical-analysis features.

### 5.2 Observable common state (G^{obs}_t)

The global state must describe the cross-section, not merely concatenate ten separate feature rows. I propose the following small set.

**A. Cross-sectional return breadth**
- fraction of available tradable instruments with positive trailing 5-observation return;
- same for 20 observations;
- median cross-sectional return for 5 and 20 observations.

**B. Cross-sectional dispersion**
- robust cross-sectional dispersion of standardized 5- and 20-observation returns;
- dispersion of own-instrument volatility-state scores.

**C. Common volatility climate**
- median and upper-quartile of instrument-local standardized log RV20;
- share of instruments whose RV20 is above their own trailing reference level;
- median short-vs-medium volatility acceleration (RV5/RV20).

**D. Dependence / co-movement**
- median pairwise 20-observation return correlation across available tradable instruments;
- upper-quartile pairwise correlation;
- dispersion of pairwise correlations.

Do not expose all 45 pairwise correlations as independent features in the first version. Three robust summaries are sufficient to represent broad co-movement without creating a high-dimensional pair search.

**E. Macro context**
- VIX level and 5/20-observation change;
- DXY 5/20-observation change;
- US10Y and US5Y changes, plus the 10Y–5Y slope and its change;
- US13W change.

These are context coordinates. Their inclusion is not a claim of causal transmission. Stage 2's killed transmission hypotheses remain killed under their tested specifications; H6 asks whether a compact common state helps condition target behavior, not whether one marker causes another market's return.

### 5.3 Latent common state (G^{latent}_t)

Build a low-dimensional factor representation from a fixed, interpretable panel of standardized inputs:
- instrument-local standardized returns at 1/5/20 observations;
- standardized log RV5/RV20/RV63 and volatility acceleration;
- selected macro-marker changes and levels.

Candidate methods:
1. **PCA** as the transparent linear factor baseline. Fit the scaler and PCA loadings on training data only. Freeze component count before the evaluation design is approved; do not choose it by looking at OOS performance.
2. **Dynamic Factor Model (DFM)** as a time-dependent alternative if the panel's common components have meaningful persistence and missingness can be handled without hidden imputation. This is a more complex challenger, not the default.
3. **Sparse PCA** is not in the initial candidate set. It adds another tuning layer and should only be considered if plain PCA produces uninterpretable/diffuse loadings.

The latent state is not a cluster label. No claim is made that the market has a fixed number of discrete regimes. A continuous state representation is the default.

### 5.4 Scaling and cross-instrument comparability

Use two distinct scaling concepts and retain both meanings:
- **Within-instrument historical normalization:** train-only robust z-score or empirical-CDF rank for asset-local quantities. This answers “how unusual is this observation for this instrument?”
- **Cross-sectional normalization:** standardize comparable return/volatility quantities across the available instruments at the same decision date. This answers “how does this instrument compare with the current cross-section?”

Do not use a historical percentile alone as the universal coordinate. It can make an extreme 1% move in a low-volatility bond and a 1% move in BTC look identical even when their absolute risk is radically different. Retain the raw/log scale or a pooled robust scale alongside relative rank wherever the feature's units are comparable.

All fitted medians, scales, clipping bounds, empirical CDFs, PCA loadings and missingness rules are train-fold-only. Apply them unchanged to the next OOS block. Out-of-range values are clipped only by a predeclared training-derived bound and accompanied by an out-of-support flag.

### 5.5 Missingness and asynchronous markets

No global row should be silently discarded just because one market is closed. For each coordinate:
- calculate aggregates from instruments actually available at D;
- retain count and composition/coverage of the cross-section;
- require a minimum available breadth before publishing an aggregate;
- emit unavailable status rather than inventing a value when support is inadequate.

The model must receive cross-sectional coverage and freshness summaries. It must not infer that a stale quote is a fresh neutral observation. Crypto weekend data remains available; non-crypto markets retain their own calendars.

## 6. Model stack

I propose a staged model family, with one primary architecture and challengers that isolate different questions. This is a design pool, not permission to implement all models or to tune a model tournament.

### M0 — Existing H3-A pooled Logistic Regression (reference)

Reuse the committed H3-A implementation and exact target. It uses own-history features, instrument one-hot encoding, train-only standardization and pooled L2 Logistic Regression. This is the reference that H6 must add to, not a baseline to replace because a new representation looks sophisticated.

### M1 — Observable Shared-State Logistic Regression (minimum H6 model)

Input:
- (A_{i,t}): own-history features;
- (G^{obs}_t): observable common state;
- instrument identity.

Model:
- pooled L2 Logistic Regression per horizon;
- shared numerical coefficients;
- instrument-specific intercepts;
- no interactions in the first formulation.

Purpose: establish whether simple, interpretable shared-state coordinates add information before any latent representation is introduced.

### M2 — Partially Pooled State-Response Logistic Model (my primary candidate)

Input:
- (A_{i,t});
- (G^{obs}_t);
- (G^{latent}_t);
- instrument identity.

Conceptual logit:
[
operatorname{logit}(p_{i,t,H}) =
alpha_i + eta^	op A_{i,t} + gamma^	op G_t
+ delta_i^	op G_t
]

Here (gamma) captures the average common-state response, while (delta_i) captures controlled instrument-specific deviations. Regularization shrinks (delta_i) toward zero. This shares information where the panel supports it without assuming identical reactions.

Implementation candidate: a generalized linear model with shared coefficients and ridge-regularized instrument-by-state interactions, or an equivalent hierarchical logistic model. The first implementation should prefer the simpler regularized formulation if it can represent the intended partial pooling transparently.

This is my preferred H6 architecture because it directly expresses the research hypothesis: common state coordinates, heterogeneous instrument responses.

### M3 — PCA-State + Asset-Specific Linear Heads

Fit PCA on the standardized cross-market panel using training data only. Feed the resulting factor scores plus own-history features to:
- one pooled linear/logistic head with asset intercepts; or
- regularized asset-specific heads if the sample supports them.

Purpose: test whether a compact latent linear state adds information beyond observable summaries. PCA is a representation challenger, not an automatic upgrade.

### M4 — Dynamic Factor Model + Linear Response

Estimate persistent latent common factors from the panel, then use the filtered factor state in the same response model as M2.

Purpose: distinguish a time-persistent latent state from a static cross-sectional factor snapshot. This is a later challenger because state filtering, asynchronous observations and missingness increase implementation risk.

### M5 — Nonlinear shared-state challenger

Candidate: shallow histogram gradient boosting on the fixed observable/latent coordinates, with instrument identity and limited instrument-by-state interactions. Depth and leaf-size constraints must be conservative.

Purpose: detect simple nonlinear boundaries or interactions that linear partial pooling misses. This is not the first model to implement and not an excuse for feature expansion. No neural network, LSTM, Transformer, reinforcement learning or broad AutoML search in this design.

### M6 — Historical analogue / state-neighbour model (exploratory)

Represent each historical date in the same training-fitted state space. For a current state, retrieve nearby historical states and estimate the instrument-specific target frequency/response from those analogues, with temporal dependence and effective sample size made explicit.

Purpose: answer whether “similar states have similar outcomes” is empirically meaningful. This is conceptually aligned with H6 but statistically fragile in sparse/high-dimensional spaces. Keep it as an exploratory branch, not part of the initial implementation.

## 7. What H6 must prove

H6 should not be declared successful merely because a PCA plot looks structured, clusters look plausible, or the model predicts one instrument well.

The claim to establish is:

> A shared state representation adds stable, decision-time information to instrument-local history for predicting a defined future state, while retaining instrument-specific responses and adequate coverage.

The first use case is volatility expansion H5/H20. Later use cases (return distribution, tail risk, relative strength, portfolio context) are separate downstream tasks and must not be smuggled into this first target.

A model may be useful only for a subset of instruments or horizons. Such a result must be described as conditional scope, not as a universal shared state. Conversely, an average improvement cannot hide a materially degraded instrument.

## 8. Proposed output contract

At each decision date, publish:

**Common state**
- observable common coordinates and their definitions;
- latent factor scores, if the selected representation supports them;
- factor/coordinate version and training cutoff;
- cross-sectional coverage, freshness and support flags.

**Instrument-conditioned state**
- instrument ID and horizon;
- own-state vector;
- model-estimated probability of volatility expansion;
- uncertainty / out-of-support / abstention status;
- model version and provenance.

**Interpretability**
- observable coordinate values;
- PCA/DFM loadings or factor contributions where applicable;
- instrument-specific response deviations from the pooled response;
- explicit warning when the current state is outside the training support.

The H6 output is contextual state information. It must not be translated directly into portfolio weights or an alpha vote.

## 9. Boundaries and exclusions

Not included in this proposal:
- C4 VaR/ES outputs as H6 predictors;
- C9 factor/residual outputs;
- H1 RS outputs;
- strategy PnL, Sharpe, portfolio sizing or execution optimization;
- cross-market causal claims;
- discrete regime labels as a required output;
- pairwise feature fishing across all instruments;
- broad technical indicator libraries;
- deep learning / Transformer / LSTM / RL;
- automatic Selector promotion.

C4's updated owner decision is relevant context: EWMA-Gaussian is the sole retained C4 VaR candidate; POT-GPD is KILLED for admission because its matched VaR comparison does not establish incremental improvement over EWMA. This is separate from H6 and does not imply EWMA alone is the only possible volatility-state input.

## 10. Design risks I would resolve before implementation

1. **What exactly is “common”?** Cross-sectional summaries and latent factors can be dominated by US equity/crypto calendars or by duplicated S&P500/Nasdaq information. Instrument weighting and market-family weighting must be explicit.
2. **Duplicate exposure:** S&P500 and Nasdaq100 are correlated; BTC and ETH are correlated. Naive cross-sectional averages overweight those families. Candidate solution: calculate family-level summaries first (equities, crypto, rates/FX, commodities) and then combine families with equal or predeclared weights. Do not tune weights on OOS targets.
3. **Asynchronous observation:** stale observations can create artificial low volatility or fake correlation. Freshness-aware state construction is mandatory.
4. **Survivorship of the panel:** instrument history lengths differ. The common state must expose its composition and not let the longest-history assets define every date.
5. **Relative vs absolute risk:** percentile normalization improves comparability but erases absolute scale. Preserve both where meaningful.
6. **Latent-factor instability:** PCA loadings may rotate across folds. Factor signs/order are not inherently identified. Track loading stability and align factors only using training data; do not interpret a factor label as a permanent economic regime.
7. **Overlapping targets:** H5/H20 outcomes overlap in time. Any future inference must respect this dependence.
8. **Model complexity vs sample size:** partial pooling is preferred over ten unrelated models or a large neural network.
9. **Representation leakage:** all transformations, factor extraction, feature selection and model selection must be trained within the historical training window.

## 11. Recommended implementation order (not yet authorized)

1. Build the PIT feature/state panel and explicit availability metadata.
2. Reproduce the existing H3-A reference on the same eligible dates.
3. Implement M1 observable shared-state Logistic Regression.
4. Implement M2 partially pooled state-response Logistic Regression.
5. Only if M1/M2 justify it, add M3 PCA state. M4–M6 remain later challengers.
6. Produce a frozen design and compute estimate before any OOS execution.

No tests are specified in this document. The test matrix, inferential families, minimum support, survival/kill thresholds, robustness checks and runtime budget are intentionally deferred until the competing designs (ChatGPT, Qwen and user) are compiled into one final owner-reviewed design.

## 12. Current recommendation

My preferred H6 core is **M2: partially pooled, instrument-conditioned response over an interpretable observable state plus a low-dimensional latent factor state**, with M0 H3-A and M1 as necessary reference layers.

I would not start with the latent factor model alone. If observable state coordinates do not add value, PCA should not be allowed to manufacture a win by changing the representation and model simultaneously. The first question is whether common context helps; the second is whether latent compression adds further value.

**Decision requested later:** owner review after comparison with Qwen's independent design and the user's own proposal. Until then this is a proposal only.
