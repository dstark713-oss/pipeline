# Cumulative decision logic and outcome learning

Status: initialized 2026-12-12. Append-only evidence ledger. This is the canonical cumulative comparison of owner reasoning, independent PM reasoning, consensus, and realized portfolio/benchmark outcomes.

## Purpose

Learn from accumulated decisions and outcomes, not isolated daily PnL. Preserve two independent reasoning streams:
1. Owner logic: the user's stated state interpretation, hypotheses, decision rules, sizing and actions.
2. PM logic: an independently constructed decision tree based on the same information set, without reverse-engineering the owner's proposed weights.

Then record:
3. Agreement before outcome.
4. Disagreement and the exact evidence/rule behind it.
5. Consensus and execution status.
6. Realized outcome over the relevant horizon, with attribution only where data support it.
7. Cumulative lessons, confidence and falsification conditions.

The ledger must never rewrite old forecasts after outcomes. Corrections are appended as dated amendments with links to the original record.

## Measurement rules

- A daily return is a monitoring observation, not a verdict on a long-horizon thesis.
- Compare portfolio, SBMM and SBMX on identical dates, valuation cutoffs and return bases. Record percentage-point differences.
- Track cumulative performance by compounding aligned daily returns, not by adding percentages.
- Adjust portfolio returns for external cash flows when data are available.
- Track peak-to-trough NAV drawdown separately from benchmark-relative return.
- Distinguish target weights, actual NAV weights, futures gross/net notional, margin and cash/collateral. Never substitute one for another.
- Attribute performance to instruments, sleeves and common factors only when actual holdings, weights, fills and aligned prices are available.
- Separate decision quality from outcome luck. Evaluate whether the mechanism, evidence, sizing and risk were reasonable ex ante, then separately record what happened.
- Do not infer a stable cognitive pattern or model edge from one or two observations. Mark early observations as hypotheses requiring repetition.
- Missing data remain explicitly missing. Do not fill gaps with estimates presented as facts.

## Cumulative state at initialization

### Cycle A — decision 2026-12-10; observed result 2026-12-11

**Owner logic available**

- Retain SBER 7.5%; add YDEX toward 5%; hold TATN 5%.
- Close SIBN speculative futures.
- Owner proposed ROSN futures 2.5% NAV gross notional and POSI futures 5.0% NAV gross notional.
- The owner recognized common TATN/ROSN sector/infrastructure risk, while treating POSI/YDEX business-driver correlation as potentially low. The latter was a hypothesis, not a measured correlation.

Source: `docs/portfolio/owner_decision_2026-12-10.md`.

**Independent PM logic available**

- SBER 7.5% hold, no increase.
- YDEX add in stages toward 5%.
- TATN target 3.5% rather than owner's 5%, reflecting common oil/refining/infrastructure risk alongside ROSN.
- Close SIBN.
- ROSN 1.5% gross notional and POSI 1.0% gross notional, with a combined 2.5% speculative overlay ceiling.
- Do not confuse logical business diversification with measured market diversification; POSI/YDEX factor correlations can rise in risk-off conditions.

Source: `docs/portfolio/independent_pm_review_2026-12-10.md`.

**Agreement before outcome**

- Close SIBN speculative exposure.
- Keep SBER without increasing it.
- Treat YDEX as an add candidate, with staged execution.
- Preserve a distinction between the fundamental spot sleeve and speculative futures overlay.
- Do not automatically fill all candidate allocations.

**Disagreement before outcome**

- TATN: owner 5.0%, PM 3.5%.
- ROSN futures: owner 2.5%, PM 1.5%.
- POSI futures: owner 5.0%, PM 1.0%.
- Main PM concern: aggregate risk, common oil/refining infrastructure exposure and futures notional/volatility/liquidity. Owner's larger POSI sizing reflected greater confidence in the opportunity, but no measured correlation or position-level risk result was recorded to settle the dispute.

**Consensus recorded at the time**

- ROSN and POSI futures scaled down to 1.0% gross notional each.
- TATN held at 5.0%.
- YDEX staged add toward 5.0%.
- Other spot candidates T 3.5%, LKOH 1.5%, OZPH 0.75%, BAZA 0.75% were conditional caps, not compulsory purchases.
- Do not use unused reserve merely to fill the target list.
- The consensus/execution artifact reported owner execution in line with consensus, but exact broker fills and realized weights were not reconciled.

Source: `docs/portfolio/daily_reflection_2026-12-11.md` and the dated 10 Dec decision records.

**Observed result on 2026-12-11**

Owner-reported:
- Portfolio: 0.00%.
- SBMM: +0.11%.
- SBMX: -0.64%.
- Portfolio minus SBMM: -0.11 percentage points.
- Portfolio minus SBMX: +0.64 percentage points.

Interpretation:
- Portfolio beat SBMX on this one-day interval and lagged SBMM.
- This is not evidence that the consensus trades were successful or unsuccessful.
- No exact holdings snapshot, broker fills, fees, NAV-weighted attribution or position contributions were supplied. The daily result is unattributed.
- No causal credit or blame is assigned to YDEX, TATN, ROSN, POSI or any other individual decision.

**Cycle A process lesson**

The process preserved dissent and reduced speculative notional at consensus. Measurement remains incomplete: without actual weights and attribution, the return cannot tell us whether the sizing disagreements were resolved correctly. The benchmark comparison is recorded, not converted into a trade rule.

