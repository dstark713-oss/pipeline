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
| 2026-12-09 | +0.04% | +0.04% | +1.18% | 0.00 pp vs SBMM; −1.14 pp vs SBMX | Not established | Portfolio tracks SBMM on the day while sharply lagging equity benchmark. No holdings/attribution data supplied; do not infer cause. |

## Running assessment

- Starting observation date: 2026-12-03 (first reported daily observation).
- Starting portfolio composition (user-reported): 5% SBER, 5% SBLB, approximately 90% SBMM; subsequent holdings may differ and are not confirmed here.
- Compounded across the four reported observations (12-03, 12-04, 12-07, 12-09; not a continuous interval because 12-08 is missing): portfolio **+0.0900%**.
- Same four-observation compound: SBMM **+0.2302%**.
- Same four-observation compound: SBMX **−0.1540%**.
- Relative difference between these four-observation compounds: portfolio −0.1401 pp vs SBMM; portfolio −0.2440 pp vs SBMX. This is not a continuous cumulative series: the 2026-12-08 daily return is missing.
- Peak-to-trough drawdown: not meaningfully estimable without verified NAV/equity series and aligned valuation cutoffs.
- Decision-quality assessment: sample remains tiny; daily benchmark-relative movements reflect exposure differences and are not alpha evidence.
- External cash flows: none reported for tracking start; flag if any daily PnL includes them.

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

## 2026-12-09 — Daily performance review

- User-reported daily returns: portfolio **+0.04%**, SBMM **+0.04%**, SBMX **+1.18%**. Portfolio matched the cash benchmark and lagged SBMX by **1.14 percentage points**.
- Compounded from the first valid observation (2026-12-03), using the reported 2026-12-03, 12-04, 12-07 and 12-09 daily observations: portfolio **+0.0900%**, SBMM **+0.2302%**, SBMX **−0.1540%**. This assumes comparable return cutoffs and no external flows; missing dates are not interpolated.
- Interpretation: today was a strong relative-equity day while the portfolio's reported return was cash-like. This is an opportunity-cost observation, not proof of persistent underinvestment or a mandate to chase. No holdings-level attribution, current holdings, futures exposures or margin/collateral snapshot was supplied.
- RS and Ridge were **not run today**. User stated they will run them on request. Do not mark the pipeline unhealthy or assume fresh ranks; request execution only if a candidate/timing decision materially depends on them.
- No trade or target-weight change is recommended solely from this daily snapshot. Today's return does not establish thesis invalidation, signal quality or sizing adequacy. Continue the approved daily cycle with macro/narrative review and live candidate hypotheses separately.
- Pending data for a stronger attribution: confirm whether today's SBMX figure is same-cutoff total return comparable with portfolio PnL; actual current holdings/weights; and any futures positions or external cash flows.


## 2026-12-10 — Reconfirmed portfolio fitness and pseudo-RL contract

The user reconfirmed that the performance-learning process remains active. This is a portfolio fitness objective, distinct from the separate physical-exercise tracking.

### Strategic fitness constraint

Target is simultaneous:
1. Portfolio total return greater than SBMX.
2. Portfolio total return greater than SBMM.
3. Portfolio maximum drawdown no deeper than SBMX over the same aligned evaluation interval.

Use comparable valuation cutoffs and return bases, adjust for external cash flows, and calculate drawdown from portfolio NAV/equity peaks. SBMX is the market participation/drawdown reference; SBMM is the cash/opportunity-cost hurdle. Daily observations are monitoring, not proof of skill. The existing aspiration of approximately 1.5x the stronger benchmark remains contextual, not a hard pass/fail threshold.

### Pseudo-RL remains active

This is a disciplined feedback and calibration loop, not an actual reinforcement-learning model:
- Record the decision state, evidence, forecast, expected mechanism, horizon, sizing and falsification/review conditions before outcome.
- Never rewrite the original forecast after observing the result.
- Later compare realized outcome with forecast and both benchmarks.
- Separate decision quality from outcome luck.
- Update reasoning/playbook only when evidence supports a change; do not optimize a rigid scalar reward or overfit to a small sample.

### Decision discipline

All PM recommendations must use a decision tree. A no-reallocation decision is acceptable only after explicitly comparing relevant alternatives and explaining why they are inferior or violate constraints, plus stating what evidence would change the decision. A bare “today without changes” conclusion is prohibited.

The PM Agent is not a signal-guessing machine. It must manage uncertainty primarily through sizing, exposure, liquidity, leverage and portfolio construction. The 50/50 spot/futures split and 6.25% spot scaffold are hypotheses that may be broken when local/global conditions and marginal opportunity economics justify it.

### Process controls

- Python sandbox only for portfolio-construction tests.
- Maximum one script per sprint; no broad parameter sweeps.
- Every meaningful intermediate session stage must be committed to GitHub before proceeding.
- Every session starts with a concise reflection of known context, capabilities, unknowns and operating constraints.

No new daily benchmark observation was supplied in this session. The last logged observation remains 2026-12-09; no current performance conclusion is inferred from this policy update.
