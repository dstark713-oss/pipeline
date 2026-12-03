# First-Generation Model Research Architecture

**Status:** user-approved architecture synthesis; research design and implementation remain subject to separate approval.
**Date:** 2026-12-03
**Inputs:** assistant proposal V1, Claude proposal V1, user proposal V1, followed by joint comparison.
**Repository:** `dstark713-oss/pipeline`, branch `main`

## 1. Operating premise

The first generation is a staged decision construction, not a search for a complete alpha model.

The first objective is to establish whether a simple selector can choose a set of no more than ten instruments that is modestly better than random selection. The selector is not expected to produce exceptional returns or prove a standalone source of alpha. Later layers may improve risk control or reject unsuitable positions. Direct alpha discovery is explicitly deferred.

Each layer must demonstrate incremental usefulness before the next layer is developed. If a required upstream layer fails, downstream layers depending on it are not built.

## 2. Layer 1 — Relative Strength selector

**Role:** choose the TOP10 eligible instruments.

- Candidate signal: Relative Strength based on 240-session formation horizon.
- Evaluation/holding horizon: 60 sessions.
- Implementation: deterministic, simple if/else/ranking logic; no ML and no score optimization.
- Output: a list of ten selected instruments, not position sizes or an absolute-return forecast.
- Initial validation: compare the selected TOP10 with random TOP10 portfolios constructed from the same point-in-time eligible universe on the same dates.
- Acceptance standard: modest, reproducible superiority to random selection is sufficient. Exceptional absolute or benchmark-relative returns are neither expected nor required.
- Stop rule: if RS does not show credible superiority to random selection, remove it as the selector and return to the remaining hypothesis pool. Do not build dependent layers on a failed selector.

The exact signal and target calculation must reuse the approved DM-001 definitions unless a separately approved design amendment is made.

## 3. Layer 2 — realized-volatility sizing

**Precondition:** Layer 1 survives its selector test.

**Role:** change position size, not stock selection.

- Base allocation: ten positions at 10% each.
- Input: each selected instrument's current cross-sectional realized-volatility quintile.
- Lowest volatility quintile (Q1): 10% allocation.
- Highest volatility quintile (Q5): 0% allocation.
- Intermediate quintile weights: a monotonic schedule from 10% to 0%, fixed before portfolio evaluation.
- Unallocated capital remains in cash.

This layer produces the first portfolio construction rule. Candidate schedules may be compared, but must be predeclared and evaluated without repeated optimization against the same history.

## 4. Layer 3 — forecast direction of volatility change

**Precondition:** the RS selector and realized-volatility sizing rule have been evaluated.

**Role:** forecast only whether an instrument's own realized volatility will rise or fall.

- Compare a simple linear model with a nonlinear model.
- Do not expand the target to drawdowns, risk coefficients, or a broad collection of risk measures.
- If forecast volatility rises, apply the sizing associated with one volatility quintile above the current quintile.
- If forecast volatility falls, apply the sizing associated with one volatility quintile below the current quintile.
- The model changes the quintile used by the existing sizing rule; it does not directly output position size.

The design must distinguish a change in an instrument's own volatility from a change in its relative cross-sectional volatility rank. They are not interchangeable.

## 5. Layer 4 — nonlinear ML veto

**Precondition:** the earlier layers have demonstrated value.

**Role:** allow or veto an otherwise selected position.

- Primary nonlinear candidate: Gradient Boosting.
- Control/comparison: Decision Tree.
- Output: binary pass (1) or veto (0).
- A veto sets the position allocation to zero.
- No ranking score, probability-based sizing, or optimization is required.

The binary target must be defined before model training. The target event must be relevant to the position's 60-session decision horizon and must not be defined after inspecting model results.

## 6. Methodological constraints inherited from the comparison

- Preserve point-in-time universe membership and signal availability.
- Keep future outcomes for instruments after they leave the PIT TOP50 universe; do not condition on future membership.
- Use chronological evaluation and prevent overlapping forward outcomes from leaking across evaluation boundaries.
- Fit all learned transformations on training data only.
- Report coverage and missing outcomes by date and selection group.
- Distinguish relative ranking, volatility forecasting, binary veto quality, and economic portfolio value.
- Use simple baselines and matched comparisons. Complexity must demonstrate incremental value.
- Historical tests are not fully independent confirmation because the research hypotheses and candidate windows were selected after inspecting historical data.
- Do not add macro, cross-market, regime, GARCH, covariance optimization, or other layers to the first pass by default.

## 7. Explicit non-goals for the first pass

- Proving a large alpha or maximizing historical CAGR.
- Building a monolithic model.
- Predicting drawdowns, Sharpe, VaR, or multiple risk coefficients.
- Portfolio optimization or live execution.
- Adding macro or cross-market features before the core layers are tested.
- Continuing downstream after an upstream layer fails.

## 8. Immediate next action

Layer 1 RS 240/60 TOP10 has passed its agreed historical falsification gate and is frozen by user decision (2026-12-04). The Layer 2 design at `LAYER2_RV_SIZING_FALSIFICATION_DESIGN_01.md` is approved and its modular implementation is published at `scripts/experiments/rs_rv_sizing/`. User decision: do not pre-fix a numeric risk/return compromise; inspect the observed risk-profile changes and decide from the data. Treat that decision as exploratory, not confirmatory. Next action is user-side synthetic test and full-data execution, followed by output review. ML remains downstream of Layer 2.


## 9. Empirical checkpoint — Layer 2 reviewed (2026-12-04)

The full-history RV60 sizing experiment is reviewed in `docs/research/models/results/rs_rv_sizing/LAYER2_REVIEW_01.md`.

Layer 2 is retained as a **static volatility-suppression baseline**, not a demonstrated risk-adjusted return enhancer: actual RV assignment drove annualized volatility well below all 250 randomized weight assignments, while CAGR/Sharpe were typical of random assignment and MDD was not better than the random control. Relative to equal-weight RS TOP10 it materially lowered volatility and drawdown, but carried about 59% average cash and reduced CAGR and Sharpe.

### Immediate next step
Prepare Layer 3 research design only: forecast direction of change in each selected instrument's own RV and shift the current sizing quintile by one notch. Falsification must compare with static Layer 2 B and a no-skill/random direction control matched on adjustment frequency/exposure. The target is incremental risk/return efficiency, not simply lower volatility or more cash. Use chronological evaluation, purge/embargo overlapping forward outcomes, training-only transforms, and clear coverage/inference/stop rules. No code until the design is explicitly approved. Layer 4 remains deferred.
