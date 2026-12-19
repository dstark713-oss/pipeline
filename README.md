# Investment Research Pipeline

**A research-to-portfolio system designed to make the Portfolio Agent progressively better at managing an investment portfolio.**

The repository brings together two connected responsibilities:

- **Portfolio management:** the Portfolio Agent runs the portfolio decision loop, evaluates the market and holdings, manages risk and allocation, reviews outcomes and accumulates decision experience.
- **Research and knowledge development:** the Research Agent, together with the project's authoring and development work, builds the evidence base the Portfolio Agent needs: falsifiable hypotheses, tested quantitative methods, reusable tools and structured external memory.

The central idea is a feedback loop: research produces validated (or explicitly rejected) knowledge; quantitative tools turn that knowledge into structured evidence; external memory preserves the context and lessons; the Portfolio Agent uses them in portfolio decisions and subsequent learning. Here, "learning" means accumulating and applying external knowledge and tool outputs, not silently fine-tuning model weights.

The project is inspired by Microsoft's **R&D-Agent for Quantitative Finance (RD-Agent(Q))** and its multi-agent research-and-development workflow: formulate hypotheses, translate them into experiments, implement and backtest them, evaluate feedback, and refine the research direction. This repository adapts that research loop to a broader portfolio-management system in which a separate Portfolio Agent is the ultimate consumer of the research base. It is an adaptation, not a claim that Microsoft's framework has the same Portfolio Agent architecture.

Primary source: [Microsoft Research — R&D-Agent-Quant: A Multi-Agent Framework for Data-Centric Factors and Model Joint Optimization](https://www.microsoft.com/en-us/research/publication/rd-agent-quant-a-multi-agent-framework-for-data-centric-factors-and-model-joint-optimization/) · [Microsoft Research — RD-Agent](https://www.microsoft.com/en-us/research/articles/rd-agent-an-open-source-solution-for-smarter-rd/) · [Microsoft/RD-Agent source repository](https://github.com/microsoft/RD-Agent)

The repository is a research and decision-support system, not a single strategy, stock screener or Global Macro codebase. It preserves the boundary between research evidence, portfolio judgment and real-world execution. The owner retains authority over capital and execution.

## Agent system

| Agent / workstream | Responsibility | Canonical navigation |
|---|---|---|
| **Research Agent** | Research governance, hypothesis specification, methodological control, experiment navigation, evidence status and development of the quantitative knowledge base consumed by the Portfolio Agent. | [Role and operating context](llm_memory/research_agent/CONTEXT.md) · [Current research state](llm_memory/research_agent/CURRENT_STATE.md) · [Global Macro program](docs/research/global_macro_trading/README.md) |
| **Portfolio Agent** | The portfolio decision-maker: independent market and holdings analysis, daily operating cycle, risk budget, allocation decisions, outcome review and cumulative decision learning. | [Portfolio Agent index](llm_memory/portfolio_agent/README.md) · [Role and rules](llm_memory/portfolio_agent/ROLE_AND_RULES.md) · [Current state](llm_memory/portfolio_agent/CURRENT_STATE.md) |
| **Research workstreams** | Empirical studies, hypothesis tests, data processing, validation and reproducible reports. | [Research documentation](docs/research/) · [Global Macro research](docs/research/global_macro_trading/README.md) |
| **RU Stocks TOP50 / Value** | Point-in-time Russian-equity universe, stock research and value-oriented selection. A separate track from Global Macro. | [Russian-equity research archive](docs/global_macro_research/README.md) · `scripts/tools/01_rs_ru_stocks/` |
| **Global Macro Tool** | Cross-asset quantitative research: hypothesis modules, a downstream Selector and a separate Sizing & Portfolio layer, with a persistent virtual portfolio. | [Program index](docs/research/global_macro_trading/README.md) · [Architecture](docs/research/global_macro_trading/reports/eda/user_authored_architecture.md) · [Roadmap](docs/research/global_macro_trading/reports/eda/stage5_research_roadmap.md) |
| **Repository architecture** | Shared conventions, boundaries, evidence provenance and navigation between agents and workstreams. | This README · [Research Agent context](llm_memory/research_agent/CONTEXT.md) · [Portfolio Agent index](llm_memory/portfolio_agent/README.md) |

The agent names above describe the project's actual documented roles and responsibilities, not a claim that every component is already implemented as autonomous software. There is no Economic Agent in this architecture or repository. Do not infer one from macro research, qualitative analysis or other adjacent workstreams.

## Operating model

1. **Frame the question.** Identify the decision, scope, evidence required and responsible agent.
2. **Specify before testing.** Freeze target, horizon, universe, baselines, validation, inference and failure criteria before inspecting confirmatory results.
3. **Build a traceable research-to-portfolio chain.** Research hypotheses, quantitative results, external memory and Portfolio Agent decisions remain linked but distinguishable. A research result informs portfolio judgment; it does not automatically become a trade.
4. **Challenge, don't rubber-stamp.** Agents should independently identify errors, competing explanations, uncertainty and reasons to abstain.
5. **Preserve learning and provenance.** Store reusable research knowledge in external memory and quantitative tools; distinguish proposals, approved designs, committed code, user-run experiments, reviewed reports and runtime-verified results.
6. **Keep execution authority explicit.** The Portfolio Agent develops and recommends portfolio decisions within its mandate; the owner retains control of real capital and trade execution.

## Current active quantitative program

The primary active research program is the **Global Macro Tool**. Its first-cycle panel contains 10 tradable research instruments (IMOEX, RGBI, CNY/RUB, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold and Copper), five non-tradable context markers (VIX, DXY, US10Y, US5Y and US13W), and two volume-only MOEX proxies (CNYRUBF and IMOEXF).

The data foundation and EDA are closed. Stage 1 is closed for the tested hypotheses. Stage 2 has completed Batches 1–3; every registered relation in those batches was **KILLED** under its frozen specification. The next queued work is P4 (IMOEX residual component → RGBI), currently at design-proposal stage. The [Research Agent checkpoint](llm_memory/research_agent/CURRENT_STATE.md) is the canonical operational status.

Historical Stage 1 evidence remains available in the [H1 pooled RS report](docs/research/global_macro_trading/reports/stage1_h1_pooled_rs_report.md) and its [frozen design](docs/research/global_macro_trading/reports/stage1_h1_relative_strength_design.md). Its H20 survival is a ranking result, not a portfolio backtest or executable trading edge.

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
