# Stage III — Comparative review of the four independent deterministic Selector proposals

**Date:** 2026-12-25  
**Status:** design-level cross-review complete; no proposal promoted; no implementation authorized.  
**Common target:** T2, H20 primary and H5 secondary.  
**Mandatory benchmark:** frozen Dual Momentum baseline and separate Markowitz sizing benchmark in [Stage III Baseline Contract](selector_stage_iii_baseline_contract.md).

## 1. Executive conclusion

The four submissions are genuinely different in decision architecture, but are not equally mature or testable.

- **ChatGPT reasoning-based:** simplest evidence-gated architecture. H1 RS20 supplies the global Alpha order; State, Risk and Dependence remain typed sidecars.
- **ChatGPT literature-based:** conservative rank aggregation and selective-decision framework. With only one comparable broad cross-asset Alpha source, its aggregation initially collapses to H1 RS20.
- **Qwen:** clean minimal challenger. At H20, replace RS60 ordering with H1-confirmed RS20 while preserving MOM60 eligibility. H5 is unchanged.
- **Owner:** conditional multi-stage architecture. EWMA-Gaussian VaR buckets route instruments through the existing H3-A volatility classifier, with H1 pooled RS20 resolving selected branches.

No winner can be selected from design arguments. Existing component evidence supports testing the links, not assuming the combined decision rule works. No need to reopen Stage I, Stage II or the data foundation.

## 2. What existing research established

### H1 pooled RS20

The H1 report used the full ten-instrument inter-class pool: IMOEX, BTC, ETH, NASDAQ100, SP500, COPPER, BRENT, GOLD, RGBI and CNYRUB.

- RS20 is trailing cumulative 20 usable log returns.
- Complete ten-name cross-section; latest prior close no older than three calendar days.
- RS20 passed all three registered H20 confirmatory metrics: Rank IC, Top5-All and Top5-Bottom5; Holm-adjusted p-values 0.0412, 0.0276 and 0.0276.
- RS20 did not pass the H5 confirmatory gate.
- RS60 was secondary/descriptive only.
- This is a historical forward-origin test, not an untouched holdout or executable P&L.

RS20 was calculated independently of EWMA VaR selection. It was not ranked only among VaR-selected assets.

### H3-A pooled Logistic Regression

The existing classifier is pooled L2 Logistic Regression with instrument one-hot features, train-only standardization, monthly expanding walk-forward as primary and rolling-5Y robustness. Its label is:

**1[future realized variance over H usable observations > past realized variance over H usable observations]**.

H5 and H20 are separate model horizons. It emits OOS probability (prob_increase) and a binary class at the existing 0.5 threshold. This is a future-vs-past realized-variance state classifier, not a price-direction model. It was researched on all ten instruments and is not ten independent models.

Its existing predictive metrics do not establish that it improves cross-sectional selection when used in a branch rule.

### H3-B / C4 EWMA-Gaussian VaR

C4 Model A reuses H3-B EWMA(0.94) per instrument, maps the H-horizon scale through a Gaussian innovation assumption and emits lower-tail VaR/ES. VaR is a negative lower return quantile; rank risk using positive loss magnitude, e.g. negative VaR.

This is a retained architectural reference/candidate, not proven Selector Alpha. C4.4's formal challenger tally was 0 SURVIVED / 0 KILLED / 60 INSUFFICIENT; the separate owner decision retained EWMA-Gaussian as the sole C4 VaR candidate. Do not present this as a statistically validated tail-risk advantage.

### Cross-component status

No previous experiment tested the sequence **EWMA VaR buckets → H3-A LogReg state → H1 pooled RS20 check**. That composition is the owner's new hypothesis. No previous H1 experiment calculated RS only within EWMA-selected candidates.

## 3. Proposal comparison matrix

| Dimension | ChatGPT reasoning | ChatGPT literature | Qwen | Owner |
|---|---|---|---|---|
| Core mechanism | RS20 rank + typed evidence gates | Comparable-rank aggregation + selective decisions | H20 RS20 ordering challenger | VaR buckets → volatility-state branches → RS |
| Main Alpha | H1 pooled RS20 | H1 pooled RS20 | H1 pooled RS20 at H20 | H1 pooled RS20 as branch resolver |
| H3-A LogReg | Inform/state only | Inform; conditional test later | Inform only | Active branch classifier |
| H3-B/C4 VaR | Risk annotation / limited constraint | Risk sidecar | Inform only | Active first-stage bucket maker |
| P5 dependence | Pair-specific warning | Pair-specific sidecar | Inform only | Not specified as a decision input |
| H20 change vs baseline | H1 RS20 rank path | H1 RS20 rank path | Explicit RS60 → RS20; MOM60 retained | New conditional route; RS20 check |
| H5 stance | Secondary RS20 architecture | Secondary evaluation | Baseline unchanged | Same-horizon mapping not fully frozen |
| Variable holdings / abstain | Explicit abstention | Selective abstention | Baseline MOM subset / no candidate | Variable count, including zero |
| Complexity | Low | Medium framework; low initial score complexity | Very low | Highest |
| Main unresolved issue | Admission/sidecar permissions | No second comparable Alpha source; promotion operationalization | Conflicting promotion criteria and redundancy threshold | VaR ties, U7 middle, RS cutoff/universe, missingness |

