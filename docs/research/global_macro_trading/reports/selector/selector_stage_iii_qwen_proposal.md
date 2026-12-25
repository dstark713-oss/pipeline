# Stage III — Qwen independent deterministic Selector proposal

**Authorship:** Qwen, independently submitted by the owner.  
**Status:** first version frozen as submitted on 2026-12-25; design-only, not implemented or tested.

## Thesis

Minimal challenger to the mandatory Dual Momentum baseline: keep the absolute-momentum eligibility gate, but change H20 relative-strength ordering from RS60 to RS20. H5 remains unchanged.

| Horizon | Baseline ordering | Qwen ordering | Absolute-momentum gate |
|---|---|---|---|
| H5 | RS20 | RS20, unchanged | MOM20 > 0 |
| H20 | RS60 | **RS20** | MOM60 > 0 |

RS20 is trailing cumulative log return over 20 usable observations. MOM60 remains the strict positive absolute-momentum gate at H20. RS and MOM have separate roles and are not added numerically.

H20 RS ranking is calculated on the complete valid ten-instrument cross-section. MOM then determines the selectable subset. Do not rank only the MOM-positive subset. All PIT, freshness, continuity, cross-section and missingness rules come from the frozen Stage III Baseline Contract.

## Evidence rationale

The canonical H1 pooled RS report identifies RS20 as primary and RS60 as secondary descriptive only. RS20 passed all three registered H20 confirmatory metrics: per-date Spearman Rank IC, Top-5 minus All-10, and Top-5 minus Bottom-5. RS20 did not pass the H5 confirmatory gate. H1 is a historical forward-origin test, not an untouched holdout or proof of executable P&L.

## State, Risk and Dependence

H3-A volatility state, H3-B EWMA volatility, C4 EWMA-Gaussian VaR and P5 NASDAQ100/S&P500 dependence remain informational annotations only. They do not alter ranks, remove candidates, change the MOM gate or trigger abstention. C4 is derived from H3-B and is not an independent confirmation.

Required decision-path provenance and PIT validity remain mandatory. Optional annotations may be unavailable without invalidating the ranking path.

## Output and comparison

Emit the full valid-universe RS20 ordering, separate MOM-positive subset, optional annotation availability, source lineage and explicit abstention status. No positive-MOM candidate means no selection/cash. Ties follow the frozen baseline contract; no ticker/file-order tie-break.

Compare H20 RS20 + MOM60 against baseline H20 RS60 + MOM60 on identical dates, instruments and T2 labels. H5 is unchanged. Report rank metrics, top-k regret, outcomes, coverage, abstention, stability, concentration, uncertainty and multiplicity.

## Unresolved details in the submitted version

The Qwen submission contains an inconsistent promotion description: one section treats rank-IC and top-tercile hit-rate as co-primary, while a later promotion statement appears to depend on rank-IC alone. Reconcile this before implementation.

A very high Spearman threshold was proposed as a redundancy diagnostic. High rank correlation alone does not establish top-k equivalence; top-1/top-3 membership and selection regret must also be compared.

Rates/FX authority is not added by this narrow challenger and must retain its restricted RGBI/CNY-RUB scope and canonical Stage I admission status.

No new model, data source, source-admission change, sizing rule or code is proposed. This is one H20 ordering challenger, not an approved implementation.
