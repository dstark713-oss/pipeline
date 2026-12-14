# Investment Research Pipeline

**A repository for building and operating an investment workflow through specialized agents.**

The project combines research specifications, agent operating rules, quantitative experiments, portfolio decision processes and reusable research infrastructure. It is not a single strategy, stock screener or Global Macro codebase. The repository is the shared workspace and source-of-truth layer for a modular, human-governed investment process.

The system is designed to separate economic reasoning, quantitative evidence, portfolio construction and execution authority. Agents may research, challenge assumptions and produce recommendations; the owner retains control of capital and real-world execution.

## Agent system

| Agent / workstream | Responsibility | Canonical navigation |
|---|---|---|
| **Research Agent** | Research governance, hypothesis specification, methodological control, experiment navigation and evidence status. | [Role and operating context](llm_memory/research_agent/CONTEXT.md) · [Current research state](llm_memory/research_agent/CURRENT_STATE.md) · [Global Macro program](docs/research/global_macro_trading/README.md) |
| **Portfolio Agent** | Independent portfolio reasoning, daily operating cycle, risk budget, allocation decisions and cumulative learning. | [Portfolio Agent index](llm_memory/portfolio_agent/README.md) · [Role and rules](llm_memory/portfolio_agent/ROLE_AND_RULES.md) · [Current state](llm_memory/portfolio_agent/CURRENT_STATE.md) |
| **Research workstreams** | Empirical studies, hypothesis tests, data processing, validation and reproducible reports. | [Research documentation](docs/research/) · [Global Macro research](docs/research/global_macro_trading/README.md) |
| **RU Stocks TOP50 / Value** | Point-in-time Russian-equity universe, stock research and value-oriented selection. A separate track from Global Macro. | [Russian-equity research archive](docs/global_macro_research/README.md) · `scripts/tools/01_rs_ru_stocks/` |
| **Economic Agent** | Qualitative economic and market analysis without a quantitative signal layer. Intended to provide structured context, mechanisms, scenarios and falsification conditions. | **Specification/navigation not yet consolidated.** Do not treat legacy Russian-equity fundamental research as a completed standalone Economic Agent specification. |
| **Global Macro Tool** | Cross-asset quantitative research: hypothesis modules, a downstream Selector and a separate Sizing & Portfolio layer, with a persistent virtual portfolio. | [Program index](docs/research/global_macro_trading/README.md) · [Architecture](docs/research/global_macro_trading/reports/eda/user_authored_architecture.md) · [Roadmap](docs/research/global_macro_trading/reports/eda/stage5_research_roadmap.md) |
| **Repository architecture** | Shared conventions, boundaries, evidence provenance and navigation between agents and workstreams. | This README · [Research Agent context](llm_memory/research_agent/CONTEXT.md) · [Portfolio Agent index](llm_memory/portfolio_agent/README.md) |

The agent names above describe distinct responsibilities, not a claim that every agent is already implemented as autonomous software. Where a canonical specification is missing, it is labelled as missing rather than inferred from adjacent documents.

## Operating model

1. **Frame the question.** Identify the decision, scope, evidence required and responsible agent.
2. **Specify before testing.** Freeze target, horizon, universe, baselines, validation, inference and failure criteria before inspecting confirmatory results.
3. **Keep reasoning layers separate.** Economic interpretation, quantitative signals, portfolio risk and allocation are distinct inputs. No layer silently substitutes for another.
4. **Challenge, don't rubber-stamp.** Agents should independently identify errors, competing explanations, uncertainty and reasons to abstain.
5. **Preserve provenance.** Distinguish proposals, approved designs, committed code, user-run experiments, reviewed reports and runtime-verified results.
6. **Keep the human in control.** The repository supports research and recommendations; it does not place real orders or operate a broker account.

## Current active quantitative program

The primary active research program is the **Global Macro Tool**. Its first-cycle panel contains 10 tradable research instruments (IMOEX, RGBI, CNY/RUB, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold and Copper), five non-tradable context markers (VIX, DXY, US10Y, US5Y and US13W), and two volume-only MOEX proxies (CNYRUBF and IMOEXF).

The data/processing/decision-panel stages, descriptive EDA and common Stage 0 protocol are closed. Stage 1 hypothesis testing is active. Current findings and next actions are maintained in the [Research Agent checkpoint](llm_memory/research_agent/CURRENT_STATE.md), not duplicated here.

The latest pooled inter-class simple Relative Strength run found:
- H5: failed its predeclared primary statistical gate.
- H20: passed all three registered statistical metrics after Holm correction.
- Decision: continue the pooled RS20 research line on H20; do not claim H5 survival, an untouched holdout, a portfolio backtest or executable trading edge.

See the [H1 pooled RS report](docs/research/global_macro_trading/reports/stage1_h1_pooled_rs_report.md) and its [frozen design](docs/research/global_macro_trading/reports/stage1_h1_relative_strength_design.md).

## Repository map

```text
pipeline/
├── README.md
├── llm_memory/
│   ├── research_agent/       # research role, current checkpoint and reusable knowledge
│   └── portfolio_agent/      # portfolio mandate, operating protocol and decision learning
├── docs/
│   ├── research/             # active research programs, specifications, reports and journals
│   ├── portfolio/            # portfolio-related records and analysis
│   └── global_macro_research/ # preserved Russian-equity fundamental research track
├── scripts/
│   ├── global_macro_research/ # active cross-asset research code and tests
│   └── tools/01_rs_ru_stocks/ # separate Russian-equity RS/TOP50 tooling
└── data/                     # local datasets and generated machine outputs; generally not committed
```

## Source of truth and evidence discipline

- Agent role and authority live in the relevant agent directory.
- Current operational state is a compact checkpoint, not a second chronological journal.
- Detailed decisions and historical outcomes belong in the relevant research journal and reports.
- Specifications define what was intended; code defines what was implemented; user-generated outputs establish what was run.
- A commit is not proof of successful execution. Never claim tests, SQLite experiments or runtime improvements without observed output.
- Historical tracks remain separate. Russian-equity findings do not become Global Macro findings by analogy.
- Negative results remain available as evidence. Do not silently delete or revive killed specifications.

## Data, privacy and reproducibility

Raw and processed datasets, SQLite databases, caches and bulky machine outputs stay local unless a specific artifact is intentionally approved for version control. Preserve point-in-time availability, source identity, timestamps, continuity and transformation lineage. Do not forward-fill missing prices or fabricate observations.

## Contacts

- Email: [d.stark713@gmail.com](mailto:d.stark713@gmail.com)
- VK: [vk.ru/d.starkov713](https://vk.ru/d.starkov713)
- Telegram: [t.me/dvstarkov](https://t.me/dvstarkov)
