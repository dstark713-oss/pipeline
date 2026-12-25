# Stage III — ChatGPT reasoning-based deterministic Selector proposal

**Authoring track:** ChatGPT reasoning-based (Proposal 1 of 4)  
**Status:** independent proposal for review; not approved, frozen for implementation, or tested.  
**Scope:** deterministic Selector only. Portfolio sizing and Markowitz are explicitly out of scope.

## 1. Design thesis

Use a **rank-first, evidence-gated decision tree**. The Selector should not pretend that every retained research source is a vote for the same quantity. It should first establish whether a candidate instrument is eligible, then let the only broadly admitted Alpha source nominate the relative ordering, and finally apply narrowly scoped constraints. If the evidence cannot support a decision, the system abstains rather than manufacturing a total order.

This is deliberately less ambitious than a universal weighted score. The current source set does not contain several independent, validated Alpha forecasts, and the risk/state/dependence modules estimate different objects.

## 2. Target and operating boundary

- Primary target: T2 cross-sectional future-return tercile classification.
- Primary horizon: H20. H5 is secondary robustness.
- Decision timestamp: 00:05 UTC on date D; use only observations and module outputs available strictly by that timestamp.
- Every input must carry source/version, as-of time, available-at time, horizon, validity and provenance.
- No hindsight Oracle value, future label, in-sample fitted output or post-decision data may enter the decision path.
- The fixed research universe remains IMOEX, RGBI, CNY/RUB, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold and Copper. CNYRUBF/IMOEXF are volume-only and never candidates.

## 3. Source permissions

| Source | Role in this proposal | Permission | Decision treatment |
|---|---|---|---|
| H1 pooled inter-class RS20 / H20 | Alpha / relative ordering | **NOMINATE** | Primary cross-asset ordering input, subject to its Stage I status and exact output contract. |
| H1 intra-class rates_fx RS20 / H20 | Restricted Alpha | **NOMINATE, restricted** | May nominate only within the predeclared RGBI vs CNY/RUB pair. Never a general cross-asset tie-breaker. |
| H3-A volatility-state classification | State | **INFORM** initially | State annotation only. No hard gate until calibration, state meaning and incremental conditional utility are established. |
| H3-B EWMA(0.94) volatility | Risk | **CONSTRAIN, limited** | Risk annotation and explicit data-quality/exception flag. No directional rank contribution. A hard veto requires a separately frozen risk threshold and evidence. |
| C4 EWMA-Gaussian marginal VaR | Risk, derived from H3-B | **INFORM** | Reporting only. It is not an independent risk vote or a second confirmation. |
| P5 NASDAQ100 / S&P500 correlation persistence | Dependence | **CONSTRAIN, pair-specific** | Flag the pair as potentially redundant for downstream interpretation. It cannot change either instrument's Alpha rank or create a market-wide veto. |
| Four EDA-States local survivors | State research candidates | **QUARANTINE** | No decision authority. |
| EDA-derived feature pool | Research pool | **QUARANTINE** | No decision authority until individual features are admitted and shown to add information. |
| Rejected, killed, deferred or unavailable sources | None | **EXCLUDE / ABSTAIN** | No resurrection through indirect use or relabeling. |

The table is a proposed permission map, not a change to the Stage I admission register. If the canonical register marks an input conditional, quarantined or rejected, that status remains binding.

## 4. Decision sequence

### Gate 0 — Contract and PIT validity

For each source record, verify:
1. exact instrument and horizon match;
2. `available_at <= decision_timestamp`;
3. source version and lineage are known;
4. source-specific freshness and continuity conditions pass;
5. the value is finite and conforms to its declared type/unit.

A failed required contract produces an explicit invalid reason. Do not repair it with forward fill, zero substitution, inferred timestamps or a different horizon.

### Gate 1 — Candidate eligibility

Build the eligible cross-section from the fixed universe using the canonical PIT and freshness rules. Keep unavailable instruments visible in the output with reason codes. Do not silently shrink the universe and then compare its ranks with a different cross-section.

