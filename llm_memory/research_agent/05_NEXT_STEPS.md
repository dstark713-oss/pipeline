# Research Agent — Next Steps

## Current stage: Stage 06 — DM-002 research design

RC-001 Parts 1 and 2 have been reviewed. The user decided that the next step is to research DM-002, the third hypothesis in the first-priority sequence, before transitioning to model development.

### Completed research context

**DM-001**
- Primary cross-sectional association test and the bounded F1/F2/F5 applicability review are complete.
- DM-001 is paused by user decision, not accepted or rejected.
- Preliminary in-sample association was concentrated in long formation windows. No OOS predictive validity, causal mechanism, alpha, or economic value has been established.
- Do not reopen DM-001 checks without a concrete new reason or explicit user request.

**RC-001 Part 1 — past/future realized-volatility rank association**
- All nine predeclared formation/horizon combinations (L=20/60/120; H=5/20/60) have positive mean daily cross-sectional Spearman ICs, approximately 0.337–0.496.
- All nine bootstrap confidence intervals are above zero and all nine BH-adjusted p-values are significant in the corrected calendar-preserving inference run.
- Past-RV quintiles show a strong ordering in future-RV outcomes. For 60/60, the frequency of landing in the daily top future-RV quintile rises from 6.54% in past-RV Q1 to 47.57% in Q5.
- This is evidence of a strong cross-sectional ranking regularity, not a calibrated absolute forecast for an individual security and not yet a predictive model.

**RC-001 Part 2 — historical portfolio application diagnostic**
- Corrected user run reports complete paths and 100% valid-day coverage for all 27 variants.
- At H=20, the unfiltered baseline has CAGR 3.34%, annualized volatility 25.85%, MDD -79.91%. Excluding the highest-RV 20% and leaving released capital in zero-yield cash gives CAGR 4.68%, volatility 18.81%, MDD -68.30%. Excluding 40% into cash gives CAGR 3.62%, volatility 13.02%, MDD -52.07%.
- At H=60, baseline CAGR is 2.02% and MDD -78.00%; excluding 20% into cash gives CAGR 3.72% and MDD -66.50%.
- At H=5, excluding 20% into cash reduces risk but also lowers CAGR versus baseline.
- Redistribution variants do not show the same convincing drawdown improvement. Cash and redistribution must remain distinct interpretations.
- These are historical gross comparative metrics, not statistical tests of performance differences and not a validated allocation rule. Cash earns zero in this experiment; no transaction costs or slippage are charged.
- The report records 171 inferred terminal-disappearance events. The 60-session no-later-quote rule is a proxy, not an authoritative MOEX delisting feed. Individual event CSV was not available in GitHub; user considers the report sufficient for the current conclusion. Do not turn this into an open-ended audit task.

### Next task: DM-002 — activity and future relative returns

Prepare a formal research design for user approval. Do not implement code until the design is explicitly approved.

Core question: does unusual trading activity relative to an instrument's own history contain information about future cross-sectional relative returns, incremental to past relative returns and relevant risk/size-liquidity controls?

Design principles to consider in the proposal:
- PIT TOP50 eligibility at formation date.
- Value as the primary activity measure; raw Volume only as a secondary diagnostic, since cross-security raw volume levels are not directly comparable.
- Normalize activity against each instrument's own trailing history (candidate robust baseline: rolling median and MAD); define exact windows and availability rules in the design.
- Formation/activity windows and return horizons should be predeclared; candidate horizons 5/20/60 sessions.
- Two-sided primary hypothesis unless a directional mechanism is justified and frozen before seeing results. High activity may reflect either information incorporation or overextension/liquidation.
- Daily cross-sectional Spearman Rank IC and Q5-Q1 future relative-return spread, with clearly defined sign conventions.
- Test incremental information conditional on past relative returns (DM-001) and relevant volatility and size/liquidity controls.
- Preserve calendar spacing for HAC/block-bootstrap inference; predeclare the multiple-testing family and BH correction.
- Include broad-period stability as a diagnostic, not as a substitute for independent out-of-sample validation.
- No ML, portfolio simulation, threshold optimization, parameter search, or trading/allocation rules in this hypothesis test.

After DM-002 is completed and interpreted, the user currently expects to transition to model research. Do not automatically start DM-004, RC-002, DM-003, or RC-003. Revisit the remaining hypotheses only if DM-002 or the model-design gap provides a concrete reason.

## Operating gate

1. Propose the DM-002 design and explain the methodological choices.
2. Wait for explicit user approval.
3. Only then implement code/docs.
4. User runs locally and pushes outputs.
5. Inspect actual outputs, interpret evidence and update journal/next steps.
