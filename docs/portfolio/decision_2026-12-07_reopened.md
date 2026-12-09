> **Historical decision record (2026-12-07).** Its holdings snapshot, candidate shortlist and no-fixed-sleeve assumptions are superseded by the user's 2026-12-09 portfolio policy and latest known holdings in `llm_memory/portfolio_agent/CURRENT_STATE.md`. Retained for audit history only.

# Portfolio decision revision — 2026-12-07 (reopened)

Status: first-pass no-trade decision withdrawn as inadequately researched. This is a corrected interim decision, not a new order instruction. Ridge implementation is explicitly out of scope for this pass.

## Mandate and current state

Portfolio is managed as one capital pool, not as a hunt for isolated winners. Last user-confirmed holdings: 5% SBER, 5% SBLB, residual ~90% SBMM. Actual current weights, cash flows, futures positions, margin occupancy and free collateral are unverified.

The capital decision is marginal: does the next unit of risk-adjusted capital belong in SBMM, existing SBER, existing duration exposure SBLB, or another Russian spot candidate? A candidate must improve portfolio economics after factor overlap, liquidity and drawdown/margin resilience.

## Macro-to-portfolio transmission

Approved Russia regime (research cut-off 1 Dec): stagnation with elevated recession risk, not confirmed recession. 2026 Q3 GDP +1% y/y and CBR 2026 forecast +0.5–1.0% coexist with private activity weakness, PMI near 50, declining non-resource private payment flows, corporate profit/capex pressure, high interest burden and fiscal deficit/OFZ supply risk.

Transmission:
- Restrictive policy and weak civilian private demand → credit affordability and borrower resilience risk → SBER normalized CoR/ROE and capital/payout uncertainty. A high current ROE and low P/B are attractive but not sufficient to increase concentration without the valuation bridge.
- Inflation persistence, deficit and issuance/term premium → long-end OFZ yields may remain elevated even if policy rate starts easing → SBLB has asymmetric duration drawdown risk. Conversely, falling inflation and yields can produce price gains beyond SBMM carry. The original thesis is relative-to-priced-path, not “CBR will cut”.
- Weak private demand and expensive funding discriminate among candidates: cash conversion, debt maturity/refinancing and pricing power matter more than headline revenue growth.
- Macro backdrop argues against broad beta additions without compensation, but does not establish that every equity is inferior to cash. Cross-sectional dispersion and valuation gaps can still justify selective exposure.

## New information and quant signal

7 Dec market snapshot previously checked: IMOEX -1.01%, broad breadth 182 decliners/61 advancers/7 flat, SBER about -2.09%, RGBI price -0.15%, RVI +5.02%. This is a single risk-off session; it does not by itself invalidate SBER, the bond thesis or the approved regime.

Fresh current quant report 7 Dec (signals, not portfolio optimizer):
- RS 240/60: SIBN #1, FESH #2, DOMRF #3, CNRU #4, TATN #5, FLOT #6, POSI #7, HEAD #8, SBER #9, HYDR #10.
- Ridge H20: TATN #1, SIBN #2, LKOH #3, SBER #4, DOMRF #5, FLOT #6, ROSN #7, NVTK #8, HEAD #9, MOEX #10.
- Historical OOS evidence is stale (last 10 Oct 2024). It cannot be cited as current validation. Ridge model itself is not altered in this task.
- Cross-signal candidates SIBN, TATN, FLOT, DOMRF and SBER; LKOH is Ridge-only. These are diligence nominations. Scores are ordinal and not expected returns.

## Fundamental candidate comparison for marginal capital

