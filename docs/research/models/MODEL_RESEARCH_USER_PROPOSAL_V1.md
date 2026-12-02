# Model Research — User Proposal V1

**Status:** independent user-authored architecture proposal; one of three inputs to the model-research architecture comparison. Not yet an implementation specification.
**Date:** 2026-12-03
**Repository:** `dstark713-oss/pipeline`, branch `main`

## 1. Starting position

The available evidence is limited. Relative Strength (RS) is the only candidate selector currently considered for the first pass, and even it is treated cautiously: the working assumption is not that it identifies strong opportunities, but that it may select a set of names that is slightly better than random.

The practical portfolio constraint is to hold no more than ten names. RS therefore has one narrow job: select the top ten names. It is not expected to forecast absolute returns or determine position sizes.

## 2. Layer 1 — simple RS selector

- Signal: Relative Strength.
- Formation/holding horizons: 240/60.
- Selection: top 10 names.
- Implementation: deliberately simple, deterministic if/else rules.
- First test: compare the rule with a random-selection benchmark.
- Stop rule: if RS performs worse than random selection, remove it from the architecture and do not build subsequent layers on top of it.

The point is to establish whether a usable selector exists before adding risk controls.

## 3. Layer 2 — volatility-based sizing, conditional on RS surviving

This layer is built only if the RS selector passes its initial test.

Its role is not to select names. It adjusts position size for each name selected by RS.

- Base portfolio: ten names at 10% each.
- Input: each selected instrument's realized-volatility quintile.
- Initial sizing endpoints:
  - Lowest-volatility quintile: retain 10%.
  - Highest-volatility quintile: reduce to 0%.
- The sizing assigned to the intermediate quintiles must be specified as a monotonic schedule from 10% down to 0%.
- Capital not allocated to a name remains in cash.

This produces the first portfolio construction rule: RS determines which names enter; the volatility quintile determines how much is allocated to each selected name.

## 4. Layer 3 — forecast change in volatility and shift the sizing quintile

Only after the first two layers are functioning should a volatility forecast be tested.

The forecast target is deliberately narrow: whether an instrument's volatility will rise or fall. Do not expand the target to drawdowns, risk coefficients, or a broad collection of risk measures.

Compare:
- A linear model.
- A nonlinear model.

Decision rule:
- If forecast volatility rises, use the sizing assigned to one volatility quintile higher than the current quintile.
- If forecast volatility falls, use the sizing assigned to one volatility quintile lower than the current quintile.

The forecast changes the volatility quintile used by the sizing rule; it does not directly set a position size.

## 5. Layer 4 — nonlinear ML veto

The final layer is a nonlinear ML model applied to the full feature set.

Candidate model families:
- Gradient boosting.
- Decision trees as a control/comparison.

Its only task is binary:
- 1: allow the selected stock/trade to pass.
- 0: veto the stock/trade and set its allocation to zero.

No ranking score, probability-based sizing, or additional optimization is required from this layer. It either allows the position or blocks it.

## 6. Overall sequence and stop conditions

1. Test the simple RS top-10 selector against random selection. If it fails, stop building on RS and return to the remaining research hypotheses to find another selector.
2. If RS survives, add the realized-volatility-quintile sizing rule.
3. Test whether a linear or nonlinear volatility-direction forecast improves that sizing rule.
4. Only then test a nonlinear ML veto layer using boosting, with decision trees as a control.

The architecture is intentionally staged. Each layer must demonstrate value before the next layer is added. The first pass does not require more complexity than these four layers.
