# Russian Single-Stock Futures — Speculative Review

> **Superseded on 2026-12-10.** The LR/R² entry gates below are obsolete because the user's LR experiment did not validate a usable trend indicator. Do not execute the conditional candidates using those gates. The active decision is `docs/portfolio/speculative_decision_2026-12-10.md`: SIBN-3.27 is the conditional small LONG candidate; DOMRF-3.27 is watch-only/no trade. No position is active until fresh execution inputs and user approval.

Date: 2026-12-10
Market cutoff: 2026-12-09 MOEX close
Status: conditional trade candidates; no orders authorized or executed.

## Scope
Only futures on Russian single stocks are in scope. Futures on foreign indices, commodities, FX, crypto and broad non-Russian assets are excluded from this review. The approved investment sleeve is treated as fixed for this checkpoint: SBER 5%, TATN 5%, YDEX 2.5%, SBLB 5%; no investment weights are changed here.

## What is verified
The tracked Russian RS/Ridge report is dated 2026-12-09:
- RS 240/60: SIBN #1, TATN #2, FLOT #3, DOMRF #4, CNRU #5, POSI #6, VSEH #7, HEAD #8, SBER #9, NVTK #10.
- Ridge B/H20: TATN #1, SIBN #2, SBER #3, MOEX #4, NVTK #5, DOMRF #6, YDEX #7, POSI #8, GMKN #9, ROSN #10.
- Ridge is a cross-sectional percentile selector, not an absolute-return forecast. Historical OOS evidence is stale (last date 2024-10-10).

MOEX delayed futures snapshot at 2026-12-09 18:44:
- SIBN-3.27: 5,042; +1.10%; 1,017 trades; RUB 5.11m turnover; OI 9,632 contracts.
- DOMRF-3.27: 2,240; +1.82%; 278 trades; RUB 2.35m turnover; OI 15,462.
- TATN-12.26: 54,316; +2.60%; 864 trades; RUB 89.21m turnover; OI 10,278.
- YDEX-12.26: 3,073; +2.40%; 9,619 trades; RUB 477.99m turnover; OI 916,726.
- SBRF-12.26: 28,065; +0.14%; 27,431 trades; RUB 2.716bn turnover; OI 448,820.
- GMKN-12.26: 1,067; +2.40%; 7,392 trades; RUB 232.66m turnover; OI 1,418,632.
- MOEX-12.26: 16,253; +1.70%; 1,327 trades; RUB 77.77m turnover; OI 28,002.
- ROSN-12.26: last trade data not captured in this snapshot; no inference made.

Sources:
- RS/Ridge report: docs/tools/rs_ru_stocks/latest.md (signal date 2026-12-09).
- MOEX futures delayed market data: https://www.moex.com/ru/derivatives/lastdata.aspx?gr=2&pge=4&sby=6&tp=F
- MOEX futures delayed market data: https://www.moex.com/ru/derivatives/lastdata.aspx?gr=2&sby=2&tp=F
- MOEX futures delayed market data: https://www.moex.com/ru/derivatives/lastdata.aspx?gr=2&pge=6&sby=5&sdir=2&tp=F
- SIBN-3.27 contract page: https://www.moex.com/ru/derivatives/futures-on-shares/soh7
- Contract lot for SIBN-3.27 is 10 underlying shares per third-party contract data page; current exchange risk parameters/GO must be checked before execution.

## Candidate decision tree

### Primary candidate: LONG SIBN-3.27
Why it leads:
- Strongest combined cross-sectional signal: RS #1 and Ridge #2.
- Futures price rose 1.10% on 9 Dec with 1,017 trades and RUB 5.11m turnover; evidence of active trading, though materially less liquid than TATN/YDEX/SBER.
- Fundamental review does not justify adding SIBN to the investment sleeve yet (cash conversion, capex and capital allocation concerns), but these are not automatic vetoes for a short-horizon speculative trade. They do require a smaller risk budget and shorter review horizon.

