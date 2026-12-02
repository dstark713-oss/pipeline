# Model Research — Assistant Proposal V1

**Status:** user-approved as the assistant's independent brainstorming version; not the final architecture and not an implementation specification.  
**Date:** 2026-12-03  
**Repository:** `dstark713-oss/pipeline`, branch `main`

## 1. Purpose and decision boundary

This document preserves the assistant's first independent proposal for the model-research phase. It is one of three deliberately independent inputs:

1. Assistant proposal — this document.
2. Claude proposal — to be generated from the separate prompt, without seeing this architecture.
3. User proposal — independently formed by the user.

Only after all three exist will they be compared, criticized, decomposed and either consolidated into a new architecture or retained with explicit priorities. This document must not be treated as the default foundation merely because it was written first.

The objective is not to train a model for its own sake. The objective is to determine whether historical information can support useful, reproducible decisions about (a) relative opportunity across instruments and (b) risk/exposure. Capital allocation is a downstream decision layer, not an initial prediction target.

## 2. Research evidence available at the transition

### DM-001 — relative-return persistence

- Preliminary in-sample cross-sectional statistical support exists, concentrated in longer formation windows.
- Seven of twelve predeclared full-sample combinations passed the joint statistical gate; evidence is strongest around the 240-session formation window.
- DM-001 remains paused. It is not a validated out-of-sample predictor, alpha, causal mechanism or demonstrated economic edge.
- Treat its candidate features as research inputs, not accepted model features.

### RC-001 — volatility state

**Part 1:**
- All nine past-RV/future-RV combinations (past windows 20/60/120; future horizons 5/20/60) had positive mean cross-sectional Rank IC, approximately 0.337–0.496.
- Calendar-preserving bootstrap intervals were above zero and BH-adjusted p-values were significant.
- For the 60/60 combination, the within-date frequency of landing in the top future-volatility quintile rose from 6.54% in past-RV Q1 to 47.57% in Q5.
- This is strong cross-sectional relative-volatility ranking evidence, not a calibrated absolute forecast.

**Part 2:**
- Historical portfolio comparisons support the possibility that excluding high past-RV names and leaving the released capital in cash can reduce risk, particularly at 20/60-session holding horizons.
- Example at H=20: baseline CAGR 3.34%, volatility 25.85%, MDD -79.91%; exclude the highest-RV 20% and hold released capital in zero-yield cash: CAGR 4.68%, volatility 18.81%, MDD -68.30%; exclude 40%: CAGR 3.62%, volatility 13.02%, MDD -52.07%.
- H=60 baseline CAGR 2.02%, MDD -78.00%; excluding 20% into cash gives CAGR 3.72%, MDD -66.50%.
- These are gross historical comparisons, not statistical tests of metric differences, not net of costs and not a validated live allocation rule. The delisting treatment uses a 60-session no-later-quote proxy.

### DM-002 — activity and future relative returns

- Primary conditional coefficients, Rank IC and Q5-Q1 spreads were statistically insignificant across horizons 5/20/60 after the predeclared analysis.
- Mean conditional activity coefficients: H5 -0.000362 (HAC p=0.0809, BH q=0.2427); H20 +0.000132 (p=0.8395, q=0.8395); H60 -0.001785 (p=0.2155, q=0.3233).
- Rank ICs were close to zero (0.0066, 0.0093, 0.0085); Q5-Q1 spreads were small and insignificant.
- Descriptive period summaries show a sign reversal after 2020, but period estimates are not independent significance tests.
- Conclusion: the primary DM-002 specification does not support adding activity surprise as an initial model feature. Raw VOLUME and 120-session normalization were in the original broad concept but not included in the executed Part 1 scope. Do not use them as a post-hoc rescue for the null primary result.

## 3. Proposed system decomposition

Do not start with one monolithic model that predicts everything. Begin with separate analytical capabilities whose outputs and failure modes can be evaluated independently.

