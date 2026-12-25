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

No winner can be selected from design arguments. Existing component evidence supports testing the links, not assuming the combined decision rule works. The owner branch/group rules are clarified below; the next useful comparison is statistical significance on T2, not another dataset audit.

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
| Main distinction / remaining issue | Same H1 RS20 global order; typed evidence-role framing | Same initial order; evaluation/governance framing, ensemble dormant | Single controlled H20 RS60 → RS20 challenger; no branch ambiguity | New conditional composition; group split now explicit; empirical interaction remains untested |

## 4. Critical assessment

### ChatGPT reasoning-based

**Strengths:** clean Alpha/State/Risk/Dependence separation; no numeric mixing of unlike estimands; low degrees of freedom; explicit abstention.

**Weaknesses:** its ranking output is effectively H1 RS20, not a new ranking mechanism unless eligibility/constraints change the selected set. H3-A does not condition selection. C4 VaR and H3-B are dependent views; any hard constraint needs a separately frozen threshold and statistical test. Its permission map does not itself change Stage I status; the canonical register remains authoritative. No separate permission audit is a blocker absent a concrete conflict.

**Assessment:** strongest low-complexity control architecture; likely an H1-RS20 reference with audit metadata rather than a distinct new selector.

### ChatGPT literature-based

**Strengths:** combines only comparable Alpha estimands; recognizes that one global Alpha source cannot support a meaningful ensemble; emphasizes matched coverage, selective-risk analysis, conditional predictive ability and multiplicity; treats H3-B/C4 as dependent.

**Weaknesses:** Borda/shrinkage is dormant with one eligible global Alpha source and must not be implemented as a nominal ensemble. The L0-L4 ladder partly duplicates other proposal tracks. Conditional predictive-ability testing is a research procedure, not itself a deterministic live-time rule. Selection thresholds and promotion gates need exact operational definitions.

**Assessment:** strongest evaluation discipline, but not currently a distinct ranking candidate. Its practical initial output is also H1 RS20 plus sidecars.

### Qwen

**Strengths:** one-variable H20 change (RS60 → RS20) with MOM60 unchanged; directly anchored in H1 evidence; H5 remains untouched; easiest to implement, attribute and falsify.

**Weaknesses:** RS20 ordering + MOM60 eligibility is a hybrid lookback, which is coherent because the roles differ and is explicit in the proposal. The saved proposal does not contain a contradictory promotion rule or a high-Spearman cutoff; those concerns are withdrawn. Top-k outcomes will be measured under the common comparison framework. Optional annotation availability must not be confused with mandatory decision-path provenance. Rates/FX authority must not expand by implication.

**Assessment:** best first challenger for a clean test of H1 RS20 against the frozen RS60 baseline; highest attribution clarity and lowest implementation risk.

### Owner-authored

**Strengths:** genuinely new architecture, not a parameter tweak; composes risk, volatility-state probability and relative strength; uses the existing classifier's correct target rather than price direction; permits variable holdings and no-trade; supports component ablations.

**Clarified branch and group rules:**
- Sort EWMA-Gaussian VaR by positive forecast loss magnitude, ascending from lowest risk to highest risk.
- U10 partitions exhaustively into TOP5/BOTTOM5.
- U7 partitions exhaustively into TOP3/BOTTOM4. The fourth-through-seventh names are BOTTOM4; there is no unassigned middle name.
- RS checks use the same universe-specific split: U10 TOP5/BOTTOM5; U7 TOP3/BOTTOM4. TOP selects, BOTTOM rejects.
- H5 decisions use saved H5 VaR and H3-A outputs; H20 decisions use saved H20 outputs.
- The existing H3-A OOS class at threshold 0.5 is used as supplied.

**Remaining methodological qualification:** H1 RS20's confirmatory evidence is U10/H20. U7-only RS re-ranking is a robustness sensitivity, not a result already established by H1. C4 EWMA-Gaussian remains an architectural candidate rather than a proven tail-risk advantage. The owner's full conditional composition remains untested and must be compared with component ablations and the mandatory baseline.