Entry gate:
- Do not enter from the cross-sectional ranks or one-day gain alone.
- Open only if the current approved linear-regression output for SIBN is positive and its R² passes the existing project gate, with the current price action not contradicting that direction.
- Use SIBN-3.27 rather than the expiring December contract for a multi-session trade. Confirm live bid/ask, current GO, fees and broker limits immediately before any order.
- Initial size: one contract maximum for the first probe, subject to confirming that a severe adverse move on the contract is within the user's predefined trade-risk budget. Do not scale up solely because the trade is profitable.
- Review horizon: 5-20 trading sessions; reassess sooner if the regression slope changes sign or the model/data status degrades.
- Invalidation: regression slope turns negative, R² falls below the existing approved gate, or the underlying price action materially contradicts the long thesis. No stop order is prescribed; exposure is reduced/closed manually under the user's standing no-stop rule.

### Secondary candidate: LONG DOMRF-3.27
Why it is second:
- Convergent ranks: RS #4 and Ridge #6.
- Futures rose 1.82% on 9 Dec; 278 trades, RUB 2.35m turnover and OI 15,462.
- It is a property/developer exposure with significant rate, mortgage and project-finance sensitivity. This is a more fragile fundamental backdrop than SIBN and liquidity is thinner.

Entry gate:
- Only consider after SIBN is evaluated; do not open both automatically because both are high-ranked.
- Require positive current approved linear-regression slope and R² passing the existing project gate.
- Use DOMRF-3.27, confirm live spread and GO. Size no larger than one contract initially and only if stress loss fits the trade-risk budget.
- Review 5-20 sessions. Invalidate on slope reversal, R² gate failure or deterioration in underlying price action.

### Not selected for a new futures position at this cutoff
- TATN: excellent convergence (RS #2, Ridge #1), +2.60% in the December future, but the investment sleeve already has 5% TATN. Adding a futures long would stack the same oil/export/tax/ruble factor rather than diversify. It remains a valid tactical candidate only if the user explicitly wants additional TATN beta and the regression evidence is exceptionally strong.
- SBER: RS #9/Ridge #3 and deepest futures liquidity, but the investment sleeve already has 5%; 9 Dec futures move was only +0.14%. No incremental directional edge established by the available snapshot.
- YDEX: Ridge #7 and very liquid, +2.40%, but it is already held at 2.5% in the investment sleeve and is absent from RS TOP10. A new long would stack exposure after a strong one-day move; wait for regression evidence rather than chase.
- NVTK: convergent RS #10/Ridge #5, but fundamental cash-flow/capex and LNG/sanctions issues are material; current futures price/volume snapshot not captured. Keep as alternate, not first trade.
- POSI: convergent RS #6/Ridge #8, but no reliable 18:44 futures snapshot captured. No price confirmation available here.
- MOEX: Ridge #4 and +1.70% in its December future, but RS does not confirm and its futures liquidity/OI are lower than the most liquid contracts. Alternate candidate only.
- GMKN: Ridge #9 and +2.40%, but no RS confirmation; metal prices, capex and sanction/logistics factors add idiosyncratic risk. Not preferred over SIBN/DOMRF.
- FLOT, CNRU, VSEH, HEAD: RS-only candidates; no same-day futures confirmation captured in the evidence set. Not discarded, but not promoted to a trade.

### Short-side decision
No short candidate is justified from the displayed TOP10 data: these are the strongest relative-strength/model-ranked names, not the weak tail of the universe. A short screen requires the current bottom of the PIT universe and negative approved linear-regression slope with qualifying R². Neither is present in the tracked report. Do not manufacture a short from a macro narrative.

## Critical missing gate
The repository contains current RS/Ridge ranks and 9 Dec exchange futures snapshots, but it does not contain current linear-regression slope/R² outputs for the Russian stock candidates, current account NAV/available risk budget, or current broker-specific GO. Therefore this review produces two armed conditional candidates, not a claim that either is already an executable trade. The first actionable candidate is SIBN-3.27 long if the existing regression gate passes; DOMRF-3.27 long is the alternative, not an automatic second position.

No Python or new script was used. No broad parameter sweep was run. No investment allocation was changed. No order was placed.

## Decision tree summary
1. If SIBN current LR slope is positive and R² passes the existing gate, and one-contract stress loss fits the risk budget: SIBN-3.27 long probe, one contract maximum.
2. Else if DOMRF current LR slope is positive and R² passes the existing gate, and one-contract stress loss fits the risk budget: DOMRF-3.27 long probe, one contract maximum.
3. Else if neither passes: no opening trade; retain both as armed candidates and inspect the next valid data update. This is a data-gate decision, not a blanket absence of opportunity.
4. Short trades remain disabled until the current PIT universe's weak tail and qualifying negative regression evidence are available.
