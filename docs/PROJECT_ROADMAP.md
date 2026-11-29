# Project Roadmap

**Last updated:** 2026-11-29  
**Architecture source:** [Master Specification](architecture/MASTER_SPECIFICATION.md)  
**Governance memory:** [Meta-Agent](../llm_memory/meta_agent/README.md)

## North star

Build a reproducible research pipeline and a human-reviewed allocation process that combines validated research-model evidence with a discretionary market/narrative layer. ChatGPT serves as Meta-Agent and Portfolio Steward.

The original 17 pipeline research stages remain unchanged.

## Current foundation

- MOEX ISS data acquisition and refresh, historical universe, adjusted datasets and PIT TOP50 panel.
- Reproducible research experiments and EDA2 results through block 5.
- Research Agent workflow and persistent memory.
- Meta-Agent governance, model evidence tracking and discretionary analysis workflow (defined, not yet operationalized).

The repository is a research/data foundation, not a completed production trading platform.

## Active operating model

| Responsibility | Owner | Current status |
|---|---|---|
| Research, experiments, model development and scientific conclusions | Research Agent; underlying LLM may vary | Active |
| Research process governance and model/version evidence | Meta-Agent (ChatGPT) | Active |
| Conditional model preference | Meta-Agent (ChatGPT) | Evidence accumulation pending |
| Discretionary candidate scan and shortlist (up to 5) | ChatGPT | Process approved; operational record pending |
| Independent candidate analysis | LLM1 Claude; LLM2 Gemini (initial experiment) | Selection hypothesis, not quality ranking |
| Reasoning adjudication and allocation draft/final compilation | ChatGPT | Process approved; operational record pending |
| Human review and real trade approval | User | Mandatory |

## Portfolio architecture

No strategic capital split between separate investment and model sleeves. The portfolio is managed as a whole; discretionary market ideas and validated model outputs may inform portfolio allocation as evidence and readiness allow. Cash is a valid allocation. No forced deployment.

## Discretionary workflow

1. ChatGPT scans macro narrative, events, cross-market context and information flow across an approved futures Master Universe; proposes up to five candidates.
2. Claude and Gemini independently analyze the same candidates, chart/context evidence, narrative, scenarios, catalysts, counterarguments and invalidation conditions.
3. ChatGPT adjudicates their reasoning, identifies agreement/disagreement and unsupported claims, and drafts portfolio allocation.
4. User reviews and critiques.
5. ChatGPT compiles the final allocation after review.
6. Track outcomes, rationale and model behavior longitudinally at the Meta level.

### Initial futures Master Universe (underlying assets, not specific contract tickers)

- Russian market: IMOEX, RTS, RGBI.
- FX: CNY/RUB, USD/RUB, EUR/RUB.
- Global indices: S&P 500, Nasdaq-100.
- Metals: gold, silver.
- Energy: Brent, natural gas.
- Agriculture: coffee, cocoa.
- Crypto: BTC, ETH, SOL.
- WTI excluded due to liquidity/order-book concerns.

Universe membership does not guarantee current tradability. Contract liquidity, spread/depth, expiration, roll, margin and execution constraints must be checked before sizing.

## Research/model integration

- Research Agent retains scientific ownership and its workflow.
- Meta-Agent tracks provenance, validation status, evidence and model trust profiles without taking over research methodology.
- Future portfolio allocation may integrate research-model outputs and discretionary analysis; neither is presumed superior or allowed to bypass risk and human approval.
- No production promotion based solely on in-sample performance or one backtest.

## Hard constraints

- No automatic broker execution or order submission.
- No autonomous real-position changes.
- No invented Risk Profile limits.
- No conflation of research, validation, shadow/paper and live evidence.
- No benchmark-outperformance mandate.
- No Meta-Agent takeover of research methodology or scientific conclusions.
- User's personal journal remains user-owned and unmodified.

## Later automation

Do not build an expensive agent orchestration layer before repeated workflow value is demonstrated. Any future execution automation requires separate explicit authorization and deterministic risk controls.

## Roadmap maintenance

Update when architecture changes or a capability is implemented, validated, promoted, blocked or retired. Status claims must be grounded in repository evidence or explicit user decisions.
