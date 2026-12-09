# PM Speculative Decision — SIBN vs DOMRF Futures

Date: 2026-12-10
Status: proposed trade plan; no order executed. User approval and a fresh execution-time quote are required.

## Executive decision

- **SIBN-3.27: conditional LONG candidate.** Proposed starter exposure: **2.5% of NAV gross notional**, not 2.5% margin usage. Use the March 2027 contract, not the December contract approaching expiry.
- **DOMRF-3.27: NO TRADE for now.** Keep it on the active watchlist; do not short it against positive RS/Ridge evidence.
- **Current active futures exposure remains 0% NAV** until the user approves the proposed SIBN entry and current quote, spread, depth and broker margin are checked.
- The LR/R² experiment is not an input to this decision. It did not validate a usable trend indicator and is not a gate or confirmation rule here.

## 1. Input gate

### Verified research inputs
- RS/Ridge report signal date 2026-12-09; data through 2026-12-09; PIT TOP50 has 50 valid adjusted-close names and 49 complete model candidates.
- RS 240/60: SIBN #1, DOMRF #4.
- Ridge Target B/H20: SIBN #2 (0.562619), DOMRF #6 (0.545353).
- Both selectors report HEALTHY for the current run.
- Historical Ridge OOS monitor is STALE; last available observation 2024-10-10. This does not invalidate the current run mechanically, but it prevents treating current Ridge edge as freshly OOS-validated.
- The RS/Ridge ranks are cross-sectional selection evidence, not forecasts of absolute returns or sizing instructions.

### Market data freshness and missing inputs
- Latest verifiable MOEX futures snapshots found for this review are dated 2026-12-09, not a live 2026-12-10 order book.
- MOEX delayed snapshot at 2026-12-09 18:44: Moscow time: SIBN-3.27 was 5,042 RUB per lot (+1.10%), with 1,017 trades, RUB 5.11m turnover and 9,632 open contracts; DOMRF-3.27 was 2,240 RUB per lot (+1.82%), with 278 trades, RUB 2.35m turnover and 15,462 open contracts. These are reference observations only, not executable prices.
- The March 2027 contracts are preferred over December 2026 contracts because the December series approaches expiry on 2026-12-17/18.
- Contract-level market depth, current bid/ask, current initial margin, broker-specific collateral, portfolio NAV and current futures positions are not verified. Do not infer contract count or margin from stale third-party values.
- No new Python script or portfolio-construction test was used. The existing one-script-per-sprint allowance remains unused by this PM decision.

## 2. State and transmission

### Russia
- Bank of Russia key rate: 14.0%; October 2026 inflation: 6.9%; next policy meeting: 2026-12-18.
- December 2026 analyst survey (survey dates 4–8 Dec): median 2026 year-end CPI 7.4%, average 2026 key rate 14.6%, average 2027 key rate 13.5% (revised up 0.7pp from October), and 2026 GDP growth 0.7%.
- Retain the approved regime label: stagnation with elevated recession risk, not an established recession.
- Implication: do not price in rapid monetary easing as a base case. This is a headwind for housing-credit sensitivity and a reason to keep speculative size modest.

### SIBN — Gazprom Neft
- 9M26 revenue RUB 3.08tn (+13.9%); adjusted EBITDA RUB 1.266tn (+60%); operating cash flow RUB 704.7bn; cash capex RUB 370.3bn; net debt RUB 1.889tn.
- Net debt/EBITDA is reported as 1.4x in the conservative external reconstruction, while company/other summaries cite a lower adjusted ratio around 0.94x. These are different definitions; use 1.4x for conservative risk framing until reconciled.
- The large Q3 EBITDA-margin expansion was partly affected by a lower tax-payment base. Do not extrapolate the 39.5% Q3 margin as a normalized run rate.
- Oil is a support, but not an unambiguous tailwind: Brent was around USD 90 on 9 Dec, while the ruble was strong (official USD/RUB for 10 Dec: 82.7961). Strong RUB offsets part of the commodity-price benefit for a Russian exporter. The December CBR analyst survey's Russian tax-oil forecast is USD 72/bbl for 2026 and USD 60/bbl for 2027.
- Interpretation: good operating cash generation and the strongest RS/Ridge convergence of the two candidates, but cyclical, tax and FX sensitivity remain. This supports a small tactical long, not an investment-core upgrade.

### DOMRF — DOM.RF
- 9M26 net profit RUB 86.3bn (+39%); ROE 23.6%; cost of risk 0.7%; assets RUB 7.542tn. The company reported that over 85% of assets were secured loans, cash and securities, including OFZ.
- The Bank of Russia's Q2–Q3 Financial Stability Review says new-home sales in the first ten months of 2026 were +3% in value but -0.5% in square metres; sales in Moscow fell 30% and St Petersburg 6%. Developers' escrow coverage fell from 69% to 65%.
- The same CBR review says project-finance NPLs remained below 1%; in its adverse stress scenario, projects with LLCR below 1 rise from 3% to 7%. This is a meaningful vulnerability, not evidence of imminent systemic credit losses.
- Interpretation: current profitability is strong and the balance sheet is not obviously distressed. However, the business is exposed to housing/project-finance conditions precisely when rates are likely to remain restrictive for longer than previously expected. Its quant signal is also weaker than SIBN's. No short is justified because RS/Ridge remain positive; no long is justified yet because the macro timing edge is not compelling enough.

## 3. Candidate comparison

