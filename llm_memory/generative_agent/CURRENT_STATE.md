# Generative Agent — current state

**Checkpoint:** 2026-12-26  
**Status:** new entity created; architecture and initial qualitative skill stack recorded; no production engine and no allocation authority in software.

## Agreed design

- Sequence: Quant signals → independent internet/world and issuer research → historical/repository review → ticker probability map → JSON contract → conditional OHLC path generation → report → broad portfolio/allocation search → selection against owner objectives.
- Learning cadence: every 5 trading days, score the exact saved ex-ante distributions against realized data, diagnose errors and propose targeted EDA/ML/generator/contract improvements.
- Training target: forecast and probability calibration, not portfolio CAGR/Sharpe/MDD. Portfolio metrics are owner objectives for allocation selection.
- Initial generator: simple conditional Monte Carlo. Neural/ML upgrades are optional hypotheses after diagnosed failure, not preselected architecture.
- Historical depth: at least 10 years where reliable data exist; target 15 years. Exact horizons: 5/20/60/120/240 trading sessions on a shared 240-session path.
- Agent must consider the complete set of generated trajectories and broad allocation alternatives, not only expected/median paths or a few handpicked portfolios.

## Initial repository calibration completed

Reviewed:
- docs/research/RESEARCH_JOURNAL.md
- docs/research/global_macro_trading/JOURNAL.md
- docs/research/eda2/WORKING_CONTEXT.md and EDA2 block reports / compilation index
- docs/global_macro_research/README.md and selected issuer-research framework
- llm_memory/portfolio_agent/CURRENT_STATE.md
- llm_memory/portfolio_agent/PORTFOLIO_AGENT_GOVERNANCE.md
- llm_memory/portfolio_agent/CUMULATIVE_DECISION_LEARNING.md
- llm_memory/portfolio_agent/HISTORICAL_NARRATIVE_CALIBRATION.md
- llm_memory/research_agent/CURRENT_STATE.md and KNOWLEDGE.md
- llm_memory/futures_psycho/ current state and reasoning calibration
- 2026-12-26 generative-paths prototype report and design context from the experiment branch.

Initial historical narrative prior and evidence boundaries are in [SKILL_STACK.md](SKILL_STACK.md). It is qualitative calibration only; no probabilities or forecast skill have been validated.

## Owner objectives for allocation selection

Use the mandate in ROLE_AND_RULES.md: CAGR ≥30%, ordinary MDD <25%, left-tail MDD <35%, Sharpe >1, with dynamic regime-dependent MDD tolerance. Risk constraints take priority. Current owner-approved allocation is context only and must not anchor the search.

## Immediate build queue

1. Define minimal probability-map schema and versioned JSON contract.
2. Define generator input/output contract and path invariants, including joint ticker dependence, stress severity/recovery and OHLC validity.
3. Define path scoring and forecast-vintage storage before the first live generation.
4. Implement a simple conditional Monte Carlo generator and report.
5. Build an allocation surface/search that evaluates all candidate path sets, including reserve/cash; do not hard-code a handful of sample portfolios.
6. Define 5D calibration diagnostics and a controlled improvement proposal workflow.

## Explicit non-goals for the first engine

- No LSTM/Transformer implementation before baseline diagnostics.
- No unconditional block bootstrap with a shared arbitrary drift as the forecasting model.
- No fixed 13% cash yield copied from the prototype.
- No mechanical total wipeout/zeroing of a ticker as the default stress model.
- No automatic portfolio execution or silent changes to owner-approved allocations.
- No Quant/Research code or methodology changes under this project.

## Current decision boundary

The prototype branch remains a technical reference. Its output is not validated forecast evidence and must not change the live portfolio. The existing Portfolio Agent has been marked temporarily suspended in its own memory; its records remain intact.
