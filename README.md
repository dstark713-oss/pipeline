# Pipeline

**Pipeline is a quantitative research project focused on a Global Macro Tool.** Its purpose is to study decision-useful opportunities across global markets and asset classes, then build a research tool that produces transparent recommendations and maintains its own virtual portfolio.

This is not a Russian-stock-picking project anymore. Earlier Russian-equity research infrastructure remains in the repository as a separate, preserved track, not the primary direction of current development.

## Current project status (2026-12-12)

- **Data stages 1–3:** first-cycle cross-asset data acquisition, processing and point-in-time decision panel are complete and accepted.
- **Stage 4 EDA:** broad descriptive EDA is complete and closed.
- **Stage 0:** common research protocol approved and closed.
- **Stage 1:** H3-A pooled Logistic Regression completed on the user's local dataset and committed with OOS results and robustness diagnostics. Current assessment: **Conditionally Survived**.
- **H3-B:** approved pooled GARCH/EWMA/HAR-RV implementation committed. Local unit tests and the OOS run are pending; no H3-B result has been claimed.
- **Next action:** run H3-B unit tests, then the single OOS experiment. Strategy backtests and the assembled Global Macro Tool remain unstarted.

Canonical status: [Research Agent current state](llm_memory/research_agent/CURRENT_STATE.md). Roadmap: [Stage 5 research roadmap](docs/research/global_macro_trading/reports/eda/stage5_research_roadmap.md).

## First-cycle Global Macro universe

The decision panel contains 17 series:

**10 tradable research instruments:** IMOEX, RGBI, CNY/RUB, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold, Copper.

**5 non-tradable context markers:** VIX, DXY, US10Y, US5Y, US13W.

**2 volume-only proxies:** CNYRUBF and IMOEXF. They are not price instruments.

Spot and index series are research proxies for market behavior. This is cross-asset predictive research, not derivatives arbitrage. Brent, Gold and Copper retain the explicit Yahoo vendor-continuous-series limitation; results do not establish same-contract futures returns or executable futures P&L.

## Intended tool architecture

Independent H-modules produce standardized outputs. A Selector evaluates conditional usefulness, redundancy, conflicts and reliability. A separate Sizing & Portfolio layer forms a target **virtual** portfolio using forecasts, risk, covariance, turnover and constraints.

- The virtual portfolio belongs to the tool and need not match the user's real portfolio.
- No broker API, automated order placement or real-account management.
- Execution costs and slippage are modeled during research and evaluation only.
- Real portfolio decisions and execution remain under the user's control.

See the [user-authored Global Macro Tool architecture](docs/research/global_macro_trading/reports/eda/user_authored_architecture.md).

## Repository map

```text
pipeline/
├── scripts/global_macro_research/   # current cross-asset data, panel and EDA code
├── docs/research/global_macro_trading/ # current program docs, journal and evidence
├── llm_memory/research_agent/       # Global Macro research context and checkpoint
├── llm_memory/portfolio_agent/      # separate real-portfolio decision context
├── scripts/tools/01_rs_ru_stocks/   # earlier Russian-equity signal tool, separate track
├── docs/portfolio/                  # real-portfolio research/decision records
└── data/                            # local datasets and databases; not committed
```

## Source of truth and evidence rules

- The active Global Macro program is documented under `docs/research/global_macro_trading/`.
- Current operating context is in `llm_memory/research_agent/`; detailed chronology belongs in the research journal.
- Code and committed reports establish what exists in the repository, not that a local run succeeded.
- Distinguish committed, user-run, reviewed, runtime-verified and hypothetical results.
- Do not claim tests passed or experiments ran unless actual output was observed.
- Preserve independent hypothesis pools. Similar themes do not authorize silently merging them.

## Separate preserved tracks

The repository retains earlier Russian-equity feature research, stock-selection experiments and portfolio records. These remain useful as prior work and independent tools, but are not the current primary Global Macro roadmap. `docs/global_macro_research/` contains older Russian-equity fundamental research; the active cross-asset quantitative program is `docs/research/global_macro_trading/`.

## Data and reproducibility

- Keep raw source data immutable and separate from processed research data.
- Preserve timestamps, availability assumptions, source identifiers and transformation lineage.
- Never forward-fill missing prices or invent synthetic observations.
- Keep large raw/processed databases, Parquet files, caches and machine run outputs local and out of Git.
- Commit code, tests, schemas, configurations and compact human-readable evidence.

## Running locally

Use the repository's configured Python environment from the repository root. Each active module has its own README and tests. Do not rerun historical audits or completed EDA stages without a concrete reason.

## Research discipline

Freeze the question, target, horizon, baselines, validation scheme and decision criteria before running a test. Preserve negative results. A descriptive association is not a forecast; a forecast is not a strategy; a backtest is not live performance.
