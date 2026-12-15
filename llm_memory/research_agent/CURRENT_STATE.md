# Current Research State

**Last consolidated:** 2026-12-15  
**Primary program:** Global Macro Tool  
**Repository:** `dstark713-oss/pipeline`, branch `main`

This is the compact operational checkpoint. Detailed history belongs in [JOURNAL.md](../../docs/research/global_macro_trading/JOURNAL.md); frozen methods and full results remain in their linked design/report files. Historical detail is not duplicated here.

## Current decision and next work

**Stage 2 / Batch 3 is closed. Batch 4 / P4 frozen experiment implementation is committed; user-run unit tests and OOS execution are pending.**

- P4 research question: does an ex-ante residual component of IMOEX returns, after accounting for a small fixed set of external market drivers, add OOS information about future RGBI returns beyond RGBI own-history and the same external controls?
- The owner-approved frozen design is [stage2_p4_frozen_design.md](../../docs/research/global_macro_trading/designs/stage2_p4_frozen_design.md): IMOEX residual after Brent and CNY/RUB only, tested against future RGBI. S&P 500 is explicitly excluded. The focused Data Gate was owner-reviewed and approved for PASS; ensure the local JSON has `gate_status: PASS` before running the experiment. Experiment runner: `scripts/global_macro_research/stage2_batch4_p4_experiment.py`; focused tests: `scripts/global_macro_research/tests/test_stage2_batch4_p4_experiment.py`. Local unit tests and OOS execution are pending; no runtime result is claimed.
- Batch 5 / P5 classic correlation pairs remains queued after Batch 4. Do not jump the queue or convert correlation deviations into LONG/SHORT signals.

## Stage status

- **Stage 0 / data foundation:** closed.
- **Stage 4 EDA:** closed.
- **Stage 1:** closed for tested hypotheses.
  - **SURVIVED (4):** H3-A Logistic Regression volatility-state classification; H3-B EWMA(0.94) volatility estimation; H1 pooled inter-class RS20/H20; H1 rates_fx RS20/H20 (RGBI vs CNY/RUB).
  - **KILLED:** pooled GARCH/HAR-RV; pooled ML LogReg/Ridge challengers; intra-class RS for equities/crypto/commodities; C1 tested linear incremental return-prediction specification; H4 CNY/RUB Momentum-20, LinReg slope-60, conditional sign-dependence and bounded ARIMA.
- **Stage 2 / Batch 1:** **KILLED**. P1.1 US rates→NASDAQ/S&P500/BTC; P1.2 cross-market volatility transmission. Reports: `stage2_b1a_results.md`, `stage2_b1b_results.md`.
- **Stage 2 / Batch 2:** **KILLED**. P2.1→IMOEX, P2.1→CNYRUB_TOM, P2.2→IMOEX. Joint H5 Holm report: [stage2_batch2_primary_inference.md](../../docs/research/global_macro_trading/reports/stage2_batch2_primary_inference.md).
- **Stage 2 / Batch 3:** **KILLED**. NASDAQ100→S&P500, BTC→S&P500, ETH→BTC. [Results](../../docs/research/global_macro_trading/reports/stage2_batch3_results.md); [Data Gate](../../docs/research/global_macro_trading/reports/stage2_batch3_data_gate.md). User-run; assistant reviewed committed artifacts, did not execute local tests/SQLite.
- **Stage 2 / Batch 4:** P4 frozen and owner-approved; focused Data Gate reviewed and approved for PASS; P4 experiment runner/tests/docs committed. Local unit tests and OOS run pending.
- **Stage 2 / Batch 5:** P5 queued after P4; not frozen.

## Stage 2 queue

1. Batch 1 — global rates and cross-market volatility transmission: closed, all KILLED.
2. Batch 2 — oil-shock type and Brent×FX interaction: closed, all KILLED.
3. Batch 3 — relative reaction speed: closed, all KILLED.
4. Batch 4 — IMOEX residual after Brent + CNY/RUB → RGBI: frozen design approved; Data Gate owner-reviewed/approved for PASS; experiment committed, user-run pending.
5. Batch 5 — economically motivated correlation pairs: queued after Batch 4.

The canonical hypothesis definitions and order are in [stage2_hypothesis_pool.md](../../docs/research/global_macro_trading/reports/stage2_hypothesis_pool.md).

## Global Macro Tool architecture

- Fixed tradable research universe: IMOEX, BTC, ETH, Nasdaq 100, S&P 500, Copper, Brent, Gold, RGBI and CNY/RUB.
- Five context markers: VIX, DXY, US10Y, US5Y and US13W; not tradable assets by default.
- CNYRUBF and IMOEXF are volume-only proxies, not price series.
- H-modules produce standardized forecasts, state descriptors or risk estimates.
- Selector evaluates conditional usefulness, redundancy, conflicts, reliability and abstention; it does not set final asset weights.
- Sizing & Portfolio is a later, separate layer for the tool's persistent virtual portfolio. No portfolio metrics, sizing or integration claims are authorized by individual H-module survival alone.
- No broker API or automated real-account execution. The owner retains capital and execution authority.

## Methodological invariants

- Decision timestamp approximation: 00:05 UTC on date D; features use observations strictly before D.
- H means usable observations, not identical calendar days or certified exchange sessions.
- Crypto weekends remain. No synthetic bars, forward-fill, zero-return imputation or invented observations.
- Brent, Gold and Copper retain `VENDOR_CONTINUOUS_ASSUMPTION`; not verified same-contract futures returns or executable futures P&L.
- Chronological walk-forward where model fitting applies; purge/embargo overlapping labels; compare matched OOS dates.
- Holm FWER for registered confirmatory families; BH FDR for exploratory families; inference must respect serial dependence.
- Raw/processed databases, SQLite and bulky machine outputs remain local and out of Git.

## Evidence provenance

- **Proposed:** idea only.
- **Approved:** design authorization granted.
- **Committed:** code or documentation exists in Git.
- **User-run:** user reports local execution or commits generated outputs.
- **Reviewed:** assistant inspected artifacts, without reproducing execution.
- **Runtime-verified:** actual execution output was observed by the assistant.
- A commit is never proof that tests or local experiments passed.

## Canonical navigation

- Program index: [Global Macro README](../../docs/research/global_macro_trading/README.md)
- Protocol: [Stage 0 research protocol](../../docs/research/global_macro_trading/STAGE_0_RESEARCH_PROTOCOL.md)
- Process: [PROCESS.md](../../docs/research/global_macro_trading/PROCESS.md)
- Workflow: [WORKFLOW.md](../../docs/research/global_macro_trading/WORKFLOW.md)
- Architecture: [ARCHITECTURE.md](../../docs/research/global_macro_trading/ARCHITECTURE.md)
- Journal: [JOURNAL.md](../../docs/research/global_macro_trading/JOURNAL.md)
- Stage 2 pool: [stage2_hypothesis_pool.md](../../docs/research/global_macro_trading/reports/stage2_hypothesis_pool.md)
- Research Agent role: [CONTEXT.md](CONTEXT.md)

## Separate portfolio and legacy tracks

Portfolio decisions, real-account context and execution governance belong to `llm_memory/portfolio_agent/`; do not copy them into this research checkpoint. Russian-equity TOP50/RS and fundamental research remain separate tracks. Their findings are not Global Macro evidence.