### Task A — Relative Opportunity / Relative Strength

**Question:** Which instruments in the point-in-time universe have stronger prospective relative returns over a defined horizon?

Candidate information:
- Past relative returns over 20/60/120/240 sessions, derived from DM-001.
- Relative ranking/normalization within the eligible PIT cross-section.
- Potentially additional features only after separate evidence and timestamp review.

Initial role:
- Cross-sectional ranking or estimation of relative future return.
- It does not directly output position sizes or BUY/SELL instructions.
- DM-001 features are candidates, not assumed valid predictors.

**Priority:** first.

### Task B — Risk State

**Question:** Which instruments or parts of the cross-section carry elevated future realized-volatility risk, and can this information support exposure control?

Candidate information:
- Past realized volatility over 20/60/120 sessions.
- Cross-sectional volatility ranks and dispersion.
- Potential extensions only where they add demonstrable information beyond simple past-RV baselines.

Initial role:
- Estimate/rank future risk or classify relative risk state.
- Keep relative-risk ranking separate from absolute volatility calibration.
- Use the RC-001 evidence as a strong baseline, but require model-level temporal validation and calibration before claiming forecast capability.

**Priority:** first, alongside Task A.

### Task C — Market Regime

**Question:** Does a broader market state change the reliability or meaning of relative-strength and risk information?

Candidate information, subject to availability and timestamp audit:
- Market breadth and cross-sectional dispersion.
- Aggregate realized volatility and index-level state.
- Cross-sectional correlation/dependence.
- Macro variables only where point-in-time publication/availability can be reconstructed.

Initial role:
- A conditioning layer or state descriptor, not automatically a separate high-dimensional predictor.
- Test whether it adds incremental predictive value and improves stability over A/B.
- Do not infer causality from co-movement.

**Priority:** second.

### Task D — Cross-Market Transmission

**Question:** Do movements and states in external markets transmit information to the Russian market at useful horizons?

Candidate domains:
- Global equity indices/futures.
- Rates and sovereign-bond markets.
- FX and commodity markets.
- Crypto only if a defensible mechanism and timestamp-aligned data justify inclusion.

Initial role:
- Test a small number of economically motivated transmission channels.
- Establish publication timestamps, trading-session alignment, holidays, stale quotes, currency conversion and asynchronous market closes before using features.
- Separate a plausible macro narrative from measurable incremental predictive information.

**Priority:** second, after the first baseline capabilities exist.

### Task E — Capital Allocation

**Question:** Given estimated relative opportunity and risk, how should capital be distributed under liquidity, collateral, drawdown and implementation constraints?

This is explicitly deferred. It depends on validated outputs from A/B and possibly C/D, plus realistic costs and portfolio constraints. Do not make allocation a target in the first model iteration.

## 4. Model families and baselines

Use a model ladder, not a model beauty contest:

1. **Simple baselines:** cross-sectional mean/median, persistence/rank baselines, and simple past-RV ranking. These establish what a model must beat.
2. **Linear models:** OLS where appropriate, Ridge, and Elastic Net. Useful for interpretability, shrinkage and coefficient stability.
3. **Tree ensembles:** Gradient Boosting and Random Forest as nonlinear challengers, not assumed winners.
4. **More complex methods:** not in the initial comparison. Add only when the simpler ladder reveals a specific limitation that justifies complexity.

A model earns a place only by adding robust out-of-sample value over the relevant baseline. Complexity alone is not progress.

## 5. Proposed sequence

### Stage I — establish two baseline capabilities

Build and evaluate separate baseline approaches for:
- Relative Strength (Task A).
- Risk State (Task B).

Do not combine them prematurely. Define targets and metrics separately. Use the simplest model family that can test the information content. Compare linear/shrinkage and tree-based challengers only under the same validation protocol.

### Stage II — test incremental context

