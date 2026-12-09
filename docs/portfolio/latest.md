# Portfolio review — marginal allocation evidence pack

> **Historical evidence pack, not a current portfolio target.** PIT data cutoff: 2026-12-07. The user-approved working construction proposal dated 2026-12-09 is 50% Russian spot / 50% futures, with an initial 6.25% NAV scaffold for each of seven fundamental equities plus one OFZ ETF. This file's holdings assumptions, candidate ranks and risk tables are a dated snapshot and must be refreshed before a live decision. See `llm_memory/portfolio_agent/CURRENT_STATE.md` and `DAILY_PM_OPERATING_PROTOCOL.md`.

- Generated locally from existing repository data. PIT latest date: **2026-12-07**.
- Ridge model/training/monitoring is intentionally not modified.
- Existing RS validation is consumed as completed research; this runner does not rerun it.
- Evidence pack, not a transaction instruction. Actual holdings, futures, margin and cash flows must be confirmed by user.

## Historical execution reference (2026-12-02; current state not reconfirmed)

| Instrument | Reported weight at initial loading | Portfolio role |
|---|---:|---|
| SBER | 5% | Bank equity; credit/ROE/country risk |
| SBLB | 5% | Long-duration OFZ; rates/term-premium/fiscal risk |
| SBMM | ~90% residual | Liquid carry/opportunity-cost reserve and reported collateral |

These were initial execution weights, not a strategic target, equal-weight rule, default tranche or future sizing anchor. The 5% heuristic is retired. Current positions, NAV, futures, margin and cash flows are not reconfirmed.

Marginal capital choice: retain SBMM, add to an existing exposure, or open a new candidate. The process has no preset allocation step.

## Existing quant research — consumed, not rerun

- Current RS 240/60 and Ridge ranks are read from the existing research report. The RS validation is considered completed in the research phase and is not recalculated by this portfolio runner.
- Ranks nominate candidates only. They do not encode expected return, valuation, portfolio fit or position size.

## Current shortlist and quant cross-reference

| SECID | Fundamental shortlist | RS rank | Ridge rank | 20-session trailing | 60-session trailing | 120-session trailing |
|---|---|---:|---:|---:|---:|---:|
| BAZA | yes | — | — | -8.21% | +29.71% | +37.19% |
| CNRU | no | 4 | — | -9.08% | +28.76% | +63.39% |
| DOMRF | no | 3 | 5 | -2.59% | +0.98% | -5.33% |
| FESH | no | 2 | — | +0.03% | +20.44% | +27.17% |
| FLOT | no | 6 | 6 | -7.19% | -6.01% | -3.13% |
| HEAD | no | 8 | 9 | -9.52% | -13.37% | -6.28% |
| HYDR | no | 10 | — | -10.98% | +29.59% | +56.31% |
| LKOH | yes | — | 3 | -4.79% | +10.49% | +25.92% |
| MOEX | no | — | 10 | -4.26% | +8.80% | -4.89% |
| NVTK | no | — | 8 | -16.67% | -10.04% | -3.30% |
| OZPH | yes | — | — | -11.43% | -1.64% | +4.95% |
| POSI | no | 7 | — | +9.89% | +33.72% | +73.51% |
| ROSN | no | — | 7 | -12.66% | -12.85% | -6.41% |
| SBER | yes | 9 | 4 | -7.22% | +0.12% | -9.83% |
| SIBN | no | 1 | 2 | -7.98% | -8.67% | +9.29% |
| T | yes | — | — | -3.83% | +9.82% | +3.55% |
| TATN | yes | 5 | 1 | -12.57% | -14.72% | +1.93% |
| YDEX | yes | — | — | -12.95% | -18.73% | -17.49% |

Ranks nominate diligence only. The seven-name fundamental shortlist is not a PIT historical universe; retrospective performance of these names would be selection-biased. No quant leader auto-promoted to buy.

## Historical risk profile — 252 sessions

| SECID | 252-session return | Annualized volatility | Downside deviation | Max drawdown | Correlation with SBER |
|---|---:|---:|---:|---:|---:|
| BAZA | +29.73% | +37.58% | +25.14% | -41.83% | +40.29% |
| CNRU | +36.44% | +37.84% | +24.43% | -27.77% | +21.67% |
| DOMRF | +19.30% | +21.30% | +14.04% | -17.97% | +62.61% |
| FESH | +34.82% | +45.45% | +26.94% | -34.56% | +23.57% |
| FLOT | -5.42% | +32.17% | +20.83% | -31.41% | +33.41% |
| HEAD | -16.88% | +23.67% | +17.81% | -22.96% | +41.61% |
| HYDR | +21.11% | +39.27% | +25.60% | -47.04% | +44.47% |
| LKOH | +0.03% | +33.07% | +22.39% | -32.33% | +39.67% |
| MOEX | -11.25% | +25.09% | +17.54% | -28.50% | +42.91% |
| NVTK | -23.19% | +35.84% | +24.41% | -38.86% | +53.97% |
| OZPH | -17.20% | +27.14% | +19.61% | -32.33% | +29.87% |
| POSI | +28.31% | +40.73% | +26.25% | -43.11% | +38.74% |
| ROSN | -24.31% | +36.58% | +23.66% | -42.87% | +37.37% |
| SBER | -8.90% | +17.06% | +13.06% | -20.28% | +100.00% |
| SIBN | -2.03% | +30.46% | +21.43% | -33.80% | +41.40% |
| T | -91.41% | +25.25% | +17.90% | -93.67% | +55.55% |
| TATN | -13.23% | +37.65% | +25.71% | -39.49% | +36.84% |
| YDEX | -31.41% | +28.78% | +20.75% | -38.49% | +47.51% |

