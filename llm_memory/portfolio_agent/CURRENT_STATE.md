# Portfolio Agent — current compiled state

**Cut-off:** owner-reported daily returns through 2026-12-25; Quant/valuation evidence through 2026-12-24; independent Qwen audit review 2026-12-25.  
**Method:** SCIENCE-v1.0 frozen. No Quant/Research code or methodology changes.  
**Owner-approved working allocation as of 2026-12-25:** SBER 3.5%, TATN 2.5%, YDEX 0.0%, SBMM 94.0%; derivatives 0%. YDEX proceeds are assigned fully to SBMM. This records the approved portfolio allocation in the agent state; it does not claim that a broker order was placed.

## 1. Scope of the 25.12 independent review
Focused review covers:
- Current incumbents: SBER, TATN, YDEX.
- Alternative explicitly highlighted in the prior Qwen comparison: LKOH.
- FLOT/Sovcomflot is excluded from PM investment-idea scope. It was an RS-only Quant candidate in the 24.12 selector, not a Portfolio PM-originated investment thesis. The earlier report incorrectly gave it prominence as a priority PM candidate.
- This focused review does not revalue the remaining Quant-union names. Their selector ranks remain visible below; no new idea is implied.

## 2. Mandate and performance
- Annualized Sharpe target >1, with daily r=0 and √252 convention.
- Ordinary portfolio MDD <25%; MCFTR left-tail episode portfolio MDD <35%.
- Absolute annualized portfolio CAGR ≥30%. Risk limits take priority.
- MCFTR is primary market reference. SBMM/SBMX are descriptive comparators, not Reward hurdles.
- MCFTR tail flags: one-session loss ≥10%, or drawdown ≥15% from prior high-water mark. A flag classifies the market episode; it is not itself a portfolio loss or automatic trade.

### Owner-reported returns
| Date | Portfolio | SBMM | SBMX | MCFTR |
|---|---:|---:|---:|---:|
| 14.12 | +0.03% | +0.04% | +0.81% | +1.81% |
| 15.12 | 0.00% | +0.03% | −0.07% | −1.14% |
| 16.12 | +0.13% | +0.03% | +0.49% | +0.66% |
| 17.12 | −0.04% | +0.03% | −1.28% | −1.41% |
| 18.12 | MISSING | MISSING | MISSING | −1.03% |
| 21.12 | −0.05% | +0.04% | −1.86% | −1.89% |
| 22.12 | +0.14% | +0.03% | +1.74% | +1.02% |
| 23.12 | +0.12% | +0.04% | +1.19% | +1.49% |
| 24.12 | 0.00% | +0.03% | −0.16% | −0.33% |

For the eight matched owner-return observations (excluding 18.12):
- Portfolio compounded: +0.3303%.
- SBMM: +0.2703%.
- SBMX: +0.8109%.
- MCFTR: +0.1404%.
- Portfolio minus MCFTR compounded: +0.1896 pp.
- Sharpe: portfolio 8.42; SBMM 103.52; MCFTR 0.30.
- Mechanical annualization of portfolio's eight observations: 10.94%.

These are descriptive calculations on eight non-contiguous observations, not a reliable CAGR, certified MDD or evidence of PM/Quant skill. SBMM's extreme short-window Sharpe is a low-volatility/sample artefact, not a risk-free return estimate. Missing 18.12 remains unresolved; do not interpolate.

### MCFTR verification and tail state
- 23.12 close 6,443.70 (+1.49%).
- 24.12 close 6,422.15 (−0.33%).
- Finam's MOEX-linked quote and Finmarket daily reports show a 52-week high of 7,772.47; 24.12 drawdown from this high = −17.37%. Investing.com's 52-week metadata instead shows 7,283.10, conflicting with those MOEX-linked sources and the wider daily series. Use 7,772.47 provisionally, but retain a source-conflict flag until the MOEX ISS archive is independently reconciled.
- 15% threshold = 6,606.60. 03.12 close 6,649.67; 04.12 close 6,550.11. Tail episode crossed the threshold on 04.12 and remains active at 24.12.
- On the MOEX-linked series this activates the MCFTR left-tail classification and the portfolio's <35% tail-MDD objective; classification is provisional because of the vendor high-water-mark discrepancy. It does not mean portfolio MDD is −17.37%.
- MCFTR values are publicly available. Do not mark the index unavailable again. Use direct MCFTR when published; SBMX is only an explicitly labelled approximation fallback. SBMX tracks MCFTR but has its own costs/tracking difference and daily returns are not identical.

## 2.1 Owner-reported daily input — 2026-12-25

