# Portfolio Performance & Learning Log

Status: active from 2026-12-03. Initial portfolio loading was excluded; first valid observation received for 2026-12-03.

## Operating rules

- The user provides daily PnL for the whole portfolio, SBMM and SBMX.
- Record compact daily observations and maintain cumulative context; do not create a large CSV or unnecessary raw ledger.
- Compare absolute portfolio performance with both references: SBMM (cash/opportunity cost) and SBMX (Russian equity-market opportunity).
- Long-run ambition is approximately 1.5x the stronger benchmark return. Treat this as a contextual aspiration, not a hard pass/fail threshold. If the equity market rallies strongly and the portfolio lags, investigate missed participation; do not chase risk mechanically.
- Portfolio drawdown guide: -15% reduce working risk/sizing; -25% reduce further and reassess; -30% stop opening/trading risk pending explicit review and authorization to resume. No automatic liquidation is implied.
- Futures: fast feedback at trade and trade-series level.
- Investments: slower, event- and thesis-based assessment. Daily PnL is monitored but does not mechanically grade a long-horizon thesis.
- Separate outcome from decision quality. A gain does not prove a good decision; a loss does not prove a bad decision.
- Prefer contextual LLM judgment over a rigid scalar reward function or hard-coded coefficients. Explain material trade-offs and guard against hindsight rationalization.
- Adjust PnL for deposits/withdrawals and other external flows. Measure drawdown from peak portfolio equity/NAV. Compare benchmarks on aligned dates and comparable return bases. Flag missing data.

## Compact daily record

| Date | Portfolio | SBMM | SBMX | Daily relative gaps | Drawdown | Note |
|---|---:|---:|---:|---|---:|---|
| 2026-12-03 | +0.03% | +0.04% | +0.29% | −0.01 pp vs SBMM; −0.26 pp vs SBMX | Not established | One observation only. No action trigger. |
| 2026-12-04 | +0.06% | +0.11% | −0.61% | −0.05 pp vs SBMM; +0.67 pp vs SBMX | Not established | Second observation. Portfolio retained liquidity and avoided most equity-market decline; no action trigger. |
| 2026-12-07 | −0.04% | +0.04% | −1.00% | −0.08 pp vs SBMM; +0.96 pp vs SBMX | Not established | Third valid observation. Broad market drawdown; no automatic add/reduce trigger. RS/Ridge refreshed and reviewed. |

## Running assessment

- Starting observation date: 2026-12-03 (first reported daily observation).
- Starting portfolio composition (user-reported): 5% SBER, 5% SBLB, approximately 90% SBMM.
- Cumulative portfolio return since start, compounded: **+0.0500%**.
- Cumulative SBMM return since start, compounded: **+0.1901%**.
- Cumulative SBMX return since start, compounded: **−1.3185%**.
- Cumulative relative gap: portfolio −0.1401 pp vs SBMM; portfolio +1.3685 pp vs SBMX.
- Peak-to-trough drawdown: not meaningfully estimable from two daily return observations without a verified NAV/equity series and aligned valuation cutoffs.
- Decision-quality assessment: insufficient evidence; two days are not a meaningful strategy sample. The 2026-12-04 relative outperformance vs SBMX is largely explained by the portfolio's low equity beta and should not be mistaken for alpha.
- External cash flows: none reported for the tracking start; ask/flag if a later PnL figure may include them.


## 2026-12-07 — Decision review / explainability protocol