Historical single-name risk diagnostics are not forecasts or a complete portfolio covariance/stress model. They are not mapped to target weights. No 1%, 2.5% or 5% sizing convention is used.

### Pairwise correlation matrix — 252 sessions

| SECID | BAZA | CNRU | DOMRF | FESH | FLOT | LKOH | OZPH | SBER | SIBN | T | TATN | YDEX |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BAZA | +1.00 | +0.31 | +0.50 | +0.22 | +0.34 | +0.30 | +0.49 | +0.40 | +0.33 | +0.47 | +0.23 | +0.40 |
| CNRU | +0.31 | +1.00 | +0.21 | +0.18 | +0.24 | +0.25 | +0.26 | +0.22 | +0.07 | +0.25 | +0.24 | +0.29 |
| DOMRF | +0.50 | +0.21 | +1.00 | +0.23 | +0.29 | +0.33 | +0.46 | +0.63 | +0.35 | +0.53 | +0.27 | +0.47 |
| FESH | +0.22 | +0.18 | +0.23 | +1.00 | +0.33 | +0.35 | +0.23 | +0.24 | +0.26 | +0.27 | +0.33 | +0.29 |
| FLOT | +0.34 | +0.24 | +0.29 | +0.33 | +1.00 | +0.54 | +0.38 | +0.33 | +0.49 | +0.46 | +0.52 | +0.37 |
| LKOH | +0.30 | +0.25 | +0.33 | +0.35 | +0.54 | +1.00 | +0.49 | +0.40 | +0.59 | +0.56 | +0.75 | +0.50 |
| OZPH | +0.49 | +0.26 | +0.46 | +0.23 | +0.38 | +0.49 | +1.00 | +0.30 | +0.41 | +0.63 | +0.39 | +0.56 |
| SBER | +0.40 | +0.22 | +0.63 | +0.24 | +0.33 | +0.40 | +0.30 | +1.00 | +0.41 | +0.56 | +0.37 | +0.48 |
| SIBN | +0.33 | +0.07 | +0.35 | +0.26 | +0.49 | +0.59 | +0.41 | +0.41 | +1.00 | +0.53 | +0.64 | +0.40 |
| T | +0.47 | +0.25 | +0.53 | +0.27 | +0.46 | +0.56 | +0.63 | +0.56 | +0.53 | +1.00 | +0.53 | +0.75 |
| TATN | +0.23 | +0.24 | +0.27 | +0.33 | +0.52 | +0.75 | +0.39 | +0.37 | +0.64 | +0.53 | +1.00 | +0.47 |
| YDEX | +0.40 | +0.29 | +0.47 | +0.29 | +0.37 | +0.50 | +0.56 | +0.48 | +0.40 | +0.75 | +0.47 | +1.00 |

This matrix describes historical co-movement only. It does not include SBLB, SBMM, futures or any unreported holdings.

## SBER — valuation bridge sensitivity

- 9M26 IFRS net profit RUB 1.5299tn, ROE 24.0%, H20.0 capital ratio 13.7% after RUB 850.2bn Q3 distribution; provider P/B range 0.68–0.76x.
- Stable-growth justified P/B = (ROE − g)/(CoE − g), shown as a sensitivity only. g=5% nominal; CoE scenarios 20/23/26%; normalized ROE 16/20/24%.
| Normalized ROE | P/B at CoE 20% | P/B at CoE 23% | P/B at CoE 26% |
|---:|---:|---:|---:|
| 16% | 0.73x | 0.61x | 0.52x |
| 20% | 1.00x | 0.83x | 0.71x |
| 24% | 1.27x | 1.06x | 0.90x |
- At observed provider P/B 0.68–0.76x, implied sustainable ROE spans approximately 14.6%–21.2% across CoE 20–26% and nominal g 3–6%.
- CoE grid is a scenario, not an observed estimate: approximately 17% long sovereign-yield reference plus 3/6/9 percentage-point equity premium. The sovereign yield itself contains inflation/term/liquidity premia and is not a clean risk-free rate.

## SBLB — working baseline retained

- The current PM cycle does not reopen SBLB or spend priority research capacity on a full curve decomposition. The existing economic thesis is treated as sufficiently robust relative to the alternatives for this review.
- Reopen only if inflation/fiscal/term-premium evidence materially changes, ETF structure/costs/liquidity change, or the portfolio needs to rebalance duration and liquidity risk.

## Marginal allocation process

- Compare SBMM, additions to existing positions and new candidates on forward total return, scenario loss, portfolio overlap, liquidity and collateral opportunity cost.
- No preset percentage, equal-weight rule or rank-to-weight mapping. Position size must be an output of the unified portfolio risk/capital constraints.
- The -15% / -25% / -30% drawdown guide is an intervention protocol, not a per-position loss budget.

## Limitations and next pass

- Adjusted-price history is used for historical risk diagnostics; corporate-action, delisting, stale-price and tradability treatment still matter.
- The risk table is single-name only. Current spot holdings, futures notional, NAV, free/reserved collateral and an explicit incremental stress-loss budget are not available in this report.
- Approved macro anchor: Russia stagnation with elevated recession risk, not established recession. Fiscal deficit, restrictive rates and weak civilian private activity weigh on broad risk-taking; sector/company dispersion remains material.
- Candidate fundamental screen: docs/portfolio/quant_candidate_marginal_review_2026-12-07.md.
- Next PM pass: complete normalized economics for SIBN/CNRU/DOMRF/FLOT, keep FESH gated pending operating recovery, then combine portfolio stress/covariance with current holdings and futures. No preset allocation step.