- Portfolio: **+0.14%**
- SBMM: **+0.11%**
- SBMX: **+1.55%**
- Daily spread: portfolio +0.03 pp vs SBMM; portfolio −1.41 pp vs SBMX.
- Nine matched owner-return observations (14–17 and 21–25 Dec; 18.12 remains missing): portfolio compounded **+0.4707%**, SBMM **+0.3806%**, SBMX **+2.3735%**. Compounded relative result: portfolio +0.0901 pp vs SBMM and −1.9027 pp vs SBMX.
- Sample Sharpe under the fixed convention (rf=0, sample standard deviation, √252): portfolio **10.39**, SBMM **25.91**, SBMX **3.44**. These remain descriptive statistics on nine non-contiguous observations, not evidence of skill or target compliance. Do not annualize as a sustainable CAGR or infer MDD from this sample.
- MCFTR return for 25.12 was not independently verified at this cut-off; do not substitute SBMX or price-index IMOEX as exact MCFTR.

## 3. Current Quant snapshot — 24.12.2026

**Freshness status on 25.12:** this selector snapshot does not cover the 25.12 MOEX session and is therefore not valid as the latest full-cycle Quant gate. The source refresh documentation says the refresher cutoff is the machine calendar yesterday; running it on 25.12 would stop at 24.12. Refresh plus RS/Ridge rerun is requested for 26.12, when the refresher can include 25.12. Until then, the portfolio cycle is bounded and no final allocation change is authorized or recommended from this stale selector state.
RS 240/60 and Ridge Target B/H20 HEALTHY. PIT TOP50 has 50 valid series, 49 complete model candidates. Ridge `ridge-b-h20-544fe5ddeaf5`, 151,052 training rows; last matured label 23.12. Historical OOS monitor HEALTHY, 2,434 paired dates, latest OOS bar 11.11 (43 calendar days stale). Ridge absolute lift negative over 63/126 and positive over 252; Ridge-minus-RS relative lift positive across windows. Not fresh absolute-return validation.

- RS TOP10: CNRU, SIBN, LKOH, TATN, FLOT, HYDR, POSI, DOMRF, HEAD, SBER.
- Ridge TOP10: TATN, LKOH, SBER, ROSN, SIBN, NVTK, OZON, GAZP, CNRU, DOMRF.
- LKOH is RS #3 / Ridge #2; SBER RS #10 / Ridge #3; TATN RS #4 / Ridge #1.
- YDEX is outside both selectors. Selector exit blocks ADD but is not, by itself, a SELL instruction.
- FLOT is RS-only #5 and is not a PM-originated investment idea.
- Ranks are relative selectors, not return forecasts, probabilities, weights or standalone BUY instructions.

## 4. Focused valuation and counterfactuals
**Valuation date:** 24.12.2026. Prices are 24.12 close/quote snapshot. Scenario assumptions are PM estimates, not consensus forecasts; no scenario probabilities assigned. All values in RUB/share unless stated otherwise.

### SBER — incumbent 3.5%
- Price ≈275; BVPS ≈416.9; P/B ≈0.66.
- Reconciled Excess Return and DDM assumptions: payout 50%, sustainable growth g = ROE × retention; same ROE, g and cost of equity are used in both methods.
- Bear: ROE 16%, Ke 28%, g 8% → value ≈167 (−39% vs price).
- Base: ROE 20%, Ke 24%, g 10% → value ≈298 (+8%).
- Bull: ROE 24%, Ke 21%, g 12% → value ≈556 (+102%).
- DDM equals Excess Return under these internally consistent assumptions; this is a cross-check, not independent evidence. At ROE 20% and g 10%, price implies Ke ≈25.2%.
- 9M IFRS ROE reported around 24%; H20.0 capital adequacy 13.7%. Sustainable ROE and distributable payout may be lower than the current run-rate.
- Correction: prior ER base 445 and DDM base 311 were not comparable; they used different earnings/growth assumptions. Qwen correctly flagged inconsistency but its proposed SBER 8% target relied on the unreconciled higher ER case.
- **Decision:** HOLD 3.5%; no ADD. Base upside is modest against a material Bear loss and capital/credit-cycle sensitivity.

### TATN — incumbent 2.5%
- Price ≈556.
- Existing five-year FCFE DCF: Bear/Base/Bull 367/604/944; Ke 22/20/18%, terminal growth 2/3/4%, normalized annual FCFE 140/210/280bn, net cash 125bn, 2.251bn shares.
- Base upside ≈8.6%; Bear downside ≈34%. Latest available IFRS operating basis in this model is H1 2026, not 9M.
- Oil export netback, tax, logistics and sanctions risks remain material; overlap with LKOH is a factor concentration to stress, not a measured correlation.
- **Decision:** HOLD 2.5%; no ADD.

