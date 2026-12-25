# Stage III — Deterministic Selector: design brief

**Status:** owner-approved research direction, 2026-12-25. This document freezes the comparison framework and independent-proposal process. The common Dual Momentum arithmetic and separate Markowitz sizing benchmark are frozen in [Stage III Baseline Contract](selector_stage_iii_baseline_contract.md). Proposal-specific admission rules and scores remain to be independently specified and reviewed. No production code is authorized by this brief.

## 1. Purpose

Build and compare deterministic Selector candidates before moving to learned models. The first requirement is not to invent a clever rule system; it is to establish whether any rule system adds value over a deliberately simple Dual Momentum baseline.

The selected target is **T2**, with **H20 primary** and **H5 secondary**. T2 is a three-class cross-sectional future-return target. Oracle's realized top tercile is a hindsight reference, not an achievable benchmark. Every implementable Selector must use only information available at its decision time.

## 2. Mandatory Selector baseline: Dual Momentum

The exact arithmetic is frozen in [Stage III Baseline Contract](selector_stage_iii_baseline_contract.md). The shorthand means relative-strength ranking **plus** an absolute-momentum gate, not addition of two raw values.

| Target horizon | Lookback | Relative-strength input | Absolute-momentum gate |
|---|---:|---|---|
| H5 | 20 usable observations | Cross-sectional percentile rank of trailing cumulative log return | Same trailing cumulative log return must be strictly positive |
| H20 | 60 usable observations | Cross-sectional percentile rank of trailing cumulative log return | Same trailing cumulative log return must be strictly positive |

The existing H1 RS20 and H4 MOM20 implementations use the same trailing cumulative log-return quantity. Raw addition would double-count the same signal. The frozen Dual Momentum baseline therefore uses:
- RS to order the fixed ten-instrument cross-section;
- MOM to determine whether an instrument clears the zero-return absolute hurdle;
- no positive-momentum candidates means abstention / cash.

A complete valid ten-instrument cross-section, the canonical 00:05 UTC PIT boundary, three-calendar-day maximum source age, continuity rules, average-rank ties and missingness behavior are frozen in the linked contract. The baseline emits both the full RS diagnostic ordering and the positive-momentum selectable subset.

## 2.1. Separate sizing baseline: Dual Momentum + Markowitz

The exact sizing benchmark is also frozen in the [Stage III Baseline Contract](selector_stage_iii_baseline_contract.md). It is a constrained minimum-variance Markowitz point on the efficient frontier:
- expected returns are annualized trailing cumulative log returns from the same 20/60-observation Dual Momentum lookback;
- covariance is estimated from up to 104 weekly as-of log-return vectors, with at least 52 listwise-complete vectors and Ledoit–Wolf shrinkage;
- minimize annualized portfolio variance subject to expected return no lower than the equal-weight Dual Momentum basket;
- long-only, fully invested among eligible names, no leverage, with a fixed concentration cap;
- equal-weight fallback for insufficient covariance history or optimizer failure; 100% cash when no instrument passes the absolute-momentum gate.

The return floor is anchored to the equal-weight basket, avoiding an arbitrary risk-aversion coefficient. Sizing remains a separate evaluation layer and cannot change Selector ranking quality. No implementation is authorized until all four independent proposals have been frozen and reviewed.

## 3. Four independent deterministic proposals

The owner described “three versions” but enumerated four distinct authorship/method sources. The process therefore contains **four independent proposals**:

1. **ChatGPT — reasoning-based:** a rule architecture developed from explicit reasoning about the admitted evidence contracts, their semantics and failure modes.
2. **ChatGPT — literature-based:** a separate architecture derived from relevant scientific and practitioner research. It must include an evidence synthesis, methods, limitations and citations. It must not be a rephrasing of the reasoning-based proposal or an appeal to OpenAI/model-internal preferences.
3. **Qwen:** an independently generated rule architecture, preserving its own source attribution and rationale.
4. **Owner proposal:** the owner's independently specified rule architecture.

