# Selector Concept C: Qwen Independent Proposal

**Status:** PROPOSED / hypothesis-stage. **For consideration only. Not approved, frozen, or implementation-ready.**  
**Role:** Third independent concept for comparison with Concepts A and B and the owner's later proposal.

## 1. Central thesis

The current evidence base is too narrow to identify reliable conditional weights for a learned meta-Selector. The proposal therefore rejects a full ML selector for now and recommends a **typed, mostly deterministic admission and constraint gateway**.

Its key distinction is between:
- **Nomination:** only validated relative-ordering evidence may nominate instruments.
- **Constraints:** risk and dependence evidence may shrink, constrain, or veto, but may not nominate or promote.
- **Quarantine:** research candidates without Selector admission evidence remain outside the decision path.

The document estimates approximately 3.2 effective information sources, but only about 1.2 ordering-capable sources and no surviving absolute-direction source. These are the author's heuristic estimates, not a separately validated statistical quantity.

## 2. Proposed channel permissions

| Input | Interpretation | Proposed permission |
|---|---|---|
| H1 pooled RS20 / H20 | Relative cross-sectional ordering | **Nominate** and grade the ordering |
| H1 rates_fx RS20 / H20 | Restricted two-instrument comparison | Tie-break only for RGBI vs CNY/RUB |
| H3-B EWMA(0.94) | Volatility scale level | Constrain / shrink / veto |
| H3-A | Probability of volatility expansion | Soft constraint only; calibration unverified |
| P5 NASDAQ100–S&P500 | Pair-specific dependence persistence | Constrain treatment of this pair as independent positions |
| C4 EWMA-Gaussian VaR | Derived view of the same EWMA input | Reporting only; zero decision authority |
| Four H6 EDA-States cells | Local research survivors | Quarantine; zero decision authority |
| Killed / deferred branches | No current admission | Excluded |

The proposal explicitly treats C4 as dependent on H3-B rather than as an independent confirmation. It also argues that the four H6 local survivors should not be treated as four independent confirmations, given their shared instruments and research context.

## 3. Architecture

1. **PIT / provenance gate:** accept only chronological OOS outputs with valid timestamps, versions, freshness, target alignment and complete required panels. Invalid or in-sample inputs are rejected, not downweighted.
2. **Estimand router:** classify each input by the quantity it estimates. Do not combine ordering, volatility, probability, tail risk and dependence into one score.
3. **Redundancy collapse:** represent H3-B and derived C4 as one volatility-information family.
4. **Ordering channel:** construct a graded H20 relative ordering from H1 pooled RS20. No absolute expected return and no forced Top-5 cutoff.
5. **Scale channel:** attach volatility annotations and pre-declared shrink / veto constraints.
6. **Dependence channel:** apply a narrowly scoped NASDAQ100–S&P500 dependence constraint, subject to monitoring.
7. **Conflict ledger:** record disagreements between channels; do not average unlike quantities into a scalar.
8. **Abstention controller:** record a specific reason, missing input, owner and due date; monitor coverage so abstention does not become a permanent no-op.
9. **Output builder:** emit typed ordering, risk annotations, dependence constraints, conflicts, provenance and explicit unavailable fields. No expected-return field (μ).

## 4. Output implications

The proposed Selector output is an H20 graded relative ordering plus typed risk/dependence annotations and abstention records. Absolute direction is UNAVAILABLE; H5 is UNSUPPORTED; covariance is UNVALIDATED.

The proposal warns downstream Sizing not to treat an ordering grade as expected return or to assume a validated covariance matrix. It suggests risk-based allocation among admitted names as the currently supportable downstream candidate, rather than mean-variance optimization. **This is a proposal about the downstream interface, not an approved Sizing decision.**

## 5. ML boundary

The proposal uses deterministic rules for typing, PIT checks, ordering, redundancy handling, dependence constraints, conflict logging and abstention.

Its only near-term ML candidate is **per-instrument calibration of H3-A** (e.g. Platt or isotonic), trained on chronological OOS data and nested within walk-forward folds. It must beat both the raw probability and a constant-prevalence baseline under a pre-declared test family.

A learned conditional meta-Selector is deferred until all of the following exist:
- at least two independent nominating sources with distinct estimands and chronological OOS histories;
- at least one validated state variable with demonstrated conditioning value;
- incremental tests for each source against the others;
- enough non-overlapping blocks relative to model complexity;
- completion of the required literature review.

## 6. Validation proposed

- Enforce PIT, OOS lineage, target-end purge and an embargo at least as long as H20.
- Use nested chronological walk-forward validation; fit thresholds and calibration inside training folds only.
- Test incremental information on matched OOS dates with pre-registered families and multiplicity control.
- Run ablations for the rates_fx tie-break, scale constraints, P5 constraint, conflict ledger and abstention controller.
- Compare against H1 raw ordering, equal-weight, random ordering, inverse-vol-only ordering, mechanical RS20 Top-5 and constant-prevalence H3-A.
- Evaluate abstention with coverage-risk curves and random abstention at matched coverage.
- Keep Selector evaluation on information metrics; do not tune it on PnL.

## 7. Explicit caveats and unresolved points

- The author states that the required literature gate has **not** been completed. Forecast combination, selective prediction / abstention, small-sample meta-learning, covariance shrinkage, classifier calibration and post-hoc multiplicity remain review topics.
- The source state reportedly contains a C9 status inconsistency. The proposal adopts 8/8 KILLED as a working assumption but flags reconciliation as necessary.
- The proposal cautions that C9's comparison baseline does not justify the broader claim that directional predictability is impossible.
- It reports weakening P5 dependence-persistence estimates and recommends monitoring rather than treating the constraint as permanent.
- It argues against forced Top-5 selection because the H1 estimate is uncertain; a soft tilt or equal-weight downstream policy may ultimately be more defensible.
- The numeric “effective source weights” and several detailed empirical figures are claims in the submitted proposal. They have not been independently re-derived in this summary.

## 8. Status and provenance

This document condenses the independently supplied Qwen proposal. It records the proposal for later comparison; it does not endorse its empirical interpretations, architecture, thresholds, or Sizing implications.

No code, tests, backtest or OOS run was performed for this concept. The proposal itself says the literature gate remains open.
