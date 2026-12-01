# Project Roadmap

**Last updated:** 2026-12-01  
**Strategic authority:** [biz repository](https://github.com/dstark713-oss/biz)  
**Technical architecture:** [Master Specification](architecture/MASTER_SPECIFICATION.md)  
**Portfolio governance:** [Meta-Agent](../llm_memory/meta_agent/README.md)

## North star

Build the research capability and infrastructure to turn a client question into a rigorous, reproducible, cost-controlled investigation and deliver a useful answer within an agreed budget.

The longer-term research universe is global macroeconomics and global financial markets. The central interest is transmission of macroeconomic and market impulses across rates, FX, equities, commodities, volatility, regions, sectors, and individual instruments. Russia is one regional segment, not the center of the research universe.

The current repository remains a concrete technical foundation with MOEX Russian-equity data. It does not yet contain a complete global macro or multi-asset research infrastructure.

## Strategic priorities

1. Build deep research expertise in mathematics, statistics, data science, macroeconomics, and market structure.
2. Develop research workflows and agentic systems with explicit quality and API/compute cost controls.
3. Identify paying customer problems and commercialize research expertise, outputs, or tools.
4. Apply accumulated research capability to personal capital management.
5. Productize repeatable components only when demand is demonstrated.

See the central strategy in the `biz` repository. This roadmap records the technical state of `pipeline`, not the complete business strategy.

## Current foundation

- MOEX ISS data acquisition and refresh.
- Historical Russian-equity universe, adjusted datasets, and PIT TOP50 panel.
- Reproducible research experiments and EDA2 results through block 5.
- Research Agent workflow and persistent memory.
- Portfolio-management governance and persistent mandate.
- No ML tools are currently available to the Portfolio Management Agent.

## Active operating model

| Responsibility | Owner | Current status |
|---|---|---|
| Research questions, methods, experiments, model development, scientific conclusions | Research Agent; underlying LLM may vary | Active within approved research scope |
| Portfolio management and portfolio-level reasoning | ChatGPT Portfolio Management Agent in current chat | Active |
| Persistent technical and portfolio context | GitHub memory under `llm_memory/` | Active |
| Final approval of portfolio changes | User | Mandatory |
| Order placement | User | Manual only; no autonomous execution |
| Research strategy and cross-repository priorities | Strategic controller in `biz` | Active |

## Portfolio mandate

- **Investing:** Russian-market spot instruments only — stocks, bonds, and ETFs.
- **Trading:** futures only; the underlying market may be global.
- **Options:** secondary research interest, not a current requirement.
- **Holding horizon:** several days to several months.
- No fixed allocation split between investment and trading.
- Futures trading is quantitative by default; narrative-driven futures trades are exceptional.
- No ML tools are currently available to the Portfolio Management Agent.
- Cash is a valid allocation.
- The user approves changes and manually places orders.
- No stop orders under the current user policy; do not silently introduce them.
- Do not revive the retired LLM discretionary-trading ensemble or its candidate-scan / multi-model adjudication workflow.

## Research / engineering state

The MOEX equity research foundation and existing ML Direction Prediction track are documented in `llm_memory/research_agent/` and `docs/research/`.

The longer-term shift toward global macro and cross-asset research is a strategic direction, not an implemented capability. Before expanding the technical scope:
- define the exact research question and decision context;
- identify data sources, historical depth, frequency, licensing, and cost;
- specify methods and validation before examining results;
- estimate API and compute budgets;
- choose a bounded pilot rather than building a broad platform.

## Hard constraints

- No automatic broker execution or order submission.
- No autonomous real-position changes.
- No invented holdings, risk limits, account values, or contract specifications.
- No conflation of research, validation, paper/shadow, and live evidence.
- No claim that a statistical association proves a causal transmission mechanism.
- No Meta-Agent takeover of Research Agent methodology or scientific conclusions.
- No claim of code execution from repository inspection alone.
- User's personal journal remains user-owned and unmodified.

## Research workflow and cost discipline

Do not build an expensive agent orchestration layer before repeated workflow value is demonstrated.

For each research task:
1. Specify the question, hypotheses, scope, data, method, acceptance criteria, and budget.
2. Use deterministic computation and data operations where they are more reliable and cheaper than LLM calls.
3. Route model calls by task fit and demonstrated quality; do not invoke every model by default.
4. Cache and reuse stable outputs.
5. Record estimated and actual data, compute, API, and human-review costs.
6. Stop or escalate only when the expected value of additional work justifies its cost.

A failed hypothesis should lead to a bounded set of economically ranked next hypotheses. Do not run diagnostics that cannot change the next research decision.

## Roadmap maintenance

Update this file when capabilities or governance materially change. Distinguish implemented capabilities, approved plans, proposals, and open hypotheses. All status claims must be grounded in repository evidence or explicit user decisions.
