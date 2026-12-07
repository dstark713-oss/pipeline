# Portfolio review — superseded first-pass diagnostics

> **Superseded on 2026-12-07:** the previous interim no-trade wording was not accepted as a final PM decision. The 5% sizing heuristic is retired. See `quant_candidate_marginal_review_2026-12-07.md` and the updated runner. Regenerate this report locally after pulling the latest code.

- Generated locally from existing repository data. PIT latest date: **2026-12-07**.
- Ridge model/training/monitoring is intentionally not modified in this work item.
- Evidence pack, not a transaction instruction. Actual holdings, futures, margin and cash flows must be confirmed by user.

## Portfolio starting point (last user-confirmed; not reconfirmed)

| Instrument | Weight | Portfolio role |
|---|---:|---|
| SBER | 5% | Bank equity; credit/ROE/country risk |
| SBLB | 5% | Long-duration OFZ; rates/term-premium/fiscal risk |
| SBMM | ~90% | Liquid carry/opportunity-cost reserve and reported collateral |

Marginal capital choice: SBMM, add to existing exposures, or rotate into a better risk-adjusted candidate. No fixed invested quota.

## H1 — PIT RS 240/60 contains H20 cross-sectional information

- Formation dates: 2875 (2015-05-27 to 2026-11-15).
- Each historical formation date uses its PIT TOP50 cohort; rank by adjusted-price return t-240 to t-60; outcome is t to t+20.
- Top10 mean H20: mean +1.053%; median +0.995%; positive 56.9% (n=2875); PIT cohort equal-weight mean H20: mean +0.351%; median +0.655%; positive 55.9% (n=2875).
- Top10 minus cohort mean: mean +0.702%; median +0.419%; positive 56.3% (n=2875).
- Top10 minus bottom10 spread: mean +1.217%; median +1.001%; positive 57.3% (n=2875).

Overlapping forward windows are dependent. Treat mean/median/hit-rate as descriptive, not significance or expected portfolio return. No fees, liquidity constraints, execution delay, concentration caps or SBMM carry. Cheap hypothesis screen, not proof of investable alpha.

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

## Portfolio-linked hypotheses and decision gates

### H2 — SBER: sustainable ROE supports valuation discount narrowing
- Existing dated valuation memo: 9M26 IFRS net profit RUB 1.5299tn, ROE 24.0%, H20.0 capital ratio 13.7% after RUB 850.2bn Q3 distribution; provider P/B range 0.68–0.76x.
- Bridge to calculate: normalized ROE after credit-cycle adjustment → CoE decomposition (risk-free/sovereign, equity risk, structural risks) → sustainable growth from retention × ROE → justified P/B/residual-income sensitivity → implied market ROE and margin of safety.
- Explicit sensitivity bridge (stable-growth justified P/B = (ROE − g)/(CoE − g), g=5% nominal; CoE scenarios 20/23/26%, normalized ROE 16/20/24%):
- CoE grid is a scenario, not an observed estimate: approximately 17% long sovereign-yield reference plus 3/6/9 percentage-point equity premium. The sovereign yield itself contains inflation/term/liquidity premia and is not a clean risk-free rate.
| Normalized ROE | P/B at CoE 20% | P/B at CoE 23% | P/B at CoE 26% |
|---:|---:|---:|---:|
| 16% | 0.73x | 0.61x | 0.52x |
| 20% | 1.00x | 0.83x | 0.71x |
| 24% | 1.27x | 1.06x | 0.90x |
- At observed provider P/B 0.68–0.76x, implied sustainable ROE spans approximately 14.6%–21.2% across CoE 20–26% and nominal g 3–6%.
- Adding SBER increases single-bank and Russian equity beta. Compare incremental expected return against SBMM and correlated futures exposure, not a share-price target.
- Runner computes price horizons and quant ranks but does not fabricate CoE or fair value. Valuation input reconciliation is assigned next.

### H3 — SBLB: original duration thesis live but unverified
- Entry thesis: reinvestment-risk hedge and potential capital gain if market yields decline more than priced; total return must beat SBMM after costs/tax.
- Equity panel has no reliable SBLB total-return history or synchronized OFZ curve. Carry/roll-down/duration attribution cannot be honestly tested from this dataset.
- Gate: obtain ETF total-return history, benchmark/holdings/duration and dated OFZ curve; decompose carry, roll-down and yield-change; compare expected return vs SBMM and term-premium stress.

### H4 — candidate rotation is portfolio-relative, not momentum chasing
- Combine quant nomination with prior seven-name valuation/scenario/catalyst work, normalized FCF/ROE, valuation, liquidity, factor overlap and stress loss.
- No mechanical 5% allocation to a quant leader. This is a diligence queue, not a rebalance instruction.

## Corrected interim portfolio stance

**No immediate weight change pending local data validation and valuation completion.** This is not a reaffirmed strategic no-trade: the previous decision was under-researched. Last confirmed weights are temporary operational reference only; SBLB and SBER theses are reopened against marginal SBMM capital.

### Allocation decision gates
- SBER add: bridge shows attractive risk-adjusted expected return vs SBMM and stress/margin/overlap checks pass.
- SBER reduce: normalized ROE/credit/capital outlook materially worsens or valuation no longer compensates risk; not one-day price weakness.
- SBLB add: forward curve/total-return decomposition supports excess return over SBMM with acceptable term-premium downside.
- SBLB reduce: thesis invalidation (persistent inflation/fiscal/term-premium repricing or ETF structure/cost issue), not price weakness alone.
- Rotate SBMM only when candidate valuation and whole-portfolio marginal risk dominate liquidity/collateral value.

## Limitations and next pass

- Adjusted-price history as available; corporate-action, delisting, stale-price and tradability treatment needs audit before interpreting H1 as strategy result.
- No futures positions, broker margin, current holdings/NAV, flows or free collateral are read or inferred.
- Approved macro anchor: Russia stagnation with elevated recession risk, not established recession. Fiscal deficit, restrictive rates and weak civilian private activity weigh on broad risk-taking; sector/company dispersion remains material.
- Next PM pass after user execution: validate H1 output, complete SBER bridge, obtain bond curve/SBLB data, compare marginal 5% alternatives and submit second-pass allocation decision.