| Dimension | SIBN | DOMRF |
|---|---|---|
| RS 240/60 | #1 | #4 |
| Ridge B/H20 | #2 | #6 |
| Signal convergence | Strongest of the pair | Positive, but weaker |
| Main economic driver | Oil/export economics, refining, taxes, RUB | Housing finance, project lending, mortgage and rates |
| Current macro fit | Mixed but supported by cash generation and commodity price | More directly exposed to sticky rates and uneven housing demand |
| Main downside | Oil/tax/FX shock, capex/debt, earnings normalization | Housing demand, developer finance, funding costs, credit-cycle deterioration |
| Decision | Small conditional long | Watch; no position |

SIBN wins the marginal comparison. DOMRF is not rejected as a company; it is rejected as a new futures entry at this evidence cutoff.

## 4. Trade plan and sizing

### SIBN-3.27
- Direction: LONG.
- Instrument: SIBN-3.27 (March 2027), subject to verifying the contract specification and current order book on the trade date.
- Starter target: **2.5% NAV gross notional**.
- Do not interpret 2.5% as margin usage or risk capital. Futures notional, initial margin, free collateral and stress loss must be tracked separately.
- At the last observed reference price of RUB 5,042 per lot, notional per contract is approximately RUB 5,042. The actual contract quote and lot convention must be reconfirmed on MOEX/broker before converting the NAV percentage into contracts.
- Illustrative stress: a 30% adverse move against a 2.5% NAV notional position is approximately 0.75% NAV before slippage, fees, variation-margin timing and any gap effects. This is the reason for the small starter size; it is not a maximum-loss guarantee.
- Entry condition: only after fresh market data are available. Use a limit order, not a market order. Do not enter if the spread/depth is poor, the contract has rolled into an illiquid series, or the quote has materially gapped away from the verified reference. Recheck current initial margin and retain a separate variation-margin liquidity buffer.
- Review horizon: 5 and 20 trading sessions, consistent with fast speculative feedback and Ridge H20. Review the thesis earlier if there is a material oil/tax/FX or issuer event.
- Invalidation/review triggers: SIBN falls out of the RS TOP10 or Ridge ceases to rank it among the leading candidates; a material deterioration in operating cash generation/debt; an adverse oil/export/tax shock; or price action that materially contradicts the long thesis. These are review triggers, not automatic stop orders.
- No stop orders under the standing rule. Risk is controlled through small notional, liquidity, margin buffer and manual review.

### DOMRF-3.27
- Target: 0% NAV notional for now.
- Keep as a candidate. Reconsider a long if the next current RS/Ridge run retains strong relative ranking and there is evidence that housing/project-finance conditions are stabilizing or the market is already discounting the rate headwind.
- Do not open a short solely because the macro backdrop is difficult. The current positive RS/Ridge ranks argue against fading relative strength without a separate, verified timing thesis.

## 5. Portfolio interaction

- Existing Russian spot exposures create common domestic-equity and macro risk. SIBN adds oil/export exposure and overlaps more with any existing oil name (especially TATN) than it diversifies the portfolio.
- The proposed 2.5% NAV notional is deliberately small relative to the 50% futures capital budget. The 50% is a budget, not a quota that must be deployed.
- Current holdings/NAV and existing futures exposure are not live-verified. Therefore the proposed size is conditional and cannot yet be converted into a reliable contract count.
- No change is made to the accepted investment sleeve.

## 6. Decision tree

1. **Fresh quote and margin verified next session?**
   - No: active futures remain 0%; do not use 9 Dec prices as executable.
   - Yes: continue.
2. **SIBN remains a leading RS/Ridge candidate and the order book is usable?**
   - No: no trade; revisit on next daily signal.
   - Yes: propose a long starter up to 2.5% NAV gross notional, subject to portfolio NAV and collateral.
3. **DOMRF signal remains positive but rates/housing remain a headwind without a clear timing catalyst?**
   - Yes: keep at 0%; do not force a second trade.
   - If macro and signal evidence materially improve together: reopen the comparison.
4. **Portfolio exposure or margin buffer makes the proposed SIBN size unsafe?**
   - Yes: reduce size or do not trade.
   - No: user may approve manual execution.

## 7. Forecast-before-outcome record

Forecast as of 2026-12-10:
- SIBN has the better probability-weighted speculative setup of the two because it combines the strongest RS/Ridge confirmation with positive operating cash generation. Its return may still be dominated by oil prices, RUB and tax normalization.
- DOMRF may remain relatively strong, but sticky rates and weak metro housing demand make a new long less attractive at this point. Its high current profitability does not remove its housing-credit concentration.
- A small SIBN long may outperform DOMRF over the next 5–20 sessions, but confidence is moderate-low because current Ridge OOS validation is stale and the latest verified order-book snapshot is not live.

Review after 5 and 20 trading sessions. Preserve this forecast unchanged; append realized outcomes and attribution in a separate review.

## Sources
- RS/Ridge report: `docs/tools/rs_ru_stocks/latest.md` (signal/data date 2026-12-09).
- Bank of Russia key indicators: https://www.cbr.ru/eng/key-indicators
- Bank of Russia December 2026 macro survey: https://www.cbr.ru/eng/statistics/ddkp/mo_br
- Bank of Russia Financial Stability Review, Q2–Q3 2026: https://www.cbr.ru/eng/analytics/finstab/ofs/2q_3q_2026/
- Gazprom Neft 9M26 analysis and cash-flow reconstruction: https://frontier.eninvs.com/region/ru/article/sibn-q32026?lang=ru
- Gazprom Neft 9M26 disclosure register: https://e-disclosure.ru/portal/files.aspx?id=347&type=4
- MOEX derivatives market data: https://www.moex.com/ru/derivatives/lastdata.aspx
- MOEX DOMRF-3.27 contract page: https://www.moex.com/en/derivatives/futures-on-shares/drh7
- MOEX SIBN-3.27 contract page: https://www.moex.com/ru/derivatives/futures-on-shares/soh7