### Gate 2 — Alpha nomination

For H20, use the admitted H1 pooled inter-class RS20 output as the primary nomination order. H1's tested signal is trailing cumulative log return over 20 usable observations, with its own continuity and freshness contract. It is a relative ordering signal, not an absolute expected-return estimate.

For H5, retain the same architecture only as a secondary evaluation candidate. Do not infer H5 authority from the H20 result.

The rates/FX intra-class signal is used only when the decision is explicitly restricted to RGBI versus CNY/RUB and its own complete pairwise eligibility conditions pass. It does not modify the global rank.

### Gate 3 — State and risk interpretation

H3-A and H3-B do not nominate. H3-A may annotate the state and expose whether a candidate's historical evidence is conditional on a volatility state. Until its calibration and conditional utility are established, it cannot switch the nomination rule.

H3-B may annotate risk scale and trigger a data-quality or extreme-risk review flag. It must not be converted into a directional score. No hard numeric threshold is proposed here because none is currently frozen by the admitted evidence. C4 adds no independent authority because it is derived from H3-B.

### Gate 4 — Dependence handling

P5 is restricted to the NASDAQ100 / S&P500 pair. It records that the two nominations may not represent independent exposures. It does not change their separate cross-sectional Alpha ranks. The deterministic Selector emits a pair-dependence warning for downstream Sizing; it does not invent a covariance estimate from the P5 persistence statistic.

### Gate 5 — Output / abstention

Return:
- the complete eligible cross-section and its Alpha order;
- each source's permission, validity and contribution;
- risk/state/dependence annotations;
- explicit conflict and missingness records;
- a decision status: `RANKED`, `PARTIAL`, or `ABSTAINED`;
- machine-readable reason codes.

Abstain from a definitive ranking when the primary Alpha source is unavailable/invalid, the cross-section violates its frozen completeness rule, or a required PIT/lineage check fails. Do not let a secondary source silently replace the primary source.

## 5. Tie handling

- Use the source's native rank/tie semantics.
- Preserve exact ties as ties; never use ticker order, file order or arbitrary numeric jitter.
- If the output contract requires a serialized list, include a shared rank and a stable display order separately. Display order is not evidence.
- A missing Alpha value is not a bottom rank. It is unavailable.

## 6. Expected strengths and failure modes

**Expected strengths**
- Low degrees of freedom and low risk of overfitting.
- Clear separation between relative Alpha, State, Risk and Dependence.
- Strong auditability and explicit abstention.
- Direct compatibility with the current evidence register without promoting EDA candidates.

**Known weaknesses**
- The system may frequently return a ranking close to H1 RS20 or abstain.
- It cannot discover nonlinear conditional Alpha with the current deterministic rules.
- The risk/dependence annotations may have no measurable incremental value.
- H1's historical forward-origin evidence is not an untouched holdout and must not be overstated.

## 7. Falsifiable expectations

1. The proposal should never produce a materially different global Alpha order from H1 pooled RS20 unless a declared eligibility rule changes the candidate set.
2. State/risk/dependence annotations should improve interpretation or downstream constraint quality without being mistaken for ranking skill.
3. If the added gates reduce coverage without improving predeclared T2 ranking/selection metrics or stability, the simpler H1 order is preferable.
4. If the proposal cannot beat the mandatory Dual Momentum baseline on the frozen common sample, it is not promoted, even if its architecture is easier to explain.

## 8. Comparison and implementation boundary

Compare against the mandatory baseline on identical decision dates, eligible instruments, H20/H5 targets, PIT availability and missingness. Use the same evaluation code, matched-sample metrics, uncertainty, temporal stability, concentration, abstention and multiplicity treatment as every other proposal.

The baseline labels are H5: RS20 + MOM20; H20: RS60 + MOM60. Their exact source definitions, scale, aggregation and tie/missingness contract must be frozen before implementation. This proposal does **not** silently define those arithmetic details.

No code, tests, empirical run, source promotion, risk threshold, sizing rule or Markowitz formula is authorized by this document.