### Cycle B — decision 2026-12-11; outcome pending

**Owner logic preserved**

- Global and local regime both assessed -1; conservative risk stance, with a stated maximum modelled drawdown of 15%.
- Keep the same eight-name research universe.
- Require relative strength for longs in a negative local market.
- Targets: SBER 5.0%, YDEX 7.5%, TATN 5.0%, T 5.0%, LKOH 0%, OZPH 2.5%, BAZA 2.5%; OFZ fund 2.5% conditional on local improvement.
- Close POSI and ROSN futures before the weekend.

Source: `docs/portfolio/daily_pm_decision_2026-12-11.md`, section 2.

**Independent PM logic preserved**

- Global -1 plus local -1 implies capital preservation, not broad deployment.
- The 15% drawdown limit is a ceiling, not a target.
- For new longs under the stated local rule, require RS support; Ridge-only is not substituted for RS.
- Targets: SBER 5.0%, YDEX 2.5%, TATN 5.0%, T 2.5%, LKOH 0%, OZPH 2.5%, BAZA 0%; OFZ fund 0% now, 2.5% conditional after local improvement.
- Close POSI and ROSN futures; verify SIBN remains closed. No replacement speculative trades merely to remain active.
- Independent target: 17.5% equity risk assets, 0% active OFZ, with the remaining 82.5% in the cash-management sleeve.

Source: `docs/portfolio/daily_pm_decision_2026-12-11.md`, sections 3–4.

**Agreement before outcome**

- Global/local regime -1.
- Preserve the same eight-name research universe.
- SBER 5.0%, TATN 5.0%, LKOH 0%, OZPH 2.5%.
- No TATN add while local narrative is negative.
- OFZ purchase waits for local improvement.
- Close POSI and ROSN speculative futures before the weekend.
- No speculative activity quota.

**Disagreement before outcome**

- YDEX: owner 7.5%, PM 2.5%. Owner accepts Ridge confirmation and positive local/medium-horizon narrative; PM applies the explicit RS gate for new longs and notes YDEX is absent from RS TOP10.
- T: owner 5.0%, PM 2.5%. Owner's view is more positive than the shared narrative scorecard; PM requires stronger evidence or quantitative confirmation before increasing in a negative regime.
- BAZA: owner 2.5%, PM 0%. PM gives greater weight to negative free cash flow/cash conversion and the absence of quantitative confirmation.
- The central methodological disagreement is how strictly to apply the local RS gate when Ridge, narrative or fundamental quality are positive.

**Consensus recorded**

- SBER 5.0%; YDEX 2.5%; TATN 5.0%; T 2.5%; LKOH 0%; OZPH 2.5%; BAZA 0%.
- OFZ 0% active now, 2.5% conditional after local improvement.
- Active allocation 17.5%; remaining 82.5% cash-management sleeve.
- This is a target decision, not proof of execution. Broker-side fills and actual post-trade weights remain unverified.

**Outcome status**

Pending. The 2026-12-11 portfolio return observation in Cycle A is not to be mislabelled as the outcome of Cycle B's decision. Evaluate Cycle B only when the next aligned result window and actual holdings/execution data are available.

## Preliminary cross-cycle observations (hypotheses, not established patterns)

1. Owner appears more willing than PM to allocate to high-quality or positively narrated names without RS confirmation, especially YDEX and T. This is visible in Cycle B, but sample size is insufficient to call it a stable owner trait.
2. PM has repeatedly applied tighter sizing to speculative futures than the owner in Cycle A, and a stricter RS gate for new spot additions in Cycle B. These are candidate PM process signatures, not proof that the rules improve returns.
3. Both reasoning streams can agree on the broad regime and several core actions while disagreeing materially on marginal sizing. Therefore compare not just final portfolio return, but also the exact branch where decisions diverge.
4. Market outcome currently provides no evidence about which stream is better. Cycle A's one-day portfolio return is unattributed; Cycle B has no outcome yet.
5. The most useful future tests are conditional: when Ridge is positive but RS absent, do owner's additions improve risk-adjusted results over PM's wait/hold rule? When the owner sizes speculative futures more aggressively, does realized incremental return compensate for additional drawdown, gaps and liquidity risk? These questions require repeated comparable cases and actual position-level records.

## Required daily append protocol

For every session, append a dated cycle with:
1. Input provenance and missing data.
2. Owner's decision tree, preserved before outcome.
3. Independent PM decision tree, built without copying owner weights.
4. Agreements and disagreements, with evidence and rule-level cause.
5. Consensus and user approval/execution status.
6. Forecast horizon and falsification/review conditions.
7. Realized portfolio, SBMM and SBMX returns on aligned dates; percentage-point gaps.
8. Actual weights, futures notional, margin and attribution where supplied.
9. Decision-quality review separated from outcome.
10. Cumulative pattern update with sample count, confidence and evidence against the pattern.

Never turn a single day's relative return into a general lesson. Never overwrite the original owner or PM forecast. If required inputs are absent, append the analysis with an explicit pending/unattributed label rather than inventing values.

## Current learning verdict

There is not yet enough comparable outcome history to conclude that either the owner or PM reasoning is superior. We have two preserved decision cycles, one observed but unattributed one-day result, and one decision cycle awaiting its outcome. The immediate objective is to build a clean longitudinal sample, preserve independent reasoning, and only then promote repeated divergences or agreements into process rules.
