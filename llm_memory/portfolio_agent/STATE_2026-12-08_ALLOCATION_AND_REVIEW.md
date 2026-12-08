# Portfolio state and review checkpoint — 2026-12-08

Status: user-confirmed current allocation and next-session agenda.

## Current real allocation (user-confirmed 2026-12-08)

- TATN: 1.4%
- SBER: 5.0%
- SBLB: 5.0%
- SBMM: residual, approximately 88.6%

This supersedes the earlier allocation snapshot from 2026-12-02 (SBER 5%, SBLB 5%, residual SBMM). TATN 1.4% is now an actual user-reported holding, not merely a proposal. Do not describe the allocation as executed by the assistant; the user manually executes trades.

## Important sizing correction

The assistant previously proposed TATN at 1.4% by dividing a hypothetical 0.5% NAV loss budget by a hypothetical 35% single-name stress decline. The user accepted the recommendation as a conscious but non-final decision, then correctly challenged the method:
- An individual-name loss cap is not a portfolio construction model.
- The 1.4% TATN weight was not derived from joint covariance, correlation, correlation breakdown in drawdowns, portfolio volatility, stress testing of the combined portfolio, expected returns, or a target maximum drawdown.
- The existing 5% SBER weight was a historical starting allocation, not an output of the same sizing model.
- The result therefore does not justify why SBER should be 5% and TATN 1.4%.

Treat TATN 1.4% as the current real starting weight only. It is not a validated target weight. Do not defend it as optimal or scale it mechanically.

## Next-session priority: modal target portfolio of seven stocks

Before resuming the daily sprint, user requires a quantitatively justified target portfolio across the standing fundamental seven:
- SBER
- T (T-Technologies)
- YDEX (Yandex)
- BAZA (Basis)
- OZPH (Ozon Pharmaceuticals)
- LKOH (Lukoil)
- TATN (Tatneft)

Deliverable: target weights and an explicit quantitative rationale, not seven independent stock opinions.

Required analysis design:
1. Estimate individual volatility and joint covariance/correlation; assess window sensitivity and estimator uncertainty.
2. Compare normal-regime dependence with drawdown/stress dependence, including correlation convergence toward 1 and other common-factor shocks.
3. Estimate total portfolio volatility and risk contributions, including factor/sector concentration (oil, domestic demand, rates/credit cycle, technology, etc.).
4. Separate expected return estimates from historical realized returns, relative-strength ranks and fundamental thesis. RS is an ordinal selector, not an expected-return forecast.
5. Define target portfolio maximum drawdown (MDD) as an ex-ante constraint/target, not merely a post-optimization statistic. Test feasibility and show uncertainty.
6. Compare equal-weight, minimum-risk, return-seeking under risk constraint, and robust/compromise constructions.
7. Optimize target weights with explicit constraints and account for existing holdings, SBMM/SBLB as alternatives and liquidity/collateral.
8. Show sensitivity of weights to estimation windows, expected-return error, stress correlations and model assumptions.
9. Output each name's target weight, plausible weight range, expected-return contribution, volatility/risk contribution, stress loss contribution, thesis and inclusion/exclusion rationale.
10. Include target residual allocations to SBMM and SBLB; optimize the full portfolio, not only the seven-stock sleeve.

No fixed equal weights, arbitrary 5%/2.5% tranches, or rank-to-weight mappings. Do not invent NAV, current prices, fills, collateral or data. If essential inputs are unavailable, explicitly identify the blocker and provide a conditional analysis.

The user explicitly stated that only after this target-portfolio work will the daily sprint resume. Do not continue daily sprint workflow before this deliverable is reviewed.

## Recent cumulative performance and benchmark comparison (sparse observations)

Latest known cumulative observations: 2026-12-03, 2026-12-04, 2026-12-07, 2026-12-08.
- Portfolio cumulative return: +0.0800%
- SBMM benchmark cumulative return: +0.2302%
- SBMX benchmark cumulative return: -1.6837%
- Relative to SBMM: -0.1502 percentage points
- Relative to SBMX: +1.7637 percentage points

Important caveats:
- These are sparse cumulative observations, not a continuous daily return series.
- Portfolio pack was stale as of 2026-12-07; do not imply a verified full daily series through 2026-12-08.
- The observations are too sparse to infer robust risk-adjusted performance, beta, drawdown, tracking error or statistical significance.
- Cumulative/compounded performance is the preferred evaluation basis; ordinary one-day changes are not standalone triggers.
- Do not infer the portfolio's true time-weighted return unless cash flows and valuation timestamps are handled consistently.

## Completed quantitative hypothesis sprint — 2026-12-08

Canonical report: docs/portfolio_management/quant_hypothesis_sprint_2026-12-08.md

Unified run of 1A + 1B + 2A. All three hypotheses were REJECTED. User explicitly closed these hypotheses and rejected further low-value audit. Do not reopen or generate near-duplicate variants unless the user explicitly asks.

