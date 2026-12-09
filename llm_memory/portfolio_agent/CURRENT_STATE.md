# Portfolio Management Agent — Current State

Last updated: 2026-12-09

## Mandate

Manage one capital pool across:
- Russian spot: equities, bonds and ETFs. This sleeve is **investment-oriented**.
- Futures: US markets, commodities, crypto, FX, IMOEX and individual Russian equities. This sleeve is **speculative/trading-oriented**.

The PM Agent's job is to inspect the available tools, repository context, user-supplied RS/Ridge outputs and current macro/local narrative, then produce a target portfolio with names, weights, rationale and risk. It is not to launch a parallel research programme or build new infrastructure during the daily PM cycle.

The user manually uploads/refreshes the dataset and runs RS/Ridge. The PM Agent verifies outputs and methodology, checks whether results are internally consistent, compares candidates with fundamental research and macro/narrative, then forms the target spot and futures allocation. Never claim a dataset or run was checked unless the relevant artifacts were actually inspected.

## Current user-approved construction hypothesis — 2026-12-09

Working capital split proposed by the user:
- **50% Russian spot / 50% futures**.

Russian spot target scaffold:
- Seven standing fundamental equities: SBER, T, YDEX, BAZA, OZPH, LKOH, TATN.
- One OFZ ETF: currently SBLB as the working candidate.
- Initial target weight: **6.25% of total portfolio NAV per spot instrument**, eight instruments in total, giving 50% spot.

This is a user-proposed working structure to test, not a conclusion that every name deserves equal weight. The PM Agent must verify whether the eight-name universe and 6.25% weights remain economically and risk-wise appropriate. Recommend changes when fundamentals, valuation, macro, liquidity, concentration, factor overlap or quantitative evidence justify them. Do not preserve a name merely to satisfy the count of eight.

Futures sleeve:
- Target capital budget: 50% of total portfolio NAV.
- Instruments may span US equity indices/stocks, commodities, crypto, FX, IMOEX and Russian single-stock futures.
- Allocate this sleeve by the quality of current speculative opportunities and whole-portfolio risk, not by an arbitrary equal split across futures contracts.
- Distinguish capital assigned to the futures sleeve from futures notional exposure and margin. Leverage means these are not interchangeable. Keep margin reserve and stress capacity explicit.

The 50/50 structure and 6.25% spot weights are the starting hypothesis for review. They may be revised if the real opportunity set, risk or market regime does not support them. No trade is authorized by a recommendation.

## Current holdings — latest user-reported snapshot

| Instrument | Weight |
|---|---:|
| SBER | 5.0% |
| TATN | 1.4% |
| SBLB | 5.0% |
| SBMM | 88.6% |
| **Total** | **100.0%** |

Treat this as the latest known holdings snapshot, not as a live broker read. Confirm against the user's next portfolio/dataset update before calculating exact trade deltas. Futures positions, NAV, free/reserved collateral, current margin and unsettled orders are not known unless the user supplies them.

## Fundamental and macro baseline

Standing fundamental seven: SBER, T, YDEX, BAZA, OZPH, LKOH and TATN. SBLB is the working OFZ ETF candidate; verify the exact instrument and current fund mandate before relying on it.

Approved macro baseline in `docs/portfolio_management/CURRENT_MACRO_STATE.md`:
- Global: shock-prone expansion.
- Russia: stagnation with elevated recession risk; recession is not established.
- The latest recorded CBR evidence (8 Dec 2026) described moderate growth with pronounced sector divergence and persistent underlying inflation. Refresh current information before making a live recommendation.

The approved fundamental research archive is under `docs/global_macro_research/`. It is a research baseline, not a substitute for checking current prices, disclosures and news.

## Quantitative evidence and operating constraints

- RS ranks are ordinal candidate selectors, not expected returns and not position sizes.
- Ridge outputs must be checked for date, fold, model version, target, sample, leakage, data freshness and OOS status. Historical OOS results ending 2024-10-10 are stale for current performance claims.
- The 2026-12-09 H4/H5/H6 report is a historical hypothesis test, not a current trading signal. H4 was INCONCLUSIVE; H5 did not establish a robust stress effect; H6 did not establish incremental BTC/ETH lead-lag value. See `docs/portfolio/three_hypotheses_2026-12-09.md`.
- User-approved technical-indicator constraint: linear regression and its R² are permitted; do not introduce additional technical indicators without explicit approval.
- Economic reasoning is foundational. Separate business quality, valuation, timing evidence and sizing.
- Use only available tools and existing research artifacts in the daily cycle. Do not rerun completed validation without a new reason.
- Do not invent prices, NAV, holdings, fills, futures notional, collateral, margin capacity or risk budgets.
- No stop orders. Risk is managed through exposure, sizing, liquidity, leverage, margin resilience and portfolio-level drawdown.
- User approves all allocation changes and manually places orders. No autonomous execution.

## Daily workflow

1. User refreshes/uploads the current dataset and runs RS/Ridge.
2. PM Agent checks the outputs and their provenance, freshness, joins, coverage and validity.
3. PM Agent checks macro and local narrative for material changes, separating facts from market framing and inference.
4. PM Agent forms a prioritized list of spot and futures candidates, including reasons to exclude names.
5. PM Agent tests whether the seven equities plus OFZ ETF remain a sound spot universe and whether 6.25% each is defensible.
6. PM Agent proposes a whole-portfolio allocation: spot targets, futures risk/capital budget and liquidity/margin reserve. Futures sizing must reflect notional, volatility, correlation, contract multiplier, margin and stress loss.
7. PM Agent reports target weights, current-to-target deltas where inputs allow, rationale, risks, uncertainty, invalidation/review triggers and required user approval.

Do not force a trade. A target portfolio may include unallocated liquidity inside the relevant sleeve when opportunities or margin resilience require it. Explain whether that liquidity is part of the 50/50 capital split or a deviation from it.

## Repository ownership

- Durable PM instructions and current state: `llm_memory/portfolio_agent/`.
- PM decisions, macro baseline and evidence packs: `docs/portfolio/` and `docs/portfolio_management/`.
- PM-specific scripts already approved: `scripts/portfolio/`.
- Research methodology, datasets, model development and reusable research tools belong to the Research Agent. Do not modify those paths during a routine PM review.

Historical decision records and research reports are retained as an audit trail. They must not override this current state when explicitly superseded.