## 4. Critical assessment

### ChatGPT reasoning-based

**Strengths:** clean Alpha/State/Risk/Dependence separation; no numeric mixing of unlike estimands; low degrees of freedom; explicit abstention.

**Weaknesses:** its ranking output is effectively H1 RS20, not a new ranking mechanism unless eligibility/constraints change the selected set. H3-A does not condition selection. C4 VaR and H3-B are dependent views; any hard constraint needs a separately frozen threshold and utility test. Source permissions must be reconciled with the canonical Stage I admission register.

**Assessment:** strongest low-complexity control architecture; likely an H1-RS20 reference with audit metadata rather than a distinct new selector.

### ChatGPT literature-based

**Strengths:** combines only comparable Alpha estimands; recognizes that one global Alpha source cannot support a meaningful ensemble; emphasizes matched coverage, selective-risk analysis, conditional predictive ability and multiplicity; treats H3-B/C4 as dependent.

**Weaknesses:** Borda/shrinkage is dormant with one eligible global Alpha source and must not be implemented as a nominal ensemble. The L0-L4 ladder partly duplicates other proposal tracks. Conditional predictive-ability testing is a research procedure, not itself a deterministic live-time rule. Selection thresholds and promotion gates need exact operational definitions.

**Assessment:** strongest evaluation discipline, but not currently a distinct ranking candidate. Its practical initial output is also H1 RS20 plus sidecars.

### Qwen

**Strengths:** one-variable H20 change (RS60 → RS20) with MOM60 unchanged; directly anchored in H1 evidence; H5 remains untouched; easiest to implement, attribute and falsify.

**Weaknesses:** RS20 ordering + MOM60 eligibility is a hybrid lookback, which is coherent because the roles differ but must be stated explicitly. Submitted promotion logic is inconsistent: one part treats rank-IC and top-tercile hit-rate as co-primary, another appears to promote on rank-IC alone. High Spearman correlation does not establish top-k equivalence. Optional annotation availability must not be confused with mandatory decision-path provenance. Rates/FX authority must not expand by implication.

**Assessment:** best first challenger for a clean test of H1 RS20 against the frozen RS60 baseline; highest attribution clarity and lowest implementation risk.

### Owner-authored

**Strengths:** genuinely new architecture, not a parameter tweak; composes risk, volatility-state probability and relative strength; uses the existing classifier's correct target rather than price direction; permits variable holdings and no-trade; supports component ablations.

**Weaknesses / gaps:**
1. VaR cutoff ties, overlap prevention and insufficient-valid-name behavior are unspecified.
2. U7 with N=3 leaves one of seven names outside TOP3/BOTTOM3; treatment is unspecified.
3. H1 RS20 was tested on U10. Re-ranking within U7 is a new hypothesis; intersecting U10 ranks with U7 candidates is a different specification.
4. RS TOP_N/BOTTOM_N and tie behavior are unspecified. H1 Top5 evidence does not automatically validate Top3.
5. H5/H20 should use matching horizon VaR and H3-A outputs unless another mapping is explicitly approved.
6. Missing/stale VaR or H3-A output behavior is unspecified; no silent fallback.
7. C4 EWMA-Gaussian is an architectural candidate, not an empirically promoted tail-risk model. Its usefulness as a ranking variable must be tested.
8. Variable holdings require coverage and matched-coverage evaluation.
9. LogReg is statistical, but inference can be deterministic if model version, OOS forecast row, threshold and PIT contract are frozen. Call it deterministic at inference, not non-statistical.

**Assessment:** highest research upside and highest specification/attribution risk. Preserve as a distinct challenger; do not reduce it to the Qwen lookback change.

## 5. Cross-proposal findings

### A. ChatGPT reasoning and literature initially collapse to the same rank