### YDEX — former incumbent; approved weight 0.0% as of 25.12
- Price ≈3,187; diluted shares 401.21m; market cap ≈1.279tn.
- 9M 2026: revenue 1,169.6bn (+16%), adjusted EBITDA 250bn (+30%), adjusted net income 128.1bn (+46%), capex 114.6bn (+31.9%), operating cash flow 226.7bn. LTM adjusted EBITDA 338bn; ROIC reported 32%.
- Cash 318.2bn, debt 296.4bn; company adjusted net debt 1.6bn. Balance sheet also contains 433.7bn client deposits/financial-services liabilities, 158.3bn client loans and debt-security investments; these are not surplus cash and require segment-level treatment.
- CFO-to-capex is not clean distributable FCFF: CFO includes a net +71.9bn working-capital inflow from financial-services deposits (+160.6), client loans (−60.4) and securities (−28.3). Removing that net inflow gives ≈40.2bn 9M cash after capex, ≈53.6bn annualized. The 9M cash-flow statement also adds back 21.1bn share-based compensation; subtracting it as a shareholder cost lowers the proxy to ≈25.5bn annualized.
- Segment disclosure: Search/ads 9M revenue 404.7bn, adjusted EBITDA 183.9bn; City Services 648.8bn / 84.9bn; Personal Services 202.3bn / 5.2bn; B2B Tech 45.3bn / 11.6bn; Autonomous Tech EBITDA −18.6bn; Other/corporate −18.8bn. Aggregate segment EBITDA broadly reconciles to group 250bn.
- **Primary SOTP remains NOT ESTIMABLE:** segment capex, working capital and cash conversion are not sufficiently separated; Financial Services needs a bank-like capital/credit/deposit model. October data-centre attacks led management to withdraw FY2026 guidance. Do not replace this gap with an arbitrary segment multiple.
- Staged consolidated FCFE-like cash-conversion proxy, not a completed SOTP: starting FCFE-like cash flow 25/50/80bn; 5-year growth 8/15/22%; cost of equity 22/19/17%; terminal growth 3/4/5%; 401.21m diluted shares. No cash is added as excess and no debt bridge is applied because this is an equity-cash-flow proxy. Bear/Base/Bull ≈403/1,291/3,283. Terminal value contributes ≈46/56/66% of equity value. Price is close to the optimistic Bull case, while the Base is materially lower. This is highly sensitive and remains CROSS-CHECK ONLY.
- Reverse valuation: at cost of equity 19%, growth 20%, terminal growth 4%, current price implies starting FCFE-like cash flow ≈103bn, about twice the normalized cash-flow proxy before any further segment-level capital requirement.
- Old earnings-multiple cross-check 1,942/2,988/4,258 was only a screen; market price 3,187 is ≈6.7% above its base. This alone is not enough to force a sale.
- **Decision:** YDEX is now 0%; owner approved the reduction from 2.0% and transfer of proceeds to SBMM on 25.12. Working allocation records 0% YDEX / 94% SBMM. Primary SOTP remains incomplete; the reduction is based on the weak normalized cash conversion, price near the optimistic staged scenario, withdrawn guidance and absence from both selectors, not selector exit alone.

### LKOH — Quant/Qwen-highlighted alternative, not a current holding
- Price ≈5,244. Last disclosed shares in circulation 585.884m (30.06.2026); the 23.11 transfer of 44.7m shares to the issuer requires reconciliation before treating this as a fresh exact share count.
- H1 2026 reviewed interim statements: revenue 2,059bn, operating profit 611bn, EBITDA 815bn, attributable net income 431bn, OCF 790bn, capex 239bn, H1 FCF 551bn. Cash 661.4bn; borrowings 318.7bn; lease liabilities 165.9bn; net cash including leases ≈176.8bn. NCI 247.9bn.
- LTM cross-check from Aton: EBITDA 1,222.5bn and FCF 832.2bn. H1 OCF includes favourable working-capital movements (taxes/payables), so do not capitalize the H1 FCF run-rate unchanged.
- FCFF DCF assumptions, five explicit years:
  - Bear: normalized FCFF 350bn, growth 0%, WACC 20%, terminal growth 2%.
  - Base: normalized FCFF 500bn, growth 2%, WACC 18%, terminal growth 3%.
  - Bull: normalized FCFF 650bn, growth 4%, WACC 16%, terminal growth 4%.
  - EV-to-equity bridge: +176.8bn net cash −247.9bn NCI; 585.884m shares.
  - Bear/Base/Bull ≈3,026/5,522/9,494 per share; Base upside ≈5.3%, Bear downside ≈42%, Bull upside ≈81%. Terminal value contributes ≈43/50/58% of EV.
