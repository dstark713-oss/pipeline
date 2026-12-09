# PM Review — user challenge to 2026-12-09 construction

Date: 2026-12-10
Status: analytical checkpoint; not an execution instruction and not a final approved target.

## Operating scope
- No futures are used in the current portfolio cycle.
- Search for speculative opportunities only in Russian listed equities.
- Do not commit the no-futures operating reminder as a permanent rule; user will restate it when needed.
- No current non-Russian cross-asset datasets or quantitative tools are available. Reopen those markets only when current datasets and quantitative tools are supplied.

## Review of previous target

### SBER
Previous proposed increase from 5% to 10% is withdrawn. Current signals support inclusion (RS 240/60 rank 9; Ridge Target B/H20 rank 3), and Stage 4 business-quality review rates Sber highly. However, the available evidence does not establish that doubling the position improves expected portfolio return enough to justify the incremental concentration. 9M26 H20.0 capital ratio was 13.7%, down 1.4pp during Q3 after distributions; credit-cycle sensitivity remains. Working stance: retain 5%; reconsider 7.5% only after valuation and marginal portfolio-risk comparison. No 10% target currently.

### TATN
5% accepted as a working position size. Strong signal convergence (RS #2, Ridge #1), high-quality integrated business, positive 1H26 FCF and net cash. Keep size below SBER because FCF/earnings normalization and governance considerations remain incompletely reconciled.

### YDEX
2.5% accepted as a small position. Ridge #7, absent from RS TOP10. Strong diversified platform and operating results, but normalized FCF and capex/infrastructure economics remain open.

### SBLB
Previous proposed reduction from 5% to 2.5% is withdrawn pending a proper review of the original macro thesis and expected return. Russia regime label remains stagnation with elevated recession risk; this alone does not justify reducing the position. CBR 8 Dec bulletin adds evidence of underlying inflation acceleration above 4%, continued growth in Oct-Nov and higher inflation/risk premia in OFZ yields. This challenges an unconditional rapid-duration-rally thesis but does not by itself falsify the original SBLB thesis. Working stance: retain 5% until the original entry thesis, expected policy-rate path, term premium, current fund duration/yield and SBMM opportunity cost are compared. Do not use “long duration” as a standalone sell rationale.

## Full displayed RS/Ridge signal review
The 9 Dec report publishes TOP10 lists only. It does not expose ranks for the remaining PIT TOP50 names; do not infer them.

| Name | RS 240/60 | Ridge B/H20 | Review disposition |
|---|---:|---:|---|
| SIBN | 1 | 2 | Highest-priority fundamental re-underwriting. Strong operations; 9M26 capex ~RUB 641.6bn, net debt/EBITDA ~0.94x; governance/capital allocation and cash conversion unresolved. Do not auto-buy. |
| TATN | 2 | 1 | Accepted 5% working size; strong convergence; normalize oil/FCF and governance. |
| FLOT | 3 | — | Not adequately reviewed in selected-seven fundamental work. RS-only signal merits issuer/fleet/sanctions/insurance/cash-flow review before any allocation. |
| DOMRF | 4 | 6 | Strong convergent signal, not adequately re-underwritten. High priority for property developer balance-sheet, project finance, mortgage demand, sales and cash-flow review under high rates. |
| CNRU | 5 | — | RS-only signal; not covered by completed selected-seven fundamental work. Identify issuer and review business model, liquidity, valuation and sensitivity to domestic property/transaction cycle before sizing. |
| POSI | 6 | 8 | Convergent signal; high-priority review. 9M26 revenue +48%, shipments +54%, net loss narrowed; R&D spend remains high and sustainable cash conversion/profitability require validation. |
| VSEH | 7 | — | RS-only signal; not covered by completed fundamental work. Require issuer-specific business, liquidity, valuation and consumer-demand review. |
| HEAD | 8 | — | RS-only signal; not covered by completed fundamental work. Require recruitment-cycle, pricing, customer demand, margin and valuation review. |
| SBER | 9 | 3 | Retain 5% working size; no automatic increase. |
| NVTK | 10 | 5 | Convergent signal; review as a distinct LNG/technology/sanctions case. 1H26 normalized EBITDA and profit declined, operating cash flow declined while capex rose. Watch, not automatic buy. |
| MOEX | — | 4 | Ridge-only signal; not covered by selected-seven fundamental work. Review trading activity, interest income, market structure, earnings sensitivity and valuation. |
| YDEX | — | 7 | Retain 2.5% working size; Ridge-only. |
| GMKN | — | 9 | Ridge-only signal; not covered by selected-seven fundamental work. Review metal-price exposure, capex, logistics/sanctions, leverage and cash generation. |
| ROSN | — | 10 | Ridge-only signal; review capital intensity, debt, state/governance and normalized FCF. 9M26 reported adjusted FCF is not interchangeable with unadjusted FCF. |

### Signal interpretation
- The previous decision did not adequately distinguish “not yet fundamentally re-underwritten” from “rejected.” For DOMRF, POSI, NVTK and SIBN, convergent signals warrant explicit candidate review.
- RS-only names (FLOT, CNRU, VSEH, HEAD) remain legitimate speculative research candidates, but require a separate fundamental/liquidity gate.
- Ridge-only names (MOEX, GMKN, ROSN, YDEX) also require explicit review; Ridge rank is not an absolute-return forecast.
- Rank scores are ordinal/cross-sectional selectors, not expected returns or position-size instructions.
- Current selectors are marked HEALTHY, but historical OOS evidence is stale (last observation 2024-10-10). Therefore do not claim current predictive edge is independently validated.
- The model report predates the 9 Dec Fed announcement; this is less relevant to a Russia-only equity scope but remains a provenance limitation.

## Portfolio-construction test decision
No Python/script test is justified at this checkpoint:
- No current verified holdings/NAV and no aligned portfolio/benchmark return panel are available.
- The immediate question is not a parameter optimization problem; it is candidate admission and position sizing.
- Small 2.5–5% positions can still share common factor risk. TATN, SIBN, NVTK and ROSN are not independent merely because they are different tickers; oil economics, export constraints, taxes, ruble and sanctions can create common drawdowns.
- A bounded test becomes useful after the candidate list and proposed weights are agreed, with aligned adjusted prices, actual holdings, cash, and a consistent SBMX/SBMM comparison series. Use at most one script and one explicit construction question. Do not run broad sweeps.

## Decision tree for next step
1. If the original SBLB thesis still holds and no material deterioration in its expected return versus SBMM is established, retain 5%; otherwise quantify the change before resizing.
2. Keep SBER at 5% unless valuation and marginal portfolio-risk evidence support an increase.
3. Keep TATN 5% and YDEX 2.5% as working sizes, subject to current holdings reconciliation.
4. Prioritize fundamental re-underwriting of SIBN, DOMRF and POSI (convergent signals); then NVTK, MOEX, GMKN and ROSN (Ridge-only); then FLOT, CNRU, VSEH and HEAD (RS-only).
5. Only after candidate reviews, decide whether to add names or resize current holdings. Run one bounded portfolio-construction test only if the resulting portfolio question cannot be resolved by transparent sizing and factor-risk reasoning.

## Sources
- RS/Ridge report: docs/tools/rs_ru_stocks/latest.md (signal date 2026-12-09).
- Fundamental business-quality review: docs/global_macro_research/04_business_quality.md (cut-off 2026-12-02).
- Russia macro baseline and CBR 8 Dec update: docs/global_macro_research/02_country_context.md and docs/portfolio_management/CURRENT_MACRO_STATE.md.
- Previous provisional target: docs/portfolio/decision_2026-12-09.md.
- CBR Talking Trends, 8 Dec 2026: https://cbr.ru/press/event/?id=33062