| Candidate | Prior valuation / thesis evidence | Portfolio implication / current research priority |
|---|---|---|
| SBER | P/B provider range 0.68–0.76x; 9M26 ROE 24%, profit RUB 1.53tn; CoR/credit cycle and capital distribution remain risks | Existing 5%; strongest risk-adjusted bank valuation case in prior shortlist, but same country/equity beta. Complete ROE–CoE–Growth bridge before adding. |
| T | P/E ~3.5x, P/B ~0.94x; 9M CoR 5%, NPL 7%, rapid credit growth | Apparently cheap/high ROE but higher credit-growth and CoR uncertainty; not a clean substitute for SBER. |
| YDEX | Adjusted P/E ~7–8x and EV/EBITDA provider range ~4.0–5.6x; CAPEX, data-centre risk, withdrawn guidance and FCF normalization | Potential value gap, but infrastructure/capex/technology and equity-beta overlap. Require normalized FCF and current disclosure reconciliation. |
| LKOH | P/FCF reference ~6.4x, 2026E EV/EBITDA ~1.9x; overseas asset access, sanctions, netback and sustaining CAPEX unresolved | Ridge #3 nomination plus value case; commodity/geopolitical factor is diversifying from bank but tail risk cannot be priced from low multiple alone. |
| TATN | P/E ~8.2x, P/FCF ~10.9x, EV/EBITDA ~1.9x; comparable consolidated IFRS data lag and FCF reconciliation | Strong quant consensus (RS #5/Ridge #1) but less compelling cash-flow valuation than LKOH. Needs latest normalized FCF/netback check before capital. |
| OZPH | P/E ~7x, EV/EBITDA ~5.1x; normalized FCF quality, working capital and floating debt are concerns | Cheap earnings but questionable cash conversion; not automatically defensive. |
| BAZA | P/E ~13–14x, EV/OIBDA ~7x; 9M negative FCF, large receivables | Growth/recurring revenue potential, but small/liquidity and cash-conversion risk; no quant nomination surfaced. |
| SIBN / FLOT / DOMRF / FESH / CNRU / POSI / HEAD / HYDR / ROSN / NVTK / MOEX | Quant nominations not all present in completed fundamental shortlist | Do not buy unseen names. Extend issuer/sector/fundamental work only for strongest portfolio-relevant candidates after inexpensive signal validation. |

## Corrected interim decision

1. **Do not declare the previous no-trade a validated allocation decision.** It is withdrawn as a process conclusion.
2. **Do not automatically rebalance based on one session or quant rank.** No new execution is authorized; user retains order approval.
3. **Treat current 5% SBER / 5% SBLB / residual SBMM only as the last confirmed operational holdings**, pending user verification, not as an affirmed optimal allocation.
4. **Reopen the SBLB thesis** and compare expected total return vs SBMM. No evidence yet in equity panel to calculate bond carry/roll-down/duration attribution; require ETF total-return history, effective duration and dated OFZ curve. No reduce/add inference from the -0.15% session.
5. **SBER bridge is now an assigned calculation, not a precondition left to the user:** normalized sustainable ROE; CoE components and uncertainty; retention/payout and growth; justified P/B/residual-income sensitivity; market-implied ROE; valuation margin of safety; expected return vs SBMM; stress and overlap with futures.
6. **Quant shortlist must be checked against PIT history and risk**, beginning with lightweight RS 240/60 historical H20 test on existing panel. This validates/invalidates nomination utility; it does not claim an investable alpha strategy.
7. **No candidate is yet authorized for a fixed 5% add.** Capital allocation will be reconsidered after reproducible screen output and the SBER/SBLB bridge, with SBMM's collateral/liquidity value explicitly included.

## What changes the decision

- SBER: bridge shows durable high ROE after normalized credit losses and risk-adjusted excess return over SBMM with sufficient margin of safety; conversely credit/capital deterioration or inadequate excess return argues reduce/hold.
- SBLB: expected total return beats SBMM after costs/tax and curve-implied path, with acceptable term-premium stress; persistent inflation/fiscal/issuance repricing or poor instrument economics invalidates/reduces thesis.
- Candidate rotation: evidence survives a point-in-time test, valuation and normalized cash-flow diligence, and improves the whole portfolio's marginal risk-adjusted return without exhausting collateral liquidity.
- Macro: broad private-sector recovery plus disinflation would permit higher risk budget; persistent broad contraction, inflation reacceleration or fiscal/term-premium stress would favor lower duration/equity beta.

## Process correction

PM analysis is portfolio-first:
macro change → transmission into held exposures and alternatives → thesis changes → candidate set → reproducible quant/fundamental tests → marginal allocation and stress → decision and falsification triggers.
No “top movers” or “good trades” list may substitute for portfolio construction.


## Superseding user challenge — 2026-12-07

The prior interim "no immediate weight change" wording is not an accepted portfolio decision. The user explicitly rejected the decision as incomplete. This addendum supersedes any reading of that interim stance as a final PM decision.

- The user accepts the reasoning protocol but does not accept the allocation decision.
- The initial 5% SBER / 5% SBLB loading was an implementation heuristic, not a model-derived target. The 5% heuristic is retired and must not be used as a default position size, tranche, equal-weight convention or unit of allocation.
- Existing RS validation is considered completed in the research phase. Do not rerun or rebuild it in this PM cycle. Consume its current ranks as candidate nominations.
- SBLB's economic thesis is retained as the working baseline for this cycle. Do not reopen it absent a material change in macro/curve/ETF conditions or a portfolio-level reason.
- Quant nominees requiring comparable fundamental work: SIBN, FESH, DOMRF, CNRU and FLOT. First-pass fundamental and marginal comparison is recorded in `docs/portfolio/quant_candidate_marginal_review_2026-12-07.md`.
- The next decision must compare the marginal use of capital across SBMM, existing holdings, new spot candidates and futures exposures. It must compare portfolio contribution and risk, not company attractiveness in isolation.
- Position sizing must be economically or quantitatively derived from forward excess return, scenario loss, portfolio covariance/common-factor exposure, liquidity, free collateral and stressed margin. The -15% / -25% / -30% drawdown guide is not a per-position loss budget.
- Current actual holdings, NAV, futures, reserved/free collateral and incremental stress-loss capacity remain unconfirmed. No exact position size is approved until these are reconciled.
- This is not a no-trade conclusion. It is an unfinished allocation decision with a defined execution path.


## Addendum — final sprint scope (2026-12-07)

The active candidate universe for this sprint is narrowed to **SIBN and CNRU only**. All other equity candidates from the first-pass screen are excluded from further diligence and are not to be reintroduced without a new material trigger. The completed RS validation remains an input; do not rerun it.

The completed two-candidate review is in `quant_candidate_marginal_review_2026-12-07.md`. Its marginal-capital conclusion is to retain SBMM for now: SIBN's base-case total return does not clear the cash hurdle by enough for its operating, tax, FX and leverage risks; CNRU's offer spread is attractive only above a calculable success-probability hurdle, but public evidence does not establish that the 50%+1 tender threshold will be met. No new allocation or position size is approved.

The 5% initial-loading heuristic remains retired. Actual holdings, NAV, futures, free/reserved collateral and portfolio stress capacity have not been reconfirmed, so no weight is inferred.

### Data-quality incident: T reverse split

The T price series contains an unadjusted reverse split. The resulting historical return and drawdown metrics are invalid. This is recorded as a research/data-quality process failure: the corporate-action control did not catch the event before the series entered the review. Why it escaped detection is unknown; no root cause is invented. Per user instruction, do not correct the series, rerun affected diagnostics or alter the pipeline in this sprint. Ridge OOS/model/features/monitoring also remain untouched.