- User-reported daily returns: portfolio −0.04%, SBMM +0.04%, SBMX −1.00%; gaps −0.08 pp vs SBMM and +0.96 pp vs SBMX.
- Compounded since first valid observation (2026-12-03): portfolio +0.0500%, SBMM +0.1901%, SBMX −1.3185%. These calculations assume aligned daily return bases and no external flows.
- Latest RS 240/60 + Ridge H20 report dated 2026-12-07: both current signal statuses HEALTHY; historical OOS monitor STALE (788 days old). RS ranks SBER 9th, TATN 5th; Ridge ranks SBER 4th, TATN 1st, LKOH 3rd, SIBN 1st/2nd across RS/Ridge, FLOT 6th in both, DOMRF 3rd/5th. Rankings are ordinal scores, not expected returns or sizing.
- Market snapshot at 18:32 MSK: IMOEX −1.01%, breadth 182 decliners/61 advancers/7 flat (72.8% decliners); SBER reported −2.09%; RGBI price −0.15%; RVI +5.02%. Daily cross-sectional weakness, not enough to invalidate medium-horizon signal.
- Decision: no reallocation today. SBER already at reported 5% initial target; don't add above target without completed ROE–CoE–growth/valuation bridge and risk/margin check. Do not cut solely on one-day underperformance. SBLB not increased given persistent long-duration fiscal/inflation premium. Maintain reported 5% SBER / 5% SBLB / residual SBMM pending holdings, futures margin and valuation review.
- Learning note: distinguish market direction from cross-sectional signal; current signal health does not validate stale OOS performance. Ranking evidence may nominate diligence candidates but does not independently authorize capital.
- User requested an inspectable decision protocol: present evidence ledger, causal/economic interpretation, quant tool output, alternatives, assumptions, uncertainty, decision and falsification/trigger criteria before finalizing; user challenge leads to explicit correction and second-pass decision. Do not expose hidden chain-of-thought; provide this auditable rationale instead.

## 2026-12-07 — PM process correction

- User rejected the interim allocation conclusion as incomplete. The reasoning protocol was accepted; the decision itself was not.
- Failure: the PM treated the initial 5% loading heuristic as if it were a valid future sizing convention, then used it as a comparison unit. This was not supported by expected return, valuation, covariance, liquidity, stress loss or portfolio optimization.
- Correction: 5% is retired as a default position size, tranche, equal-weight convention or rank-to-weight mapping. The initial SBER/SBLB weights remain historical execution context only.
- RS validation was already completed in the research phase. The PM runner now consumes current RS/Ridge ranks without reproducing the validation.
- SBLB's economic thesis is retained as the working baseline; no new curve/ETF audit is prioritized absent a material macro/curve/ETF or portfolio-level trigger.
- Quant candidates SIBN, FESH, DOMRF, CNRU and FLOT received a first-pass fundamental and marginal portfolio screen. See `docs/portfolio/quant_candidate_marginal_review_2026-12-07.md`.
- The next allocation must be derived from marginal forward return versus SBMM, scenario loss, portfolio covariance/common-factor exposure, liquidity, free collateral and stressed margin. The -15% / -25% / -30% drawdown guide is not a per-position risk budget.
- Missing actual holdings, futures, NAV, free/reserved collateral and explicit incremental stress-loss capacity must be stated as blockers. Do not invent a round-number weight to conceal missing inputs.


## 2026-12-07 — Approved daily PM learning protocol

- User approved the daily PM operating cycle documented in `../../llm_memory/portfolio_agent/DAILY_PM_OPERATING_PROTOCOL.md`.
- Daily workflow: pipeline/evidence review; immutable forecast-before-outcome and decision review; macro/information refresh; prioritized local research agenda; tool gate; economic/statistical/event-driven hypothesis testing; candidate list; user-approved portfolio-test/construction/sizing proposal; learning-log update.
- Scope includes short-, medium- and long-horizon opportunities, including short-term speculation. Economic mechanisms remain foundational; statistics complements them. Seek small repeatable edges rather than perfect results.
- Pseudo-RL is a disciplined feedback/calibration journal, not actual RL. Forecasts are recorded before outcomes and never retrospectively rewritten.
- Preserve the standing fundamental seven and RS/Ridge as continuing inputs. The 2026-12-07 SIBN/CNRU shortlist is not a permanent universe change.
- Portfolio construction, test design and sizing require user approval. No autonomous execution.
