# Stage III — Deterministic Selector: design brief

**Status:** owner-approved research direction, 2026-12-25. This document freezes the comparison framework and independent-proposal process. It does not yet freeze detailed admission rules, score arithmetic, or the exact Markowitz sizing implementation. No production code is authorized by this brief.

## 1. Purpose

Build and compare deterministic Selector candidates before moving to learned models. The first requirement is not to invent a clever rule system; it is to establish whether any rule system adds value over a deliberately simple Dual Momentum baseline.

The selected target is **T2**, with **H20 primary** and **H5 secondary**. T2 is a three-class cross-sectional future-return target. Oracle's realized top tercile is a hindsight reference, not an achievable benchmark. Every implementable Selector must use only information available at its decision time.

## 2. Mandatory Selector baseline: Dual Momentum

The same simple baseline is used against every deterministic proposal and every later Selector family:

| Target horizon | Relative-strength input | Absolute/time-series momentum input |
|---|---|---|
| H5 | RS20 | MOM20 |
| H20 | RS60 | MOM60 |

Conceptual baseline:
- H5 score is formed from RS20 + MOM20.
- H20 score is formed from RS60 + MOM60.
- The baseline is intentionally simple and has no State/Risk/Dependence gating or conditional rule tree unless required by the frozen baseline definition.

### 2.1. Baseline contract that must be frozen before implementation

The labels above identify the intended signal pair, not yet a complete arithmetic specification. Before coding, record:
- exact RS20/RS60 source, meaning, sign and scale;
- exact MOM20/MOM60 return definition, price convention and sign;
- whether the two inputs are ranks, standardized values, binary gates or raw values;
- exact aggregation rule and tie handling;
- missing-data and stale-observation behavior;
- eligible universe and decision timestamp.

**Important:** do not add raw RS and raw momentum values unless their scales are made commensurable. Relative-strength ranks and absolute returns are not automatically additive. A transparent rank-based combination or a separately justified absolute-momentum gate may be appropriate, but the choice must be frozen rather than silently assumed.

Baseline outputs must include a ranked instrument list and an explicit no-signal/insufficient-data outcome. The implementation is versioned and immutable during a comparison family.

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

## 4. Comparison protocol

Dual Momentum is the mandatory baseline. Every deterministic proposal must be compared against it on:
- identical decision dates, eligible instruments and horizons;
- identical point-in-time feature availability and missingness rules;
- the frozen T2 target;
- identical evaluation code and metric definitions;
- common-sample paired comparisons.

Primary horizon: H20. Secondary robustness horizon: H5.

The evaluation must cover:
- T2 ranking quality, including rank-sensitive metrics and top-k selection regret;
- selected-group realized outcome and cross-sectional spread, clearly distinguished from predictive metrics;
- coverage, abstention and no-selection frequency;
- stability across chronological periods and market regimes;
- concentration and sensitivity to individual instruments;
- risk/downside diagnostics, without turning T4 into the target or default overlay;
- incremental value over Dual Momentum, with dependence-aware inference and multiplicity correction across the tested proposal family.

A proposal does not “beat” the baseline merely by winning one cherry-picked metric. The comparison report must show the full metric profile and uncertainty. Any claimed improvement must be statistically defensible, practically material and stable. If no proposal clears the predeclared gate, Dual Momentum remains the benchmark and no deterministic architecture is promoted.

The historical dataset has already been extensively explored. Existing VAL/WF procedures must be respected; no historical segment may be relabelled as untouched independent test data.

## 5. Separate sizing baseline

Sizing is evaluated separately from Selector. The initial sizing benchmark is:

**Dual Momentum signal + Markowitz mean-variance portfolio allocation.**

“Markowitz” is understood here as the mean-variance portfolio framework, not as a fully specified implementation. The exact previously selected formula has not been recovered from the current normative documents. Before sizing implementation, the owner-selected variant must be identified and frozen, including:
- expected-return input derived from the Dual Momentum signal;
- covariance estimator and estimation window;
- optimization objective and risk-aversion parameter or equivalent constraint;
- long/short and position constraints, leverage and gross/net exposure limits;
- treatment of missing covariance, singular matrices and unstable weights;
- rebalance frequency and turnover controls;
- transaction-cost assumptions.

Do not silently substitute an arbitrary textbook optimizer and call it the already selected formula. The sizing baseline is a separate benchmark and does not change the Selector baseline.

## 6. Sequence and gates

1. Freeze the exact Dual Momentum signal arithmetic and eligible universe.
2. Produce four independent deterministic proposals and freeze their first versions.
3. Review each proposal for point-in-time validity, semantic correctness, source permissions and operational completeness.
4. Implement comparable candidates only after their rules are frozen.
5. Evaluate every candidate against the same Dual Momentum baseline.
6. Select no winner unless the predeclared comparative gate is passed.
7. Only then proceed to learned Selector challengers under the same baseline contract.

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
