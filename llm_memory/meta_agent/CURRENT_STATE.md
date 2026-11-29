# Meta-Agent — Current Project State

Last updated: 2026-11-29

## Canonical repository state

- Repository: `dstark713-oss/pipeline`.
- Branch: `main`.
- Current implementation is a MOEX-focused research/data foundation, not a completed trading platform.

## Research state (repository-verified)

- MOEX ISS data collection, incremental refresh, adjusted datasets and PIT TOP50 panel exist.
- Research Agent memory and staged research workflow exist under `llm_memory/research_agent/`.
- EDA2 result folders are committed through block 5.
- Block 5 report: 5,490 panel dates, 214 securities and 196,663 return observations; rolling scale distributions and cross-period relative-scale stability described. No GARCH, forecasting, ML, IC, feature-selection or trading claims.
- A provenance/status discrepancy remains between committed block 5 report and EDA2 working context. Research Agent must reconcile; Meta-Agent does not infer runtime execution from file presence.
- User-owned `daily_report.txt` remains unmodified.

## Architecture update — 2026-11-29

- Separate fundamental Investment Agent and investment sleeve retired and removed.
- Former 50/50 capital split removed. Portfolio managed as a whole; no forced exposure; cash allowed.
- Discretionary layer approved: ChatGPT shortlist (up to five) from narrative/context across futures universe; Claude and Gemini independently analyze; ChatGPT adjudicates and drafts allocation; user critiques; ChatGPT compiles final allocation.
- Initial Master Universe: IMOEX, RTS, RGBI; CNY/RUB, USD/RUB, EUR/RUB; S&P 500, Nasdaq-100; gold, silver; Brent, natural gas; coffee, cocoa; BTC, ETH, SOL. WTI explicitly excluded due to user-reported liquidity/depth and contract-cost issue.
- Research Layer unchanged. Meta-Agent maintains longitudinal observation and model evidence.
- No real trades without user approval.

## Operating boundary

Research Agent owns scientific work. Meta-Agent monitors process, model evidence, discretionary analysis, allocation proposals and longitudinal patterns. No automatic execution or invented Risk Profile constraints.

## Status

Architecture decision is user-approved. This commit documents the workflow; it does not claim that candidate scans, independent LLM analyses, validation or allocation calculations have already been performed.