### 1A — RS/Ridge agreement: REJECT
- 88,880 OOS rows; 1,904 signal dates; 116 securities; sample 2016-01-13 to 2024-10-10.
- Candidate coverage 93.4%; matched primary dates 1,899/1,904.
- Date-weighted relative return: BOTH +0.892%; RS-only +0.864%; Ridge-only +1.712%; neither +0.171%.
- BOTH−RS-only +0.025%; NW 95% CI [-0.950%, +1.000%], HAC p=.95975, Holm p=.95975, bootstrap CI [-0.940%, +1.039%].
- BOTH−Ridge-only -0.823%; NW 95% CI [-1.608%, -0.038%], HAC p=.03997, Holm p=.07994, bootstrap CI [-1.567%, -0.070%].
- No incremental value from overlap. Does not invalidate standalone RS or standalone Ridge selectors. Ridge OOS history ends 2024-10-10 and is stale for current signal validation.

### 1B — RS rank displacement: REJECT
- 317,638 security-date-horizon rows; 155 securities; 2005-01-18 to 2026-12-03.
- H5 improving−stable -0.093%, NW CI [-0.209%, +0.024%].
- H5 improving−deteriorating -0.069%, NW CI [-0.197%, +0.059%].
- H20 improving−stable -0.603%, NW CI [-0.908%, -0.298%].
- H20 improving−deteriorating -0.138%, NW CI [-0.398%, +0.122%].
- Recent 5-session rank improvement adds no positive information after current rank is controlled. Does not invalidate the frozen RS 240/60 rank-level evidence.

### 2A — broad selloff / panel rebound: REJECT as a tradable rebound signal
- Source panel dates 2004-01-05 to 2026-12-08; valid daily panel returns 3,084; mean constituent coverage 98.2%.
- Trailing 5-session selloff / forward H5: extreme-state mean -0.164%, positive probability 52.9%; extreme−ordinary negative +0.037%, NW CI [-0.514%, +0.588%], bootstrap CI [-0.519%, +0.613%]; extreme−unconditional -0.247%, NW CI [-0.751%, +0.258%].
- Trailing 20-session selloff / forward H20: extreme-state mean +0.450%; extreme−ordinary negative -0.118%, NW CI [-2.415%, +2.179%]; extreme−unconditional +0.030%, NW CI [-2.036%, +2.096%].
- No reliable rebound edge. Does not prove continuation or further decline.

Combined: 1A, 1B, 2A all closed as REJECT. No automatic portfolio action follows.

## Previously accumulated quantitative knowledge

### Frozen RS validation
Validated combinations (Rank IC and Q5-Q1 spread gate passed with BH correction):
- 20-session lookback -> 20-session forward: Rank IC 0.0314; Q5-Q1 +0.901%.
- 120 -> 5: 0.0282; +0.343%.
- 120 -> 20: 0.0430; +1.290%.
- 120 -> 60: 0.0746; +3.268%.
- 240 -> 5: 0.0444; +0.464%.
- 240 -> 20: 0.0713; +1.852%.
- 240 -> 60: 0.1074; +5.297%.

RS rank outputs are ordinal selectors, not expected returns or target weights.

### Latest Stage 1 state — 2026-12-08
- PIT TOP50: 50 valid adjusted closes; complete model candidates 49; HEALTHY.
- RS 240/60 TOP10: SIBN, DOMRF, FLOT, TATN, CNRU, POSI, HEAD, VSEH, SBER, NVTK.
- Ridge Target B/H20 TOP10: TATN, SIBN, LKOH, NVTK, DOMRF, ROSN, MOEX, SBER, GMKN, FLOT.
- RS and Ridge statuses HEALTHY; Ridge OOS monitor STALE.
- The standing fundamental seven remain SBER, T, YDEX, BAZA, OZPH, LKOH, TATN. Daily shortlist is not a replacement universe.

## Portfolio constraints and preferences

- SBMM is accepted as baseline liquidity/collateral instrument; user previously reported it accepted as futures collateral at 100%, but current broker haircuts and free margin must be verified before any sizing.
- SBLB is the long-duration OFZ exposure and remains accepted; do not reopen without a trigger.
- No fixed spot/futures sleeves; shared capital pool.
- No arbitrary fixed percentage, equal-weight or rank-to-weight sizing.
- No stop orders; risk managed via sizing, portfolio exposure, liquidity, leverage, margin resilience and portfolio-level drawdown.
- User approves every portfolio change and manually places all orders. Assistant must never imply execution.
- Evaluate cumulative/compounded performance, not isolated daily PnL.
- Daily PM protocol approved 2026-12-07 remains canonical. The next-session target-portfolio request is a prerequisite added by the user on 2026-12-08 and takes priority over daily sprint resumption.