Each proposal is written and frozen independently before cross-review. No proposal is allowed to see or tune itself to the detailed rules of another proposal before its first version is frozen. The proposals are not votes and must not be averaged or merged by default.

Each must specify:
- source permissions: nominate / constrain / inform;
- admission and rejection sequence;
- Alpha, State, Risk and Dependence roles;
- conflict resolution and source dependency handling;
- missing, stale, invalid or contradictory evidence behavior;
- abstention and no-selection conditions;
- exact ranking/output contract;
- rationale and falsifiable expectations.

All proposals use the same Stage I admitted/conditional/quarantine source register and the same point-in-time information boundary. A source's inclusion in a proposal does not promote its Stage I admission status.

## 4. Comparison protocol and statistical significance

Dual Momentum is the mandatory Selector baseline. Compare every proposal on identical decision dates, common instrument cross-sections, horizons and T2 labels. H20 is primary; H5 is secondary. U10 is primary; U7 is strict robustness sensitivity.

This is a statistical ranking/selection evaluation. **Do not use Sharpe, CAGR, MDD, portfolio volatility or other portfolio-performance metrics to promote a Selector.** Sizing is evaluated separately and cannot affect Selector ranking quality.

### 4.1 Ranking track

For candidates that emit a full ordering, calculate per-date Spearman Rank IC between the emitted cross-sectional order and realized T2 ordinal outcome (tercile order). The effect is the paired date-level difference versus Dual Momentum. H20 is the primary horizon; H5 is secondary.

### 4.2 Selection track

For every candidate, and especially variable-size selectors, evaluate:
- mean realized T2 ordinal class among selected instruments;
- top-tercile precision and enrichment relative to the unconditional 1/3 reference rate;
- selected versus non-selected T2 class difference;
- Top-1 / Top-3 hit rate and regret where a full rank exists.

Compare candidate and baseline at matched per-date selection count wherever possible. Always report native selection count, coverage and abstention as well. A higher conditional hit rate obtained solely by selecting fewer instruments is not evidence of improvement at unmatched coverage.

Always report selection count and coverage beside conditional metrics. A higher hit rate obtained solely by selecting fewer instruments is not evidence of improvement unless the comparison is matched on coverage.

### 4.3 Paired inference and multiplicity

- Treat decision dates as the inference unit; instrument rows are not independent observations.
- Preserve overlapping target windows with paired moving-block bootstrap, using block lengths aligned to H20/H5 horizon overlap. Do not use IID row bootstrap or random row splits.
- Candidate and baseline must use the same date/instrument intersections. Variable-coverage candidates receive both native-coverage and matched-coverage results.
- Freeze the complete family of candidates, component ablations, horizons and confirmatory endpoints before running comparisons.
- Apply Holm family-wise correction to confirmatory tests. Use two-sided family-wise adjusted alpha 0.05. Report paired effect sizes and confidence intervals alongside adjusted p-values.
- Secondary and exploratory metrics cannot silently replace a failed primary endpoint.

### 4.4 Owner architecture attribution

For the VaR → H3-A → RS composition, evaluate the complete rule and predeclared VaR-only, H3-A-only and RS-only ablations. The test is whether the composition adds statistically significant T2 ranking/selection information over Dual Momentum and over its individual components, not whether its component modules were individually successful in earlier research.

### 4.5 Evidence and interpretation constraints

Use only saved research outputs and source contracts. Reuse the existing H3-A OOS class/probability and H3-B/C4 EWMA-derived VaR outputs; do not refit, retune or substitute them. The owner U7 3+4 split is a new robustness sensitivity; it is not retroactively attributed to H1's U10 RS20 evidence. Oracle hindsight outcomes are never decision inputs.

A proposal is not promoted by an isolated unadjusted p-value or a single secondary metric. If the primary confirmatory comparison does not pass, retain Dual Momentum as the baseline.

## 5. Separate sizing baseline