The broad Alpha inventory currently contains one comparable global cross-asset rank source: H1 pooled RS20/H20. H1 rates/FX is restricted to RGBI vs CNY/RUB and cannot become a second global vote. H3-A, H3-B/C4 and P5 estimate different objects. Both ChatGPT proposals therefore initially produce the same global RS20 ordering. The literature proposal's Borda score with K=1 is mathematically identical to that source's percentile rank. Their difference is governance/evaluation discipline, not current instrument ordering.

### B. Qwen is the cleanest controlled challenger

H1 gives a direct empirical reason to test RS20 at H20. The frozen benchmark uses RS60 at H20, while H1 treated RS60 as descriptive. Qwen isolates that mismatch and retains MOM60. It should be the first candidate implementation because its result is easiest to interpret.

### C. Owner architecture tests composition, not the modules again

Do not rerun H1, H3-A or H3-B/C4 as broad research exercises. Reuse their saved research outputs and test only the new decision composition. The necessary work is interface validation and candidate evaluation, not another source-level experiment.

### D. U10 is the primary evidence universe; U7 is strict sensitivity

H1 pooled RS20 was tested on U10. U7 removes three vendor-continuous commodity series and is a useful robustness sensitivity, but it is not the same tested H1 cross-section. Any U7-only RS re-ranking is a new sensitivity specification.

### E. Sizing remains downstream

Markowitz applies after a Selector produces its eligible set. It cannot repair weak ranking or prove Selector quality. Compare ranking before sizing, then compare sizing separately on the same selected sets and cost assumptions.

## 6. Common implementation/evaluation requirements

- Use only saved research outputs and source contracts; no new external predictor/data source.
- Apply the common 00:05 UTC PIT boundary, freshness and continuity rules.
- T2 is primary; H20 primary and H5 secondary.
- U10 is primary; U7 is strict robustness with explicit universe definition.
- Use identical date/instrument intersections and missingness accounting.
- Report Rank IC/rank loss, T2 tercile metrics, top-1/top-3 regret, selected-group outcomes, coverage, abstention, temporal stability, concentration and dependence-aware paired uncertainty.
- Compare selective proposals at matched coverage and show coverage beside conditional metrics.
- Correct multiplicity across the complete predeclared candidate family.
- Do not use Oracle hindsight outcomes as decision inputs.
- Keep ranking and Markowitz sizing separate.
- Reuse exact H3-A OOS probabilities and C4/H3-B EWMA-derived VaR outputs; do not refit, retune or silently substitute.
- Preserve the vendor-continuous caveat for Brent, Gold and Copper.

## 7. Pre-implementation closure gates

**Qwen**
1. Reconcile the co-primary promotion rule.
2. Define what the high Spearman threshold is intended to establish; add top-k membership/regret diagnostics.
3. Separate required provenance from optional annotation availability.

**Owner**
1. Freeze VaR sign/ranking, ties, bucket cutoffs and fewer-than-2N behavior.
2. Decide treatment of the U7 middle instrument.
3. Freeze RS TOP/BOTTOM N and tie handling.
4. Freeze U7 RS universe semantics.
5. Freeze missing/stale VaR and H3-A output behavior.
6. Confirm same-horizon mapping and class-threshold equality behavior.
7. Freeze output contract and selection-coverage reporting.

**ChatGPT reasoning/literature**
1. Reconcile source permissions with Stage I register.
2. Specify whether local rates/FX is in scope; it cannot affect global ordering.
3. Keep the literature ensemble dormant until a second comparable admitted global Alpha source exists.
4. Make conditional/selective evaluation metrics fixed before testing; do not tune thresholds on the full sample.

## 8. Recommendation

Do not vote or merge. Preserve all four as separate proposal artifacts.

Recommended test order, not a ranking of authors:
1. **Qwen R1** — smallest controlled challenger.
2. **ChatGPT reasoning** — low-complexity RS20 plus typed evidence/provenance control.
3. **ChatGPT literature** — same initial rank as reasoning, useful as evaluation/governance challenger; do not implement a fake ensemble.
4. **Owner architecture** — most novel; implement only after branch/bucket/RS rules are frozen, with predeclared component ablations.

This order reflects attribution and engineering risk, not presumed performance. No candidate is promoted. Dual Momentum remains the fallback if none passes the common comparison gate.

## 9. Final status

- Four first-version submissions are recorded and frozen as received.
- Cross-review is complete at design level.
- The owner architecture is explicitly recognized as a new composition; its component studies are not prior validation of the sequence.
- No implementation, code, tests, empirical run, source admission change or winner selection has occurred.
