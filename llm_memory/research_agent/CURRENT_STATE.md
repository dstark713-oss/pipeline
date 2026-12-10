# Current Research State

**Last consolidated:** 2026-12-11  
**Primary active program:** Global Macro Tool research  
**Repository:** `dstark713-oss/pipeline`, branch `main`

## Current checkpoint

- **Data stages 1–3:** first-cycle cross-asset data acquisition, processing and point-in-time decision panel are complete and accepted.
- **Stage 4 EDA:** closed as a descriptive pass. The modular EDA and human-readable reports are committed. This is not predictive validation, causal identification, a strategy or P&L.
- **Stage 5 roadmap:** approved; independent hypothesis pools remain separate.
- **Stage 0:** closed 2026-12-11. The common protocol is `docs/research/global_macro_trading/STAGE_0_RESEARCH_PROTOCOL.md`.
- **Stage 1:** active. H3-A pooled Logistic Regression code is implemented for all ten tradable instruments and H5/H20; user local run is pending.
- H3 remains split into (A) probability of volatility increase versus a matched trailing window and (B) quantitative forecast of future realized variance proxy.
- H3-A: one pooled Logistic Regression per horizon, instrument identity categorical, EDA-grounded base features, expanding primary / rolling 5y robustness, equal-asset training weights primary / natural-row robustness. No baseline model by explicit user decision. Brier and Log Loss primary; Balanced Accuracy/MCC and calibration diagnostics additional.
- H3-B proposed families remain EWMA, HAR-RV-style regression and GARCH(1,1), with pooled-first design principle; H3-B design is not yet closed.
- Design: `docs/research/global_macro_trading/reports/eda/stage1_h3_volatility_design.md`. Code: `scripts/global_macro_research/volatility/`.
- Assistant-side verification: 7 unit tests passed and synthetic end-to-end smoke test passed. This is code verification only; the user's real processed SQLite has not been run, and there are no real OOS forecasts/results.
- Do not repeat accepted data audits or EDA without a concrete material defect.

## Independent hypothesis pools

Keep all pools separate. Similar themes do not authorize merging or treating them as independent confirmations.

1. **Research Agent pool:** six candidates in `reports/eda/stage5_hypothesis_map.md`.
2. **Claude pool:** ten concepts in `reports/eda/claude_independent_hypotheses.md`; Claude did not run models/tests.
3. **User-authored pool:** H1–H6 in `reports/eda/user_authored_architecture.md`; conceptual hypotheses remain distinct from the other pools.

The approved roadmap orders research across these pools without merging their authorship or claims: `reports/eda/stage5_research_roadmap.md`.

## Global Macro Tool architecture

The user's upper-level concept is fixed as a research tool with:
- independent H modules producing standardized outputs;
- a Selector evaluating conditional usefulness, redundancy, conflict, reliability and abstention;
- a transparent Sizing & Portfolio layer constructing a joint target allocation;
- its own persistent virtual portfolio, which need not match the user's real portfolio.

The first-cycle tradable research universe is IMOEX, BTC, ETH, Nasdaq 100, S&P 500, Copper, Brent, Gold, RGBI and CNY/RUB. Maximum five simultaneous virtual positions is a fixed ex-ante cap; zero to five positions are allowed. Selector baseline is Ridge/Elastic Net; Sizing begins as a transparent optimizer, not PPO/RL or a black-box weight model.

No broker API, automated execution or real-account management. Execution costs are modeled only for research/evaluation. The tool has not yet been assembled.

## Data and methodological invariants

- First-cycle panel: 17 series, consisting of 10 tradable research instruments, 5 non-tradable context markers and 2 volume-only MOEX proxies.
- Decision timestamp approximation: 00:05 UTC on date D; features use observations dated strictly before D under the explicitly accepted daily-bar approximation.
- Exact feature-return intervals must match for cross-asset comparisons.
- Forward targets are stored separately from features. H counts usable observations, not certified exchange sessions.
- BTC/ETH weekends remain; no synthetic bars, forward filling or zero-return imputation.
- CNYRUBF and IMOEXF are volume proxies only.
- Brent/Gold/Copper retain `VENDOR_CONTINUOUS_ASSUMPTION`; do not call them verified same-contract futures returns or executable P&L.
- Raw and processed databases and machine outputs remain local and out of Git.

## Evidence language

- **Committed:** code/report exists in Git.
- **User-run:** the user reports execution or commits generated outputs.
- **Reviewed:** the assistant inspected committed code/reports but did not reproduce execution.
- **Runtime-verified:** actual execution output was observed.
- **Hypothesis:** not empirically tested.

Do not claim tests passed or local runs succeeded without observed runtime output.

## Separate preserved tracks

The repository retains earlier Russian-equity stock-selection research, a stock signal tool and portfolio records. They are separate historical/operational workstreams, not the current primary Global Macro research roadmap. Their evidence should be preserved and not silently rewritten as Global Macro results.

## Canonical navigation

- Program overview: `docs/research/global_macro_trading/README.md`
- Research process: `docs/research/global_macro_trading/PROCESS.md`
- Workflow: `docs/research/global_macro_trading/WORKFLOW.md`
- Architecture: `docs/research/global_macro_trading/ARCHITECTURE.md`
- Chronological record: `docs/research/global_macro_trading/JOURNAL.md`
- Stage 5 roadmap: `docs/research/global_macro_trading/reports/eda/stage5_research_roadmap.md`
- Agent role and invariants: `llm_memory/research_agent/CONTEXT.md`
- Reusable findings from the separate Russian-equity track: `llm_memory/research_agent/KNOWLEDGE.md`