Sizing is evaluated separately from Selector. The initial benchmark is **Dual Momentum signal + constrained Markowitz minimum-variance allocation**.

The exact formula is frozen in [Stage III Baseline Contract](selector_stage_iii_baseline_contract.md):
- expected return: annualized trailing cumulative log return from the same L=20/60 Dual Momentum lookback;
- covariance: Ledoit–Wolf shrinkage of up to 104 weekly as-of return vectors, with at least 52 listwise-complete vectors;
- objective: minimize annualized variance subject to expected return no lower than the equal-weight Dual Momentum basket;
- constraints: long-only, fully invested among eligible names, no leverage, fixed concentration cap;
- fallback: equal weights when covariance history is insufficient or the optimizer fails; 100% cash when no instrument passes the absolute-momentum gate.

This is a fixed research benchmark, not a recovered owner-specific formula and not a live allocation rule. It avoids an arbitrary risk-aversion coefficient by anchoring the efficient-frontier point to the equal-weight Dual Momentum return estimate. Sizing remains separate and cannot change Selector ranking quality.

## 6. Sequence and gates

1. Common Dual Momentum and Markowitz baseline arithmetic is frozen in the linked baseline contract.
2. Produce four independent deterministic proposals and freeze their first versions.
3. Review each proposal for point-in-time validity, semantic correctness, source permissions and operational completeness.
4. Reconcile interfaces without changing the common baseline opportunistically.
5. Implement comparable candidates only after all four first versions and the review are frozen.
6. Evaluate every candidate against the same Dual Momentum baseline.
7. Select no winner unless the predeclared comparative gate is passed.
8. Only then proceed to learned Selector challengers under the same baseline contract.

The detailed sizing formula is a prerequisite for the later Sizing stage, not a reason to delay deterministic Selector design.

## 7. Non-goals

- No new generic data audit or broad EDA.
- No changes to the Stage I source admission register by implication.
- No automatic majority vote or ensemble of the four proposals.
- No use of hindsight Oracle outcomes as live decision inputs.
- No implementation or tuning before the proposal and baseline contracts are frozen.
- No conflation of Selector ranking with portfolio sizing.


## 8. Independent Stage III proposal artifacts

The first two independently authored submissions are recorded separately:
- [ChatGPT reasoning-based proposal](selector_stage_iii_chatgpt_reasoning_proposal.md)
- [ChatGPT literature-grounded proposal](selector_stage_iii_chatgpt_literature_proposal.md)

The blind [Qwen independent-proposal prompt](../../prompts/selector_stage_iii_qwen_independent_prompt.md) is prepared separately. It contains the common task, benchmark and evidence contract, but none of the other proposals. The owner proposal is intentionally pending and must be submitted last, before cross-review.

These documents are proposal artifacts only. They do not authorize implementation, modify Stage I source admission, freeze the Dual Momentum arithmetic, or settle Markowitz sizing.


## 9. Four proposals recorded and cross-reviewed (2026-12-25)

The four first versions and their design-level comparative review are committed:
- [ChatGPT reasoning](selector_stage_iii_chatgpt_reasoning_proposal.md)
- [ChatGPT literature](selector_stage_iii_chatgpt_literature_proposal.md)
- [Qwen](selector_stage_iii_qwen_proposal.md)
- [Owner](selector_stage_iii_owner_proposal.md)
- [Comparative review](selector_stage_iii_comparative_review.md)

Recovered source mapping: H1 pooled RS20 was tested independently on full U10; H3-A is the existing pooled OOS volatility-state Logistic Regression; C4 EWMA-Gaussian VaR reuses H3-B EWMA(0.94). The owner’s VaR → H3-A → RS composition is new and has not been empirically tested.

Cross-review is complete at design level. Qwen is the smallest controlled H20 challenger; the two ChatGPT proposals initially collapse to the same H1 RS20 global order; the owner proposal is the most novel and needs additional deterministic interface rules. No winner or source promotion is declared. Implementation remains blocked by the specific closure gates in the comparative review.
