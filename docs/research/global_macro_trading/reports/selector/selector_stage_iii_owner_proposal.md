# Stage III — Owner-authored deterministic Selector proposal

**Authorship:** project owner, submitted last to avoid anchoring.  
**Status:** first version frozen as submitted on 2026-12-25; design-only, not implemented or tested.

## Thesis

Compose three already researched components into a new conditional decision sequence:

1. EWMA-Gaussian marginal VaR from C4 Model A, reusing H3-B EWMA(0.94), creates low-risk and high-risk candidate groups.
2. Existing H3-A pooled Logistic Regression classifies whether future realized variance will exceed past realized variance.
3. Existing H1 pooled RS20 resolves selected branches using relative strength.

The novelty is the **sequence and interaction** of these established research outputs. The composition itself is a new hypothesis and has not been researched or validated. Only existing research outputs are used.

## Universe and risk buckets

Run U10 with N=5 and U7 strict sensitivity (excluding BRENT, GOLD and COPPER vendor-continuous series) with N=3.

For each instrument and decision horizon, rank EWMA-Gaussian VaR:
- TOP_N: N instruments with the smallest forecast loss magnitude (lowest marginal risk).
- BOTTOM_N: N instruments with the largest forecast loss magnitude (highest marginal risk).

C4 VaR is a negative lower-tail return quantile. Use a consistent positive loss convention, e.g. loss magnitude = negative VaR. Smaller loss magnitude is lower risk. This is an interface clarification, not a change to the submitted economic logic.

## Existing H3-A classifier

Use the existing pooled L2 Logistic Regression, not a new classifier. Its binary target is 1 when future realized variance over H usable observations exceeds past realized variance over H usable observations.

- H5 and H20 are separate existing model horizons.
- Use only chronological OOS probability output available at decision time.
- Existing class threshold is 0.5: predicted rising-volatility state is class 1; non-rising is class 0.
- It is pooled across ten instruments with instrument one-hot encoding, not ten independent models.

“Volatility rising/falling” is shorthand for the exact future-vs-past realized-variance label, not a continuous derivative of instantaneous volatility.

## Decision sequence

For each instrument:
1. Assign EWMA-Gaussian VaR risk bucket.
2. Read H3-A OOS volatility-state class.
3. Apply the submitted branches:

| VaR bucket | H3-A state | Action |
|---|---|---|
| TOP_N, lower risk | Rising / class 1 | Select |
| TOP_N, lower risk | Non-rising / class 0 | RS check |
| BOTTOM_N, higher risk | Non-rising / class 0 | RS check |
| BOTTOM_N, higher risk | Rising / class 1 | Reject / no trade |

For names sent to RS check: RS TOP_N selects; RS BOTTOM_N rejects.

The selected set can contain more than N, fewer than N or zero instruments. The design allows an empty portfolio/no-trade outcome.

## RS evidence binding

The intended source is H1 pooled inter-class RS20: trailing cumulative 20 usable log returns on the full ten-instrument cross-section. H20 is where its confirmatory gate passed; H5 did not pass.

H1 RS20 was calculated independently of EWMA VaR selection. The new proposal connects it to the VaR/LogReg branches; it does not claim that H1 previously tested RS only within an EWMA-selected subset.

For U10, preserve the full-U10 H1 ranking universe. For U7, whether to intersect the U10 RS ordering with U7 candidates or recompute a U7-only rank remains unresolved. Recomputing within U7 is a new ranking universe.

## Separate sizing

After selection, compare sizing separately against the frozen Dual Momentum plus constrained Markowitz benchmark. Ranking quality is evaluated before sizing. The proposal adds no sizing formula.

## Falsifiable expectations

1. The conditional VaR → H3-A → RS route improves T2 H20 selection quality over the mandatory baseline.
2. It improves selected-group outcomes without unacceptable coverage collapse.
3. It retains useful performance in U7 strict sensitivity.
4. Apparent improvement is not solely due to selecting fewer instruments or abstaining more often.
5. The combined route adds value beyond components, tested with predeclared VaR-only, H3-A-only and RS-only ablations.

## Unresolved implementation rules

- VaR cutoff ties, overlap prevention and behavior with fewer than 2N valid instruments.
- U7 middle instrument: with seven names and N=3, one name is outside TOP3 and BOTTOM3.
- Exact RS TOP_N/BOTTOM_N and cutoff tie behavior; H1 Top5 evidence does not automatically validate Top3.
- U7 RS universe semantics.
- Missing/stale VaR or H3-A OOS output behavior; no silent fallback.
- Same-horizon H5/H20 mapping unless another mapping is explicitly approved.
- Exact equality at the 0.5 classifier threshold must match the saved OOS class output.
- How tie expansion/exclusions interact with variable holdings.

These are specification gaps, not invitations to tune rules after observing outcomes.

No model is retrained, no VaR or LogReg implementation is rewritten, no source admission status changes, and no code/tests/empirical runs are authorized.
