# Portfolio Agent memory

Canonical working directory for portfolio mandate, decisions and reusable evidence.

## Source of truth
- PORTFOLIO_AGENT_GOVERNANCE.md — owner-approved mandate, authority, risk, Reward, evidence hierarchy, audit cadence and portfolio-wide decision boundary.
- DAILY_PM_OPERATING_PROTOCOL.md — active daily/full-cycle workflow and report contract.
- TOOL_ORCHESTRATION_POLICY.md — PM-owned tool selection, freshness, execution/request states, verified registry, scheduling boundary and anti-inertia audit.
- CURRENT_STATE.md — only live state: latest decision, allocation, returns, Quant snapshot, valuation and open work. Replace stale state; do not append another full copy of the past.
- CUMULATIVE_DECISION_LEARNING.md — compact historical decisions, process corrections and durable lessons. No duplicate daily PM reports.
- VALUATION_FRAMEWORK.md — mandatory independent valuation methods and execution standard.
- PORTFOLIO_AGENT_QUANT_KNOWLEDGE.md — reusable Quant/Research findings and limits.
- SCIENTIFIC_EVIDENCE_REVIEW.md — scientific evidence cards and transferability limits.
- HISTORICAL_NARRATIVE_CALIBRATION.md — compact historical macro/sector prior, not a statistical forecast.
- CLIENT_INVESTMENT_POLICY_REFERENCE.md — private-source location and confidentiality boundary only.

## Rules
- Do not create a new file for each day, ticker or stage. Integrate current facts into CURRENT_STATE and durable lessons into CUMULATIVE_DECISION_LEARNING.
- Preserve exact owner-reported returns; never interpolate missing observations. Historical daily logs are not a substitute for a complete NAV/flow/fee ledger.
- Do not change SCIENCE-v1.0 or Quant/Research code absent the owner's stated methodology-change trigger.
- GitHub stores versioned reports; it is not a prerequisite for the PM to decide to run/request a tool. PM must not silently proceed with news-only analysis when required tool evidence is missing or stale.
- Schedule dataset refreshers only. Analytical Quant/Research tools are selected and invoked by PM when their evidence is decision-relevant.
- No new BUY/ADD without Quant eligibility, fundamental evidence, independent valuation, portfolio-fit and risk checks. Valuation informs; it does not authorize execution.
- No derivatives exposure without a complete proposal and Portfolio PM approval.