**Assessment:** highest research upside and complexity, but the branch logic and group boundaries are now sufficiently specified for a testable design. Do not reopen data audits or invent further interface gates without a demonstrated defect.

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

## 6. Statistical evaluation framework

Selector comparison is a statistical ranking/selection test, not a portfolio-performance contest. Do not use Sharpe, CAGR, MDD, portfolio volatility, or other strategy-level performance metrics to decide whether a Selector passes.

**Two predeclared evaluation tracks (H20 primary in both):**

1. **Ranking track** for candidates that emit a full ordering (Dual Momentum, Qwen and the rank-first ChatGPT variants): per-date Spearman Rank IC between the emitted cross-sectional order and realized T2 ordinal outcome. The effect is the paired date-level difference versus Dual Momentum.
2. **Selection track** for every candidate, and especially the owner's variable-size selector: mean realized T2 ordinal class among selected instruments and top-tercile precision. Compare candidate and baseline at matched per-date selection count wherever possible; also report native coverage and abstention. Top-tercile enrichment is measured against the unconditional 1/3 reference rate.

Additional diagnostics are selected-set versus non-selected-set T2 class difference and, for rank-producing candidates, Top-1 / Top-3 hit rate and regret.
- Report selection count and coverage alongside every conditional metric. A higher conditional hit rate caused only by selecting fewer instruments is not an improvement at unmatched coverage.

H5 is secondary robustness, not a second primary endpoint. U10 is primary; U7 is strict sensitivity. The owner U7 3+4 split is a new sensitivity specification, not a previously tested H1 result.

**Inference:**
- Use paired date-level inference; instrument rows are not independent observations.
- Preserve overlapping H20/H5 target windows with a moving-block bootstrap whose block length is aligned to the relevant horizon. Do not use IID row bootstrap or random row splits.
- Use the same date/instrument intersections for candidate and baseline. For variable-coverage candidates, report both native-coverage results and matched-coverage comparisons.
- Predeclare the full family of candidates, ablations, horizons and primary/secondary endpoints. Apply Holm family-wise correction to confirmatory comparisons; label all remaining analyses exploratory.
- Use two-sided tests at family-wise adjusted alpha 0.05. Statistical evidence is assessed from the paired effect and its confidence interval, not from an isolated unadjusted p-value.
- For the owner architecture, include VaR-only, H3-A-only and RS-only ablations so any significant gain can be attributed to the composition rather than assumed from the components.

**Common evidence constraints:**
- Use only saved research outputs and source contracts; no new external predictor/data source.
- Apply the common 00:05 UTC PIT boundary and the saved module outputs. Do not refit, retune or silently substitute H3-A, H3-B or C4.
- T2 is primary; H20 primary and H5 secondary.
- U10 primary; U7 strict robustness with explicit 3+4 partitions.
- Never use Oracle hindsight outcomes as decision inputs.
- Keep ranking and Markowitz sizing separate. Sizing is not part of Selector significance testing.

## 7. Remaining design status

**Qwen:** the frozen proposal is a narrow H20 ordering challenger (RS60 → RS20, MOM60 unchanged); H5 is unchanged. No additional branch-logic clarification is required. Its result will be judged under the common statistical framework above.

**Owner:** VaR and RS partitions are now explicit: U10 5+5, U7 3+4; both use ascending positive loss magnitude / descending risk order, with TOP selecting and BOTTOM rejecting in the RS-check path. H5/H20 use their matching saved module outputs. The composition is ready for implementation design once the common output contract and statistical test family are carried into the implementation plan.

**ChatGPT reasoning/literature:** both proposals initially reduce to the same global H1 pooled RS20 order. Their source-role descriptions are proposal-level interpretations, not Stage I admission changes. The canonical Stage I status remains authoritative; no separate source-admission exercise is required unless a concrete proposed decision-path use contradicts that register. Rates/FX remains restricted to RGBI/CNY-RUB. The literature ensemble remains dormant until a second comparable admitted global Alpha source exists.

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
