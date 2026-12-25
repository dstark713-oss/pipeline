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

Run the same rule separately on U10 and U7 strict sensitivity (U7 excludes BRENT, GOLD and COPPER vendor-continuous series).

For each horizon, sort instruments by forecast VaR loss magnitude in ascending order: the smallest predicted loss is the lowest-risk instrument; the largest predicted loss is the highest-risk instrument. C4 VaR is a negative lower-tail return quantile, so use positive loss magnitude (−VaR).

The split is exhaustive. For universe size n, TOP_N contains floor(n/2) lowest-risk instruments and BOTTOM contains the remaining n − floor(n/2) highest-risk instruments:
- U10: TOP5 = five lowest-risk instruments; BOTTOM5 = five highest-risk instruments.
- U7: TOP3 = three lowest-risk instruments; BOTTOM4 = four highest-risk instruments.

There is no unassigned middle bucket. In U7, the fourth-ranked instrument and all names below it belong to BOTTOM4.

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

For names sent to RS check, rank RS20 within the active evaluation universe and split it by the same exhaustive rule (TOP size = floor(n/2), BOTTOM = remainder):
- U10: RS TOP5 selects; RS BOTTOM5 rejects.
- U7: RS TOP3 selects; RS BOTTOM4 rejects.

Thus every RS-checked name is assigned to one of the two groups; U7's fourth-through-seventh RS ranks are in BOTTOM4. The U7 within-universe ranking is a robustness specification and was not part of the original U10 H1 experiment.

The selected set can contain more than N, fewer than N or zero instruments. The design allows an empty portfolio/no-trade outcome.

### Decision flow

```mermaid
flowchart TD
    A["Sort EWMA-Gaussian VaR by positive loss magnitude"] --> B{"Risk bucket"}
    B -->|"TOP: U10 5 / U7 3"| C{"H3-A OOS class"}
    B -->|"BOTTOM: U10 5 / U7 4"| D{"H3-A OOS class"}
    C -->|"Rising = 1"| S["SELECT"]
    C -->|"Non-rising = 0"| E["RS check"]
    D -->|"Non-rising = 0"| E
    D -->|"Rising = 1"| R["REJECT"]
    E --> F{"RS bucket"}
    F -->|"TOP: U10 5 / U7 3"| S
    F -->|"BOTTOM: U10 5 / U7 4"| R
```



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