Only after A/B have credible standalone baselines:
- Test Market Regime (Task C) as an incremental conditioning layer.
- Test a limited set of Cross-Market Transmission features (Task D).
- Retain them only if they improve out-of-sample performance, stability or calibration over A/B, not because the story sounds macroeconomically attractive.

### Stage III — combine and test economic usefulness

- Combine only components that survived their standalone and incremental tests.
- Evaluate interactions, conflicts and failure states.
- Then design a separate economic/portfolio validation with costs, turnover, liquidity, cash yield, collateral and risk constraints.
- Capital Allocation (Task E) remains downstream and is not part of the initial prediction model.

## 6. Validation principles

The validation design must be fixed before model fitting and must preserve time.

- Use chronological walk-forward evaluation, not random train/test shuffling.
- Use a purge/embargo around boundaries sufficient to prevent overlapping forward outcomes from leaking across train/test partitions.
- Fit all transformations, scalers, imputers and feature selection only on the training portion of each fold.
- Keep PIT universe membership and instrument availability aligned to the decision date.
- Preserve missing calendar positions; do not compress time series before dependence-aware inference.
- Compare against simple baselines on identical dates and cohorts.
- Report coverage and the number of instruments/dates contributing to each metric.
- Separate statistical evidence, predictive generalization, calibration, economic utility and operational feasibility.
- Use statistical inference appropriate to overlapping horizons and cross-sectional/time dependence. Predeclare multiplicity families.
- Inspect temporal stability and failure regimes without turning period diagnostics into post-hoc model selection.
- Do not use portfolio-level performance to repeatedly tune models. Economic/portfolio evaluation is a later, controlled stage.

## 7. Main risks and safeguards

| Risk | Safeguard |
|---|---|
| Lookahead through future returns, membership, corporate actions or macro publication timestamps | Explicit signal timestamp and PIT source contract for every feature |
| Overlapping targets leaking across folds | Purge/embargo based on maximum forward horizon |
| Overfitting from trying many features, windows and models | Predeclare candidate set, metrics and multiplicity; keep an experiment ledger |
| A complex model merely reproducing simple persistence | Strong simple baselines and incremental-value tests |
| Confusing relative rank with absolute forecast calibration | Evaluate ranking and calibration as separate tasks |
| Regime narratives fitted after seeing the result | Predeclare state definitions; treat discovered splits as exploratory |
| Asynchronous global/Russian market closes | Explicit session alignment and availability timestamps |
| Statistical gains with no economic value | Defer allocation until net-of-cost and capacity tests |
| Feature proliferation after a null result | Do not promote DM-002 activity to the initial feature set absent new, separately approved evidence |

## 8. Proposed first implementation boundary

The first model-research design should not prescribe one final algorithm. It should specify:
- The exact target(s) for Task A and Task B.
- The signal timestamp and forecast horizons.
- Eligible PIT universe and missing-outcome policy.
- Minimal feature set anchored in DM-001 and RC-001, with DM-002 activity excluded from the initial core.
- Baselines and a compact model ladder.
- Walk-forward split design, purge/embargo, and training-only transformations.
- Ranking, predictive, calibration and stability metrics.
- Statistical comparison and multiplicity policy.
- A strict prohibition on portfolio optimization and live allocation in this phase.

The concrete target definitions and split schedule remain open research-design decisions. This proposal is an architecture hypothesis, not approval to code.

## 9. Explicit non-decisions

This proposal does not decide:
- Whether targets should be raw future return, market/sector-relative return, rank, quantile, or another estimand.
- Whether horizons should be 5/20/60 or a narrower subset in the model stage.
- Whether the first implementation should be multi-task or separate models; the default proposal is separate until evidence supports combining.
- Whether regime/cross-market context belongs in the model or in a downstream overlay.
- Which algorithm wins.
- Any live threshold, position sizing, leverage, or portfolio allocation.

These decisions belong in the three-version comparison and subsequent formal research design.