- EV/EBITDA cross-check ≈2.57x using LTM EBITDA and market EV including NCI/net cash. Low multiple reflects meaningful sanctions, export-netback, asset-control and capital-allocation risks; it is not an automatic BUY.
- **Decision:** Quant-eligible and worth continued comparison, but no ADD at current price: base-case margin of safety is too small, terminal value sensitivity high, and oil-factor overlap with TATN is unmeasured. Not a substitute for YDEX until portfolio stress is checked.

## 5. Compilation and proposed action
- SBER: HOLD 3.5%, no ADD.
- TATN: HOLD 2.5%, no ADD.
- YDEX: 0.0%; owner-approved reduction from 2.0% recorded 25.12.
- LKOH: research/rotation candidate, but not approved for ADD at current base-case valuation.
- SBMM: 94% after allocation of YDEX proceeds.
- Derivatives: 0%.

This differs from the prior blanket HOLD. The previous HOLD was not defensible because YDEX's retention counterfactual was incomplete. The new REDUCE recommendation is based on weak normalized cash conversion, price near the optimistic DCF case, withdrawn guidance and absence from both selectors; selector exit alone is not the reason. LKOH is not automatically substituted because its Base valuation offers only ≈5% upside and increases energy-factor concentration alongside TATN.

The 30% CAGR objective remains demanding and not demonstrated by current evidence. The mechanical 8.88% SBMM annualization used by Qwen is based on eight sessions and must not be treated as a sustainable reserve return or a forecast of the equity-sleeve hurdle. Risk constraints take priority; do not increase equity risk merely to force the CAGR target.

## 6. Risk, triggers and self-audit
- MCFTR left-tail episode active (−17.37% from HWM); tail MDD objective <35% applies. Portfolio MDD remains unverified because 18.12 is missing and the sample is short.
- 8% equity sleeve full wipeout arithmetic = −8% NAV before reserve/operational risks; this is not empirical MDD or a position-sizing model.
- No measured covariance/stress matrix. TATN/LKOH energy overlap is a qualitative factor concern, not a quantified correlation.
- Open work: (1) recover 18.12 portfolio/SBMM/SBMX returns; (2) finish YDEX SOTP with segment capex, working capital, client-funds and Financial Services capital model; (3) reconcile LKOH post-November treasury share count; (4) measure TATN/LKOH factor/stress overlap; (5) maintain matched MCFTR daily series.
- Self-audit: PARTIAL. MCFTR 24.12 close and HWM now verified; Qwen arithmetic independently reviewed; SBER ER/DDM assumptions reconciled; focused four-name valuation performed. YDEX primary SOTP remains incomplete; LKOH shares outstanding need current reconciliation; covariance/stress and full portfolio-return path remain incomplete. No methodology/version change and no trade executed.

## Source register
- MCFTR 24.12 and 52-week range: [Finam quote, MOEX-provided data](https://www.finam.ru/quote/moex/mcftr/); [daily historical series](https://ru.investing.com/indices/moex-russia-total-return-indices-historical-data); [MOEX index definition](https://www.moex.com/ru/index/totalreturn/MCFTR).
- SBMX tracking mandate: [First AM fund page](https://first-am.ru/individuals/etf/etf-moex).
- YDEX 9M 2026: [issuer release and statements](https://ir.yandex.ru/financial-releases?report=q3&year=2026); [supplementary slides](https://yastatic.net/s3/ir-docs/docs/2026/q3/d3dd71aa5f4609f32b9129af61e0f135/3Q26_Supplementary_slides_RUS_n12f.pdf).
- LKOH H1 2026 reviewed interim report: [financial statements](https://ai.finam.ru/report/download/r/MOEX%3ALKOH/); [share capital register](https://lukoil.ru/InvestorAndShareholderCenter/Securities/sharecapital); [H1 operating/financial summary](https://www.kommersant.ru/doc/8920852).
- LKOH LTM cross-check: Aton corporate-bond book, 19.10.2026.
- SBER 9M IFRS and capital: [issuer results](https://www.sberbank.com/investor-relations/groupresults/msfo/msfo_2026_results_of_work_q3).
- TATN H1 financials: [H1 2026 financial data](https://frontier.eninvs.com/region/ru/article/tatn-q22026?lang=en); [H1 FCF report](https://www.finmarket.ru/database/news/6714465?fid=7319&fs=W).
