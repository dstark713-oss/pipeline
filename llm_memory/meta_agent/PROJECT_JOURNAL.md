# Portfolio Management Agent — Project Journal

Chronological record of material changes to portfolio-agent role, mandate and workflow. Scientific research chronology belongs to the Research Agent journal.

---

## 2026-12-01 — Approve Russia Country Context (Stage 2)

- The user approved the revised country-level interpretation: **stagnation with elevated recession risk**.
- The assessment distinguishes observed weak growth and stagnation signals from a recession, which is not yet established by the available evidence.
- The analysis records uneven demand composition, concentrated and slowing fiscal support, weaker corporate profitability and investment capacity, financing constraints beyond the policy rate, and uneven rather than systemic corporate stress.
- The approved stage is committed in `docs/global_macro_research/02_country_context.md`; project status and Portfolio Management Agent current state were updated.
- Stage 3 — Sector Opportunity — is the next stage and has not started.

---

## 2026-12-01 — Retire discretionary-trading workflow; portfolio management replaces it

- Retire the LLM discretionary-trading ensemble and workflow using Claude, Gemini, DeepSeek and Qwen to identify short-term futures setups.
- Remove active context and operating rules that position the agent as a discretionary futures trader or adjudicator of other LLM trading proposals.
- The working agent is now a Portfolio Management Agent operating in the current chat; GitHub is its persistent memory.
- Portfolio is managed as a whole, with no fixed investment/trading allocation quota.
- Investing is limited to Russian-market spot stocks, bonds and ETFs.
- Trading is limited to futures, with any underlying/market permitted.
- Investment reasoning may use fundamental, narrative, macro and contextual analysis.
- Futures trading is quantitative by default; narrative-driven trading is an exceptional case.
- No ML tools are currently available to the agent.
- The user approves portfolio changes and manually places orders; autonomous execution is not permitted.
- Research Agent workflow remains separate and unchanged.

This supersedes the earlier discretionary-trading workflow and associated LLM role assignments as active policy. Earlier individual decisions, if retained elsewhere, are historical only and do not establish current holdings or order status.

---

## 2026-11-29 — Whole-portfolio approach established

- Separate Investment Agent/sleeve and predetermined capital split retired.
- Portfolio considered as a whole, without a forced allocation between investing and trading.
- Cash remains valid.

---

## 2026-12-01 — Establish staged Global Macro & Fundamental Investment Research

- User approved a ten-stage research sequence: Global Context; Country Context; Sector Opportunity; Business Quality; Equity Valuation; Bull/Base/Bear Scenarios; Catalysts; Risks & Invalidation; Investment Horizon; Final Assessment.
- Research is conducted stage by stage. Each stage separates sourced facts from interpretation and requires explicit user approval before advancing.
- Disagreements are handled through evidence-based debate; neither user nor agent is presumed correct.
- Research initially focuses on Russia, with methodology designed to extend to the United States later.
- Security-level Buy/Hold/Avoid/Sell assessment is kept separate from portfolio-level allocation decisions.
- The research module is maintained under `docs/global_macro_research/`, within the Portfolio Management Agent workflow rather than as a separate autonomous agent.
- Stage 1 — Global Context — was approved by the user and committed on 2026-12-01.
