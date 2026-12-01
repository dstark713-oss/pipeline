# Pipeline

Research and data infrastructure for quantitative and data-science research. The current implemented data foundation is focused on Russian equities and MOEX ISS; the longer-term research direction is global macroeconomics and cross-asset market relationships.

The repository separates data acquisition, dataset construction, research experiments, and agent context. It is not a monolithic trading bot or an autonomous execution system.

## Current implementation

- Historical Russian-equity universe and MOEX ISS data collection.
- Incremental daily market-data refresh.
- Adjusted datasets and point-in-time TOP50 equity panel.
- Reproducible statistical and machine-learning research experiments.
- Research-agent memory and methodology under `llm_memory/research_agent/`.
- Portfolio-management agent context under `llm_memory/meta_agent/`.

The current MOEX data foundation is a concrete implemented capability, not a claim that global macro or multi-asset data infrastructure already exists.

## Strategic research direction

The longer-term research universe is global macroeconomics and global financial markets. The core interest is the transmission of macroeconomic and market impulses across rates, FX, equities, commodities, volatility, regions, sectors, and individual instruments.

Russia is one regional component of the global system, not the center of the intended research framework.

The current repository does not yet implement this global research scope. New data sources, asset coverage, methods, and experiments require separate research design and approval.

## Portfolio mandate

The Portfolio Management Agent operates in the current chat; GitHub stores persistent context and decisions.

- **Investing:** Russian-market spot instruments only — stocks, bonds, and exchange-traded funds.
- **Trading:** futures only; the underlying market may be global.
- **Options:** an area of secondary interest, not a current requirement.
- **Holding horizon:** typically several days to several months.
- **No fixed capital split** between investing and trading.
- Futures trading is quantitative by default; narrative-driven futures trades are exceptional.
- No ML tools are currently available to the Portfolio Management Agent.
- The user approves portfolio changes and manually places orders. No autonomous execution.
- Do not revive the retired LLM discretionary-trading ensemble or assign models roles as discretionary traders.

See [Meta-Agent current state](llm_memory/meta_agent/CURRENT_STATE.md), [role and rules](llm_memory/meta_agent/ROLE_AND_RULES.md), and [project roadmap](docs/PROJECT_ROADMAP.md).

## Repository layout

```text
pipeline/
├── data/                         # local datasets and databases; never commit
├── scripts/
│   ├── dataset/                  # raw collection, refresh, and dataset building
│   ├── tools/                    # command-line entry points and utilities
│   └── experiments/              # isolated research experiments
├── docs/                         # project documentation
└── llm_memory/                   # concise context for research/work agents
```

Experiment outputs, downloaded data, SQLite databases, Parquet files, logs, caches, API responses, and other generated artifacts belong in local data/output locations and must remain out of Git.

## Data principles

- Keep source collection, transformations, and analytical panels as separate stages.
- Retain source identifiers such as SECID and BOARDID, trading dates, and source metadata.
- Make collection and refresh operations resumable and safe to rerun.
- Treat the original provider as the source of truth for downloaded observations.
- Keep refresh behavior explicit and deterministic; do not silently introduce forward-filling or synthetic observations.
- Preserve metadata and logs needed to assess collection coverage and failures.
- Never commit raw databases, Parquet datasets, API responses/caches, or generated experiment outputs.

## Existing research tracks

### ML Direction Prediction

The repository contains a feature-research program using daily OHLCV data from the Russian-equity panel as a practical domain for developing statistical learning and time-series analysis skills.

Current task definition:
- Historical point-in-time TOP50 Russian equities.
- Five-session prediction horizon.
- Binary target: adjusted Close at signal date (t) versus adjusted Close at (t+5).
- Features use information available no later than the close of (t).
- Planned final evaluation: expanding-window walk-forward validation, initial three-year training window, monthly retraining, and purging of training labels that extend beyond the training cutoff.

Feature research is conducted one family at a time. Individual IC is a diagnostic, not an automatic feature-selection rule. Coverage, temporal stability, redundancy, and conditional information matter.

Completed feature-research stages:
- Log Returns: base representation.
- Rolling Statistical Moments: 16 candidates across four statistics and four windows; **closed on 2026-11-25** by explicit user decision. Do not reopen without a concrete new reason or user request.

The ML research track follows a DS-first approach. Trader-style technical indicators and price-action heuristics are excluded. Its current status and boundaries are maintained in [Research Agent memory](llm_memory/research_agent/06_ML_DIRECTION_FEATURE_RESEARCH.md).

## Running locally

Run commands from the repository root using the project's configured Python environment. For example:

```powershell
python scripts/tools/00_refresh_ds.py
```

Individual experiment READMEs document their own commands, inputs, parameters, and outputs.

## Reproducibility

- Record assumptions before execution.
- Keep feature definitions, target construction, universe rules, and evaluation protocols explicit.
- Respect project-specific evaluation firewalls.
- Do not claim a local experiment or refresh succeeded unless execution output confirms it.
