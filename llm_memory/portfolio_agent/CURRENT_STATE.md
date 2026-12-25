# Portfolio Agent — current compiled state

**Cut-off:** owner-reported daily returns and RS/Ridge signal/data through 2026-12-25; prior completed intrinsic valuations through 2026-12-24; PM full-cycle refresh 2026-12-25.  
**Method:** SCIENCE-v1.0 frozen. No Quant/Research code or methodology changes.  
**Owner-approved working allocation as of 2026-12-25:** SBER 3.5%, TATN 2.5%, YDEX 0.0%, SBMM 94.0%; derivatives 0%. YDEX proceeds are assigned fully to SBMM. This records the approved portfolio allocation in the agent state; it does not claim that a broker order was placed.

## 1. Scope of the 25.12 full PM review
- Full current Quant-union coverage: CNRU, FESH, LKOH, SIBN, FLOT, TATN, DOMRF, HYDR, POSI, SBER, ROSN, NVTK, OZON and GAZP.
- Incumbents: SBER, TATN and owner-approved YDEX exit to 0%; SBMM reserve reviewed as an allocation decision, not treated as an automatic HOLD.
- All 14 Quant-selected names received narrative review and a PM disposition. Selective valuation work completed for DOMRF, SIBN, ROSN, OZON and CNRU; FESH remains not estimable on current issuer data. Existing SBER/TATN/LKOH models reused unless triggered.
- No Quant/Research code or methodology changes. The 25.12 RS/Ridge report is the current selector input.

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
| 25.12 | +0.14% | +0.11% | +1.55% | +1.06% |

For nine common observations (14–17 and 21–25 Dec; 18.12 omitted because owner portfolio/SBMM/SBMX returns are missing):
- Portfolio compounded: +0.4707%.
- SBMM: +0.3806%.
- MCFTR: +1.2083%.
- SBMX: +2.3735%.
- Portfolio excess: +0.0901 pp vs SBMM; −0.7376 pp vs MCFTR; −1.9027 pp vs SBMX.
- Sharpe (rf=0, sample standard deviation, √252): portfolio 10.39; SBMM 25.91; MCFTR 1.65; SBMX 3.44.
- Observed MDD on this short sample: portfolio −0.09%; SBMM 0.00%; MCFTR −3.73%; SBMX −3.12%. This is not a certified full-period MDD.
- MCFTR 14–25 Dec including the 18.12 return compounds to +0.1687%. The portfolio return on 18.12 is the only missing owner input for exact full-period comparison. If it was above approximately −0.301%, the portfolio still beat MCFTR over 14–25 Dec; if lower, it lagged.
- These are nine observations, not a reliable CAGR or evidence of PM/Quant skill. SBMM's high Sharpe is a low-volatility/sample artefact. Do not extrapolate.

## 2.1 Owner-reported daily input — 2026-12-25
- Portfolio +0.14%; SBMM +0.11%; MCFTR +1.06%; SBMX +1.55%.
- Daily spread: portfolio +0.03 pp vs SBMM; −0.92 pp vs MCFTR; −1.41 pp vs SBMX.
- MCFTR close 6,490.26 on 25.12, up 1.06% from 6,422.15 on 24.12. The public history also contains the 18.12 MCFTR return (−1.03%); only the owner's portfolio/SBMM/SBMX return is missing for that date.
- No benchmark value is missing for 25.12 in the retrieved daily history. MCFTR is primary market reference under Governance; SBMX and SBMM are secondary context.

## 3. Current Quant snapshot — 25.12.2026

**Fresh current signal:** RS 240/60 and Ridge Target B/H20 report generated 2026-12-25 18:49:34 UTC; source data through 2026-12-25. PIT TOP50: 50 securities, 50 valid adjusted-close series; 49 complete model candidates. Overall status **HEALTHY**. This supersedes the stale 24.12 snapshot for the current selector gate.

- Ridge model: `ridge-b-h20-f79c6ec71bf5`; 151,101 training rows; training period 2005-12-21 to 2026-12-04; last matured label 2026-12-24; alpha 1000; 10 features.
- RS TOP10: CNRU #1, FESH #2, LKOH #3, SIBN #4, FLOT #5, TATN #6, DOMRF #7, HYDR #8, POSI #9, SBER #10.
- Ridge TOP10: TATN #1, LKOH #2, SBER #3, ROSN #4, SIBN #5, NVTK #6, OZON #7, CNRU #8, GAZP #9, DOMRF #10.
- Current union (14): CNRU, FESH, LKOH, SIBN, FLOT, TATN, DOMRF, HYDR, POSI, SBER, ROSN, NVTK, OZON, GAZP.
- HEAD has exited the union; FESH is a new RS entrant. Do not carry over the 24.12 universe.
- Current RS and Ridge signal checks: HEALTHY. Historical OOS monitor: HEALTHY with 2,434 paired dates; latest historical OOS bar 2026-11-11 (44 calendar days old). Trailing Ridge absolute lift remains negative at 63/126 and positive at 252; Ridge-minus-RS remains positive across windows. This is stale historical validation, not current absolute-return evidence. final_lockbox was previously inspected and is not untouched independent confirmation.
- Ranks/scores are relative selectors, not expected returns, probabilities, weights or standalone BUY signals.
- Quant report source: `docs/tools/rs_ru_stocks/latest.md`, signal/data date 2026-12-25. The machine JSON is intentionally local-only and not in GitHub; its absence from GitHub is not a data-quality failure.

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
- SBER: HOLD 3.5%, no ADD; prior corrected ER/DDM reused.
- TATN: 4.5% proposed target pending owner acceptance; a limited +2.0pp first tranche is recommended after audit, subject to the existing FCFE valuation and Quant eligibility.
- YDEX: 0.0%; owner-approved reduction from 2.0% remains in force.
- DOMRF: Quant-selected and structurally distinct from SBER, but no BUY/ADD until payout-consistent multi-stage ER/DDM replaces the one-stage g=4% model.
- SIBN/ROSN: low headline multiples do not translate into a robust cash-flow margin of safety under normalized FCFF scenarios.
- CNRU: current price is above the modelled Bull value.
- OZON: SOTP component screen is positive in Base before debt/lease/capital bridge; not a per-share valuation and not actionable.
- FESH: remains not estimable pending group IFRS/debt/capex and fleet/logistics data.
- SBMM: 94% reserve is retained as a defensive position during an active MCFTR drawdown episode, not as a permanent default.
- Derivatives: 0%.

The 30% CAGR objective is not compatible with a 94% reserve allocation as a base-case expectation. This PM pass does not force a low-conviction trade to cosmetically target CAGR. Risk constraints take priority, but the strategic mismatch must remain explicit.

## 6. Risk, triggers and self-audit
- MCFTR all-time high 8,244 on 25.02.2025; close 6,490.26 on 25.12.2026; drawdown ~−21.27%. The accumulated-drawdown flag (−15%) is active. The prior −17.37% used a 52-week high, not the preceding all-time HWM.
- Portfolio tail MDD from the corresponding 2025 HWM cannot be measured because the portfolio daily-return series for the full episode is not in the current record. This is a history-coverage gap, not a need for NAV reconstruction.
- Equity sleeve is 6%; full wipeout arithmetic is −6% NAV before reserve/operational losses. This is not empirical MDD. No fresh covariance/stress matrix is available.
- Current holdings contain TATN as the only energy exposure; there is no multi-name energy overlap in the book. Other energy names are candidate/rotation exposures only. SBER and DOMRF are not both current holdings; assess shared rate/credit channels and DOMRF's housing/developer-finance mechanisms separately.
- Remaining data gaps: owner portfolio/SBMM/SBMX return for 18.12; portfolio daily returns from 25.02.2025 HWM for tail-MDD measurement; full covariance/stress matrix; SIBN normalized FCFF; ROSN net-debt bridge; OZON segment debt/lease and Fintech capital allocation; FESH group IFRS and fleet data.
- Self-audit: valuation queue for DOMRF/SIBN/ROSN/OZON/CNRU is completed or explicitly bounded. MCFTR daily series is now matched through 25.12; 18.12 benchmark data was not missing. The prior PM pass was incomplete because it declared valuation candidates without executing valuation and misreported MCFTR availability. This pass corrects both errors. No methodology/version change and no trade executed. PM recommendation remains NOT ACCEPTED by owner.

## Source register
- MCFTR 25.12 close 6,490.26 and daily history: [Investing historical series](https://ru.investing.com/indices/moex-russia-total-return-indices-historical-data); [BigCapital historical HWM and MOEX ISS source](https://bigcapital.org/ru/series/moex-tr/); [MOEX index definition](https://www.moex.com/ru/index/totalreturn/MCFTR).
- SBMX tracking mandate: [First AM fund page](https://first-am.ru/individuals/etf/etf-moex).
- YDEX 9M 2026: [issuer release and statements](https://ir.yandex.ru/financial-releases?report=q3&year=2026); [supplementary slides](https://yastatic.net/s3/ir-docs/docs/2026/q3/d3dd71aa5f4609f32b9129af61e0f135/3Q26_Supplementary_slides_RUS_n12f.pdf).
- LKOH H1 2026 reviewed interim report: [financial statements](https://ai.finam.ru/report/download/r/MOEX%3ALKOH/); [share capital register](https://lukoil.ru/InvestorAndShareholderCenter/Securities/sharecapital); [H1 operating/financial summary](https://www.kommersant.ru/doc/8920852).
- LKOH LTM cross-check: Aton corporate-bond book, 19.10.2026.
- SBER 9M IFRS and capital: [issuer results](https://www.sberbank.com/investor-relations/groupresults/msfo/msfo_2026_results_of_work_q3).
- TATN H1 financials: [H1 2026 financial data](https://frontier.eninvs.com/region/ru/article/tatn-q22026?lang=en); [H1 FCF report](https://www.finmarket.ru/database/news/6714465?fid=7319&fs=W).

## 7. Full PM cycle — 2026-12-25, refreshed Quant

### Quant-to-PM coverage and disposition
All 14 current selected names received narrative review. No automatic valuation was run for every selector.

| Ticker | RS / Ridge | Current evidence and PM disposition | Valuation scope |
|---|---:|---|---|
| CNRU | 1 / 8 | 9M revenue +18.9% to RUB13.1bn; adjusted EBITDA +50.7% to RUB4.159bn; OCF RUB3.671bn, capex RUB0.243bn and cash RUB3.656bn. Housing cycle remains a risk. | Completed staged DCF RUB290/499/839 vs price RUB852.60; price is above Bull. No ADD. |
| FESH | 2 / — | New RS entrant. FESCO exposure to port, rail and container logistics can benefit from trade-flow rerouting, but concentration in corridors, capex, sanctions, fleet/rolling-stock and state influence dominate. No sufficiently reconciled latest IFRS cash flow/debt/segment data found in this pass. | Not estimable; obtain latest group IFRS, net debt/lease, capex and share count before valuation. |
| LKOH | 3 / 2 | Strong Quant agreement; H1 2026 reviewed statements and prior FCFF DCF remain available. Export/asset-control and sanctions uncertainty persist; latest news does not invalidate prior model assumptions enough to refresh. | MODELLED / REUSE prior 24.12 valuation; Base ~RUB5,522 vs prior price ~RUB5,244; no ADD, factor overlap with TATN remains unmeasured. |
| SIBN | 4 / 5 | 9M revenue RUB3.078tn (+13.9%), attributable NI RUB495.3bn, adjusted EBITDA RUB1.266tn; capex RUB641bn, net debt ~RUB1.283tn. Strong rebound, but cash conversion is weak relative to EBITDA. | Completed FCFF cross-check RUB41/453/939 vs price RUB484.25; current price implies normalized FCFF ~RUB470bn. No ADD until netback/working-capital/capex bridge supports it. |
| FLOT | 5 / — | 9M group revenue USD1.575bn vs USD0.941bn; group business materially differs from parent RAS accounts. Sanctions, fleet access/insurance, freight-rate normalization and state stake sale (~7.8% minus one share proposed) create operating and supply overhang. | Candidate screen only; shipping DCF not estimable without vessel-level fleet mix, utilization/TCE, opex, maintenance capex and debt schedule. Not a PM-originated thesis. |
| TATN | 6 / 1 | Strongest Ridge rank and top-six RS. 2026 H1 IFRS profit RUB165.5bn vs RUB54.2bn; 9M interim dividend recommendation RUB64.32 total, including H1 RUB32.88. Commodity/tax/netback cyclicality and high payout sustainability remain. | MODELLED / REUSE existing FCFE DCF; no material trigger established. HOLD 2.5%, no ADD. |
| DOMRF | 7 / 10 | 11M net profit RUB107.1bn (+36%), ROE 23.6%, NIM 4.1%; 9M net interest income +31%, provisions +10%, mortgage securitization assets RUB2.3tn; capital adequacy 12.8% vs 11.5% minimum. Growth strong, but credit/housing cycle and capital buffer are central. | Completed steady-state Excess Return cross-check RUB1,740/2,498/3,185 vs price RUB2,130. Best candidate, but no ADD due capital/credit risk and insufficient margin of safety. |
| HYDR | 8 / — | 9M IFRS net profit RUB78.6bn (2.6x), revenue RUB602.6bn (+18.2%), EBITDA RUB206bn; financial debt RUB965.6bn (+19%). Government authorization for transactions with controlled-company shares may facilitate restructuring, but does not itself create value. | Not selected for valuation yet; regulated tariff/subsidy, capex and debt funding dominate; revisit if corporate actions or Quant rank strengthen. |
| POSI | 9 / — | 9M shipments RUB18.3bn (+54%), expenses −4%, net debt/EBITDA 0.76x vs 2.56x year ago; guidance shipments RUB40–45bn. Strong execution and deleveraging, but shipments are not recognized revenue/cash and seasonality/receivables matter. | Not selected for valuation yet; revisit on full-year revenue recognition, cash conversion and updated guidance. |
| SBER | 10 / 3 | 11M RAS profit RUB1.837tn (+17.1%), ROE 22.9%; November net profit +12.2%. Core Tier 1 ratio 9.9% before unaudited profit effect; capital quality and credit cost need monitoring. | MODELLED / REUSE prior reconciled ER/DDM; HOLD 3.5%, no ADD. |
| ROSN | — / 4 | 9M revenue RUB6.724tn (+6.9%), EBITDA RUB2.264tn (+38%), attributable profit RUB473bn (+70.8%), adjusted FCF RUB733bn (+24%), capex RUB1.276tn (+14.1%), net debt/EBITDA 1.5x. Strong operating cash generation, but capex intensity and oil price/export constraints remain. | Completed FCFF cross-check RUB0/256/613 vs price RUB312.10; current price implies ~RUB1.03tn normalized FCFF, close to annualized 9M adjusted FCF. No ADD. |
| NVTK | — / 6 | 9M hydrocarbon production +3.3%, but gas sales incl. LNG −1.1% to 55.2 bcm. Arctic LNG logistics, shipping/insurance and sanctions constrain monetization; growth in production alone is not distributable cash. | Not selected for valuation yet; require LNG project cash flows, shipping/logistics access and capex funding detail. |
| OZON | — / 7 | 9M revenue RUB1.056tn (+53%), adjusted EBITDA RUB199.7bn (+76%), GMV RUB4.007tn (+38%), net profit RUB18.3bn. 3Q included RUB30.1bn reserves; Fintech CoR 14.3%, NIM after provisions 6.9%. | Completed SOTP component screen RUB609/914/1,219bn before debt/lease/holdco/Fintech-capital bridge; not a per-share valuation. No ADD until bridge reconciled. |
| GAZP | — / 9 | 9M revenue RUB7.878tn (+9.9%), EBITDA RUB2.926tn (+34.2%), attributable profit RUB1.11tn (−0.6%); capex reduced 21%, but 2026 plan raised to RUB2.833tn. Export volumes to China and pipeline expansion are supportive, but capital intensity and weak conversion to shareholder earnings remain. | Not selected for valuation yet; revisit if FCF/debt trajectory or export cash monetization changes. |

### Incumbent and portfolio compilation
- SBER 3.5%: HOLD; prior ER/DDM retained, no ADD.
- TATN 2.5%: HOLD; prior FCFE retained, no ADD. Dividend announcement is not an independent buy catalyst.
- YDEX 0%: retain owner-approved exit; no selector return and prior cash-conversion concerns remain.
- SBMM 94%: reserve position; not treated as an investment thesis or permanent no-action default.
- LKOH: best cross-selector incumbent alternative, but prior Base upside is thin and energy concentration with TATN remains unquantified.
- Focused valuation work is now completed for DOMRF, SIBN, ROSN, OZON and CNRU; detailed assumptions and limitations are recorded below. DOMRF is the strongest candidate on the current evidence, but its base-case upside (~17%) is not a sufficient margin of safety against capital/credit-cycle risk in the active MCFTR drawdown regime. SIBN and ROSN are highly assumption-sensitive; CNRU is priced above the modelled Bull case; OZON's SOTP is only a component screen because the group debt/capital bridge is not reconciled. FESH remains not estimable pending group IFRS/debt/capex and fleet/logistics inputs.
- PM recommendation: HOLD current incumbents; no new BUY/ADD from this pass. This is not an automatic reserve default: all five candidate valuations were completed or explicitly bounded as cross-check/not-estimable. The owner's operational allocation remains SBER 3.5%, TATN 2.5%, YDEX 0%, SBMM 94%, derivatives 0%; this PM pass and its allocation conclusion are NOT ACCEPTED by the owner, and no trade is implied or claimed.


### Candidate valuations completed — price date 2026-12-24

All prices use the 24.12 close where available. Models are independent PM screens, not trade instructions. Scenario probabilities are not assigned.

| Issuer | Market inputs / method | Bear / Base / Bull value per share | PM conclusion |
|---|---|---:|---|
| DOMRF | Price RUB2,130; 179.889m shares; market cap ~RUB383bn; 9M equity RUB505.5bn, BVPS ~RUB2,810, P/B 0.76x; 11M NI RUB107.1bn. Bank Excess Return steady-state cross-check: (V=BVPS[1+(ROE-CoE)/(CoE-g)]). | RUB1,740 / 2,498 / 3,185 (−18% / +17% / +50% vs price). Bear: ROE 16%, CoE 24%, g 3%; Base 20%, 22%, 4%; Bull 22%, 20%, 5%. | Best candidate in this queue, but not a BUY: 9M ROE 23.6% and 11M profit +36% are strong; capital adequacy 12.8% is only 1.3 pp above the 11.5% minimum, so credit/capital risk is material. Base upside is not enough to waive that risk. |
| SIBN | Price RUB484.25; 4.7413bn shares; market cap ~RUB2.296tn; net debt RUB1.283tn; EV ~RUB3.579tn. 9M adjusted EBITDA RUB1.266tn, NI RUB495.3bn, capex RUB641bn, OCF ~RUB705bn. EV/annualized EBITDA ~2.12x; P/E on annualized NI ~3.48x. FCFF DCF is only a cross-check because normalized netback, working capital and FCFF bridge are not reconciled. | RUB41 / 453 / 939. Bear: FCFF RUB250bn, WACC 18%, g 2%, explicit growth 0%; Base 450bn, 16%, 3%, 2%; Bull 650bn, 15%, 3.5%, 3%. TV share ~47% / 55% / 59%. | Current price implies normalized FCFF ~RUB470bn under Base assumptions. This is far above the simple annualized 9M OCF less capex (~RUB85bn), though that is not FCFF. Low multiples are real, but cash conversion/capex/debt make this unsuitable for ADD until normalized cash generation is proven. |
| ROSN | Price RUB312.10; 10.5982bn shares; market cap ~RUB3.308tn. 9M EBITDA RUB2.264tn, adjusted FCF RUB733bn, net debt/EBITDA 1.5x. Annualized EBITDA ~RUB3.019tn; net debt proxy ~RUB4.528tn; EV ~RUB7.836tn; EV/EBITDA ~2.60x. FCFF DCF is cross-check only because reported adjusted FCF is not automatically FCFF and net debt is proxied. | RUB0 / 256 / 613 (Bear mathematical equity value is negative, floored at zero). Bear FCFF RUB600bn, WACC 18%, g 2%, growth 0%; Base 950bn, 16%, 3%, 2%; Bull 1,250bn, 15%, 3.5%, 3%. TV share ~47% / 55% / 59%. | Current price implies FCFF ~RUB1.03tn, close to annualized 9M adjusted FCF (~RUB977bn). Base case is below market; the market price already assumes sustained cash generation. No ADD. |
| OZON | Price RUB3,337; 216.414m shares; market cap ~RUB722bn. 9M group adjusted EBITDA RUB199.7bn; E-commerce RUB135.4bn; Fintech EBITDA RUB64.2bn and PBT RUB62.1bn. Annualized E-commerce EBITDA ~RUB180.6bn; annualized Fintech PBT ~RUB82.7bn. 9M operating cash flow RUB560.4bn included RUB476.4bn working-capital inflow, including RUB404.1bn from Fintech customer funds; investing outflow RUB312.8bn included RUB272.6bn purchases of Fintech debt securities. Balance sheet: cash RUB872.1bn, borrowings RUB120.8bn, lease liabilities RUB466.4bn, client funds RUB1.032tn and negative consolidated equity RUB166.5bn. | SOTP component screen only: E-commerce EV at 2x/3x/4x EBITDA = RUB361/542/722bn; Fintech equity at 4x/6x/8x after-tax PBT proxy = RUB248/372/496bn. Combined RUB609/914/1,219bn before net-debt, holdco and regulatory-capital adjustments. | Base component sum is ~27% above market cap, but only ~RUB192bn of aggregate bridge deductions erase the upside. Lease liabilities are RUB466.4bn and borrowings RUB120.8bn, while cash and client funds are intertwined across E-commerce/Fintech; a naive net-debt subtraction would be wrong. The RUB476.4bn 9M working-capital inflow is largely client-funding related, not sustainable free cash flow. This is NOT a per-share intrinsic valuation. Segment-level lease/debt allocation, holdco claims and Fintech regulatory capital must be reconciled before action. Credit risk cost 12.3% for 9M and 14.3% in Q3, plus RUB30.1bn infrastructure reserves, matter. |
| CNRU | Price RUB852.60; 77.670m shares; market cap ~RUB66.18bn; cash RUB3.7bn; EV ~RUB62.48bn before any unreported debt. 9M adjusted EBITDA RUB4.159bn; operating cash flow RUB3.671bn, capex RUB0.243bn and lease-principal repayment RUB0.034bn; cash ~RUB3.656bn. Annualized OCF less capex ~RUB4.57bn; EV/annualized EBITDA ~11.3x. Staged FCFF DCF. | RUB290 / 499 / 839 (−66% / −42% / −2%). Bear FCFF RUB2.5bn, growth 8%, WACC 20%, g 4%; Base 3.5bn, 12%, 18%, 4%; Bull 4.5bn, 16%, 16%, 4%. TV share ~51% / 57% / 63%. | Even the Bull case is slightly below market. Reverse valuation requires FCFF ~RUB6bn, about 31% above annualized 9M OCF less capex (~RUB4.57bn). High-quality growth, but price leaves no margin of safety. No ADD. |

### Source register for candidate valuations and benchmark audit
- DOMRF: [24.12 quote and shares](https://www.interfax.ru/quote/DOMRF); [9M IFRS results and capital ratio](https://www.aton.ru/ideas/dom_rf_obzor_rezultatov_po_msfo_za_tretiy_kvartal_2026_goda/); [equity/ROE context](https://fomag.ru/news/dom-rf-uvelichil-pribyl-pochti-na-40-i-sokhranyaet-vysokuyu-rentabelnost/).
- SIBN: [24.12 quote](https://bcs.ru/markets/sibn/tqbr); [share count, Bank of Russia register](https://cbr.ru/registries/rcb/ecb/orginfo/?id=11095425); [9M IFRS figures and net debt](https://cbonds.ru/news/4198531/).
- ROSN: [24.12 quote and shares](https://www.interfax.ru/Quote/ROSN); [official 9M IFRS results](https://www.rosneft.ru/press/releases/item/225093/).
- OZON: [24.12 trades](https://www.finmarket.ru/database/fintool/TotalQuotes.asp?id=253943&pl=10012); [official 3Q/9M results](https://ir.ozon.com/ru/sth/ozon-obyavlyaet-finansovye-rezultaty-za-tretiy-kvartal-2026-goda-918a6d93); [consolidated balance sheet and cash flow](https://ai.finam.ru/report/download/p/MOEX%3AOZON/); [MOEX issue size](https://www.moex.com/ru/stocks/ozon).
- CNRU: [24.12 trades](https://www.finmarket.ru/database/fintool/TotalQuotes.asp?id=243819&pl=10012); [official 3Q/9M results and cash flow](https://corp.cian.ru/news/press-reliz-cian-q3-2026-financial-results-rus).
- MCFTR: [daily historical closes](https://ru.investing.com/indices/moex-russia-total-return-indices-historical-data); [historical high-water mark](https://bigcapital.org/series/moex-tr/); [MOEX index definition and publication frequency](https://www.moex.com/ru/index/totalreturn/MCFTR).

### Reflection and allocation audit
- The previous PM pass failed its own responsibility: it named five valuations as future work and then stopped. This section closes the queue with models or explicit limits; no candidate is left as a vague “to be done”.
- The previous MCFTR statement was wrong: 18.12 index data exists; only the owner-reported portfolio/SBMM/SBMX returns are missing. MCFTR is the primary benchmark under Governance, not SBMX.
- On nine common sessions excluding 18.12, the portfolio beat SBMM but underperformed both MCFTR and SBMX. The earlier conclusion that it beat MCFTR was wrong because the 25.12 MCFTR close had been missed in a stale search result.
- Current 94% SBMM is a defensive allocation, not a growth allocation and not a credible path to the 30% CAGR objective. However, the active MCFTR drawdown (~22.1% from HWM) and lack of a candidate with a robust margin of safety do not justify chasing returns. DOMRF is the best watch candidate, not an automatic BUY.
- Recommendation remains HOLD current positions / no new BUY or ADD. This is a deliberate, evidence-based no-trade conclusion after valuation, not inertia. The owner has explicitly NOT ACCEPTED this PM pass/allocation recommendation. The operational owner-approved allocation remains SBER 3.5%, TATN 2.5%, YDEX 0%, SBMM 94%, derivatives 0%; no trade executed.
- Formal three-consecutive-full-cycle stagnation trigger is not established by the available accepted-cycle record. An anti-stagnation audit was nevertheless performed: the reserve is challenged against the 30% CAGR objective, candidate queue has been valued, and the no-trade conclusion is based on risk-adjusted valuation rather than a default to SBMM.

### Risk and market context
- On nine common sessions (14–17 and 21–25 Dec; 18.12 omitted because portfolio/SBMM/SBMX owner returns are missing), compounded returns are portfolio +0.4707%, SBMM +0.3806%, MCFTR +1.2083%, SBMX +2.3735%. Portfolio beat SBMM by 0.090 pp, but lagged MCFTR by 0.738 pp and SBMX by 1.903 pp. This is a nine-observation fragment, not evidence of skill.
- 25.12 daily return: portfolio +0.14%, SBMM +0.11%, MCFTR +1.06%, SBMX +1.55%. The 18.12 MCFTR return is available and equals approximately −1.027%; only the portfolio/SBMM/SBMX owner returns are missing. If the portfolio's 18.12 return was above approximately −0.301%, it would still have beaten MCFTR over 14–25 Dec; exact full-period comparison remains unresolved until that owner return is recovered.
- Observed-window metrics on the nine common sessions: Sharpe (r=0, 252) portfolio 10.39, SBMM 25.91, MCFTR 1.65, SBMX 3.44; observed MDD portfolio −0.09%, SBMM 0.00%, MCFTR −3.73%, SBMX −3.12%. All are provisional due to the tiny sample and one missing session; SBMM Sharpe is dominated by near-zero volatility. Do not annualize these fragments into a forecast.
- MCFTR all-time high 8,244 on 25.02.2025; 25.12.2026 close 6,490.26; drawdown ≈−21.27%. The accumulated-drawdown flag (−15%) is active. The previous −17.37% used a 52-week high (7,772.47), not the preceding all-time HWM. Portfolio tail MDD from the corresponding 2025 peak is not assessable because the portfolio daily-return series for that full episode is not present.
- Equity sleeve is 6% and reserve 94%. Full wipeout arithmetic for the equity sleeve is −6% NAV before reserve/operational losses; this is not empirical portfolio MDD. No fresh covariance/stress matrix is available. TATN/LKOH/SIBN/ROSN/NVTK/GAZP remain correlated energy exposures; SBER/DOMRF are bank exposures.

### Tool decision log
| Tool | Existing result / cutoff | State | Reason |
|---|---|---|---|
| RS 240/60 + Ridge B/H20 | `docs/tools/rs_ru_stocks/latest.md`, signal/data 25.12, HEALTHY | REUSE | Covers latest eligible session; 50 valid PIT series, 49 candidates. |
| Dataset refresher | Inputs already reflected in 25.12 report | NOT NEEDED | No additional refresh required for this pass; do not duplicate run. |
| Global Macro | No single live hypothesis-specific question identified | NOT NEEDED | Broad run-all is not a valid entrypoint; no C4.4 OOS run authorized. |
| Valuation models | SBER/TATN/LKOH prior completed models | REUSE | No material invalidation trigger; do not rebuild. |
| New candidate valuations | DOMRF, SIBN, ROSN, OZON, CNRU; prices/share counts and latest interim results retrieved through 24.12 | COMPLETED / BOUNDED | DOMRF residual-income model and CNRU staged DCF completed; SIBN/ROSN DCFs are cross-check only due normalization/FCFF bridge; OZON SOTP component screen completed but equity bridge not estimable. |

### Self-audit
- Current selector data date verified at 25.12; stale 24.12 universe replaced.
- All 14 current Quant-union names covered, including new FESH and excluding exited HEAD.
- Incumbents reviewed; prior valuations reused rather than recalculated without triggers.
- Five-name valuation queue completed or explicitly bounded as cross-check / not-estimable; no unsupported per-share value manufactured where capital/FCFF bridge is missing.
- PM recommendation is HOLD / no new BUY-ADD after candidate and risk audit; owner has NOT ACCEPTED this pass. The existing operational allocation is unchanged and no trade is implied.
- Remaining gaps: owner portfolio/SBMM/SBMX return for 18.12; portfolio return history from the 25.02.2025 MCFTR HWM for tail-MDD measurement; full covariance/stress matrix; SIBN FCFF normalization and ROSN net-debt bridge; OZON segment debt/lease and Fintech regulatory-capital allocation; FESH group IFRS and fleet data. The five-name valuation queue is no longer open.


## 2026-12-26 — independent Qwen audit, owner challenge and PM reflection
**Status:** This is the latest PM recommendation. It supersedes the 2026-12-25 no-ADD recommendation, but it does not overwrite the last owner-approved allocation. Current owner-approved operational allocation remains SBER 3.5%, TATN 2.5%, YDEX 0%, SBMM 94%, derivatives 0% until the owner accepts a new recommendation. No trade is claimed.

### Market regime: level, direction and acceleration
- **Long-cycle level:** MCFTR 25.12 close 6,490.26 versus ATH 8,244 (25.02.2025), drawdown approximately −21.27%; the −15% accumulated-drawdown flag remains active.
- **Equity short-term direction:** MCFTR rose +3.27% over 22–25.12 in the owner-matched daily series. IMOEX also rebounded from its 21.12 close; this is a short-term recovery, not proof of a new bull regime.
- **RGBI lead indicator:** MOEX-linked main-session history is approximately 109.30 on 25.12 versus 110.88 on 25.11 (about −1.43% over one month). It rebounded from 107.42 on 21.12 to 109.30 on 25.12 (+1.75%). Therefore the proposed 20-session positive-return T1 is NOT met, but the short-term bond-market turn is visible. Do not describe RGBI as unknown or wait for the policy rate to fall below 10%.
- **Rates/inflation:** CBR kept the key rate at 14% on 18.12. It reported underlying inflation at 5–7% SAAR, October–November current price growth 9.2% SAAR, core 8.8% SAAR and annual inflation 7.8% as of 14.12; inflation expectations remain high. The CBR's December analyst survey revised the 2027 average key-rate expectation to 13.5% from 12.8%, with average CPI expectation 6.1% from 5.8%.
- **Activity:** CBR reports business sentiment improved in October–December versus Q3 lows, consumer demand slowed versus H1 and investment activity continued recovering. This is a genuine positive counterweight to restrictive monetary conditions.
- **FX/fiscal/commodity:** USD/RUB strengthened from 83.21 on 22.12 to 82.05 on 25.12, easing imported-inflation pressure but reducing ruble revenue for exporters. KSE estimates November Russian oil-export earnings fell 22% m/m to $16.7bn; the narrower Urals discount did not offset the lower realized export price. Reuters estimates 2026 oil/gas budget revenue at a six-year low. This is a separate fiscal/export headwind.
- **Regime conclusion:** deep drawdown + improving short-term equity and bond impulse + still-negative medium-term RGBI trend + sticky inflation/restrictive rates + weaker oil-export revenue. Classify as **early transition / mixed**, not “everything is bad” and not confirmed positive.

### Qwen audit: accepted, limited and rejected
- **Accepted:** current holdings contain TATN as the only energy exposure; the other oil/gas names are candidates, not current portfolio overlap. Remove the claim that the current book has material multi-name energy overlap. TATN's 2.5% is a single-name/commodity exposure.
- **Accepted with refinement:** DOMRF must not be collapsed into a generic “bank factor” with SBER. Shared channels include rates, credit and domestic liquidity; DOMRF-specific channels include mortgage securitization, developer/project finance, escrow, housing policy and state programs.
- **Accepted:** DOMRF one-stage ER input g=4% is inconsistent with ROE around 20% and its 50% target payout policy. A 50% payout implies roughly 10% near-term book growth at 20% ROE. This does not make 10% a defensible perpetual terminal g; rebuild as a multi-stage ER/DDM model before initiating.
- **Accepted with refinement:** SBER payout policy targets 50%. At 20% ROE, g approximately 10% is payout-consistent near term, but not automatically a valid perpetual terminal growth rate. Qwen's g=8% is not accepted as a final correction because it implies a different retention/payout assumption unless separately justified. Rebuild with explicit near-term payout and long-run fade; do not use the prior one-stage output as decisive for further ADD.
- **Accepted:** the prior DOMRF capital-buffer explanation was weak and incomplete. Its 12.8% capital ratio versus 11.5% minimum is a 1.3pp buffer; SBER's reported 13.7% versus 13.3% is 0.4pp, but the ratios/regulatory regimes are not directly comparable. Do not reject DOMRF on capital buffer alone; the binding gap is payout-aware valuation and housing/credit stress.
- **Rejected as realized alpha:** Qwen's exposure/selection decomposition is an illustrative identity under a constant 6% equity weight and SBMM proxy. Actual portfolio weights changed during the measured period (including YDEX exit), so +0.674pp implied sleeve-minus-MCFTR is not verified realized selection performance. The qualitative point that low equity exposure materially contributed to benchmark lag remains plausible.
- **Rejected:** 25%/35% MDD limits do not imply 25%/35% maximum equity weights under a total-wipeout assumption. Those are portfolio-path drawdown limits, not a direct allocation formula.
- **Rejected as an isolated anomaly:** SBMM +0.10–0.12% moves recur on prior Fridays (including 27.11, 04.12, 11.12 and 18.12). The 25.12 +0.11% print is not a unique outlier; retain the owner-reported return but do not annualize nine sparse observations into a stable cash yield.
- **Accepted:** TATN is Ridge #1 but RS #6, not universally TOP1. Relative ranks are not expected returns or sizing rules.
- **Sharpe:** keep the owner-approved Sharpe convention. A reserve-dominated Sharpe does not establish that the reserve allocation is optimal or that the stock sleeve is efficient.

### PM allocation recommendation — pending owner acceptance
| Instrument | Recommended weight |
|---|---:|
| SBER | 3.5% |
| TATN | 4.5% |
| DOMRF | 0.0% |
| YDEX | 0.0% |
| SBMM | 92.0% |
| Derivatives | 0.0% |

Rationale:
- Move equity exposure from 6% to 8% as a first transition tranche. This is not a claim that the positive regime is confirmed; it recognizes the deep drawdown and the improving short-term MCFTR/RGBI impulse without waiting for a key-rate cut to 10%.
- TATN is a current Quant-union incumbent (Ridge #1 / RS #6) with an existing FCFE valuation; increase it by 2.0pp to 4.5% as a limited first tranche. Keep SBER at 3.5% until its payout-consistent multi-stage valuation is rebuilt; its current Quant ranks (Ridge #3 / RS #10) do not by themselves resolve the valuation inconsistency.
- Do not add DOMRF yet. Its distinct housing/developer-finance exposure is recognized, but the payout-inconsistent one-stage valuation must be rebuilt. No new position until the multi-stage ER/DDM is complete.
- Do not add LKOH/SIBN/ROSN/NVTK/GAZP merely to diversify tickers; current Quant eligibility and valuation/portfolio-fit gates still apply.
- Indicative Bear-price scenario using the existing valuation ranges: SBER 3.5% × approximately −39.3%, TATN 4.5% × approximately −34.0% implies roughly −2.9% NAV before correlations, reserve losses and path effects. This is a scenario shock, NOT portfolio MDD and NOT proof of compliance.
- This is a PM recommendation, not an owner-approved allocation and not a broker execution claim. Current operational state remains 3.5/2.5/0/94 until explicit owner acceptance.

### Transition checkpoints — provisional PM monitoring, not a backtested automatic rule
- **Current first tranche:** 8% equity as above, based on deep MCFTR drawdown and the short-term turn already observed.
- **Next step toward 10–12%:** require the equity rebound to hold (no renewed local low; higher low / sustained positive 1–2 week impulse), RGBI's 20-session decline to stop worsening, and market breadth to broaden beyond a narrow handful of names. A positive 20-session RGBI return is confirmation, not a prerequisite for the first tranche.
- **Next step toward 14–16%:** require sustained RGBI/OFZ improvement, broader market participation and improving earnings/netback/fiscal evidence. Do not wait for the policy rate to fall below 10%; do not use one rate cut as sufficient confirmation.
- **De-risking:** as MCFTR drawdown narrows toward <10% and broad participation/positive regime become established, reassess and begin trimming toward strategic risk rather than adding late. Valuation approaching Base/Bull is an additional trim trigger.
- These checkpoints are qualitative PM controls pending historical validation. They do not alter Quant signals, create automatic trades or supersede the 25% ordinary / 35% left-tail portfolio MDD limits.

### Remaining work
- Rebuild SBER and DOMRF financial-institution valuations with payout-consistent near-term growth and explicit terminal fade; do not use arbitrary single-stage g.
- Reconcile daily owner portfolio/benchmark inputs for 18.12 and obtain actual daily weights through the return window before claiming exposure/selection attribution.
- Track RGBI 5d/20d/1m/3m, OFZ YTM/duration, MCFTR trend/breadth, CNY/RUB, inflation expectations, fiscal/oil-export revenue and issuer earnings each full cycle.
- Full portfolio tail-MDD still requires the owner's daily portfolio return history from the relevant HWM episode; current nine-session fragment is not sufficient.


### Public source register for 2026-12-26 audit
- RGBI daily history: https://ru.investing.com/indices/russian-government-bond-rgbi-historical-data ; https://fire.bothub.ru/ru/ticker/bonds/rgbi/history ; https://cbonds.ru/indexes/RGBI/
- CBR key-rate decision and inflation commentary: https://www.cbr.ru/eng/press/keypr
- CBR December macro survey: https://www.cbr.ru/eng/statistics/ddkp/mo_br/
- KSE December 2026 Russian oil-export chartbook: https://institute.kse.ua/wp-content/uploads/2026/12/chartbook_eng_december_2026.pdf
- Reuters oil/gas revenue outlook: https://www.reuters.com/business/energy/russias-oil-gas-revenue-seen-six-year-low-despite-price-surge-2026-12-23/
- SBMM price history: https://tradealmanac.com/ru/markets/ru/funds/sbmm/history
- SBER dividend policy: https://www.sberbank.com/investor-relations/dividends
- DOMRF 50% payout policy and management comments: https://www.rbc.ru/quote/29/10/2026/6ae362149a79472ffb7f99d0 ; https://www.ratings.ru/about/news/Dom.rf-SR-news-241226/


## 14. Mandatory next-session scenario review — rerun of 2026-12-25 under regime-only reasoning

**Decision timestamp / evidence cut-off:** 2026-12-25 close and the public/issuer evidence already recorded in this file.  
**Next eligible session:** the 26–27 December weekend sessions are additional MOEX trading sessions; as of this review, the next upcoming session is 27.12.2026. 28.12 is the next standard weekday session. Official calendar: https://www.moex.com/n105719 and https://fs.moex.com/f/24057/dec26-jan27-rus-eng-kalendar-rus.pdf.  
**Method constraint:** no price momentum, technical patterns, moving averages, breadth acceleration or trader folklore are used as regime triggers.

### 14.1 Current regime and signal separation

- **Regime:** mixed / early transition, not confirmed positive and not uniformly negative.
- **Restrictive monetary conditions:** key rate 14% after the 18.12 CBR decision; current inflation and inflation expectations remain sticky. CBR December survey moved the 2027 average key-rate expectation to 13.5% from 12.8%, and CPI expectation to 6.1% from 5.8%.
- **Domestic activity:** business sentiment improved versus Q3 lows and investment activity was recovering, while consumer demand had slowed versus H1. This is a real positive counterweight, not proof that the cost of capital has normalized.
- **External/fiscal channel:** November oil-export earnings were estimated down 22% m/m to USD16.7bn; the stronger ruble eases imported inflation but reduces ruble translation of exporter receipts. The oil/gas budget-revenue outlook remains weak. This matters directly to TATN and to sovereign/fiscal risk.
- **Long-cycle valuation context:** MCFTR is approximately 21.27% below its 25.02.2025 all-time high. This is a valuation/cycle context only. No recent market return, rebound, RGBI price change or breadth acceleration is used to trigger risk deployment.
- **Quant signal:** the 25.12 RS/Ridge report is fresh and HEALTHY. TATN is Ridge #1 / RS #6; SBER is Ridge #3 / RS #10. The selector gate is present. It selects securities; it does not determine aggregate portfolio exposure.
- **Evidence limitation:** current OFZ yield-curve levels/real yields and a fresh whole-portfolio covariance/stress matrix are not established in this pass. RGBI price-index direction is deliberately excluded as a substitute for yield/term-premium evidence.

### 14.2 Fundamental scenario anchors for current holdings

Existing valuation cases, using the last recorded reference prices (SBER RUB275; TATN RUB556):

| Holding | Bear value | Base value | Bull value | Bear repricing | Base repricing |
|---|---:|---:|---:|---:|---:|
| SBER | 167 | 298 | 556 | -39.3% | +8.4% |
| TATN | 367 | 604 | 944 | -34.0% | +8.6% |

At the owner-approved weights (SBER 3.5%, TATN 2.5%), the direct contribution of those valuation repricings is approximately:
- Bear: **-2.22% NAV**;
- Base: **+0.51% NAV**;
- Bull: **+5.32% NAV**.

These are valuation-convergence sensitivities for the two equity holdings, not next-session return forecasts, not total-portfolio scenarios and not empirical MDD. They exclude dividends, reserve losses, correlations, gaps, taxes, costs and path effects. The asymmetry is not attractive enough to justify an automatic ADD on the selector signal alone.

### 14.3 Next-session scenarios, triggers and actions

**Scenario A — continuity / mixed regime (default).**  
Conditions: no material new CBR/inflation/fiscal/energy/issuer disclosure changes the 25.12 evidence; restrictive rates and sticky inflation remain, activity is better than Q3 but export/fiscal cash flow remains pressured.  
Trigger: absence of a material new causal fact. Do not use the session's equity price direction as a substitute.  
Action: **HOLD the owner-approved allocation**: SBER 3.5%, TATN 2.5%, YDEX 0%, SBMM 94%, derivatives 0%. No ADD, no new name, no futures overlay. This is not a 16% cap; it is a no-add decision because valuation asymmetry and the mixed macro regime do not yet justify additional risk.

**Scenario B — fundamental easing / improved risk-bearing capacity.**  
Trigger: new hard evidence that changes the cost-of-capital or cash-flow regime, such as a credible downward revision in inflation/expectations accompanied by lower market real yields/OFZ funding costs; or materially improved oil/export receipts and netbacks without offsetting fiscal extraction; or issuer disclosures that improve sustainable free cash flow, leverage or payout capacity. A single favorable headline or equity-market rebound is insufficient.  
Action: reopen the exposure decision in the same PM cycle. Use only currently Quant-selected securities and require an updated valuation with a genuine margin of safety. TATN and SBER remain selected, but their existing Base values are only about 8–9% above the reference prices while Bear values imply roughly 34–39% downside; therefore the current models do **not** yet authorize an automatic ADD. If the new evidence materially changes sustainable cash flow or discount rates, refresh the affected model and calculate the incremental portfolio stress loss before sizing. Long MIX futures remain unavailable for deployment until the regime case, contract economics, margin and whole-portfolio gap stress are explicitly reconciled.

**Scenario C — renewed monetary/fiscal/issuer deterioration.**  
Trigger: evidence of renewed inflation/expectations pressure or a more restrictive CBR reaction; a material rise in real/nominal OFZ funding costs; further deterioration in oil-export receipts/netbacks or a material increase in fiscal extraction; or issuer evidence of worsening credit quality, capital, leverage or cash conversion.  
Action: freeze all ADDs and new risk. Reassess the affected incumbent by causal channel: TATN first for oil netback/tax/fiscal deterioration; SBER for credit costs, asset quality, capital and payout deterioration. REDUCE only if the new evidence invalidates the valuation/thesis or breaches the whole-portfolio scenario-loss budget; do not mechanically sell on one market session or one unconfirmed data point. No futures leverage.

**Scenario D — discontinuous tail / market-access shock.**  
Trigger: material sanctions or payment/settlement restrictions, export/logistics interruption, exchange/clearing disruption, sovereign funding event, or a gap in liquidity/margin access that changes the ability to exit or maintain positions.  
Action: no new leverage; remove/avoid derivative exposure first if margin or settlement integrity is impaired; reprice issuer-specific cash flows and tradability; reduce the positions whose access/cash-flow assumptions are directly broken. Treat SBMM as a financial instrument with its own liquidity/market/settlement risks, not as a risk-free asset. Escalate to a full risk review.

### 14.4 Risk loading: no arbitrary 16% ceiling

The prior proposed 8% equity allocation (SBER 3.5%, TATN 4.5%) is **withdrawn**. Its incremental rationale relied partly on the short-term MCFTR/RGBI rebound, which is not an allowed trigger under the owner's regime-only instruction. The prior 10–12% and 14–16% ladder is also withdrawn; those levels were not derived from scenario-loss capacity.

There is no fixed 16% maximum equity allocation. As a sensitivity only, if the current SBER/TATN mix and its Bear valuation repricing (-37.07% per unit of equity sleeve) were scaled proportionally, the direct Bear valuation loss would be approximately:
- 6% equity sleeve: -2.22% NAV;
- 16% equity sleeve: -5.93% NAV;
- 32% equity sleeve: -11.86% NAV;
- 48% equity sleeve: -17.79% NAV.

This arithmetic demonstrates that 16% is not a natural risk ceiling. It does **not** authorize 32% or 48%: the scaling assumes unchanged SBER/TATN composition and Bear-value repricing, and omits reserve losses, covariance, other assets, path effects, gap risk and any futures margin/forced-liquidation effect. The approved 25% ordinary / 35% left-tail MDD limits remain whole-portfolio path constraints, not direct equity-weight formulas. A defensible higher exposure requires the missing whole-portfolio stress inputs and a favorable scenario/valuation case.

### 14.5 PM decision for the next session

- **Decision:** HOLD; no ADD / BUY / REDUCE / SELL; no derivatives.
- **Operational allocation remains:** SBER 3.5%, TATN 2.5%, YDEX 0%, SBMM 94%, derivatives 0%. This is the last owner-approved allocation; no trade is claimed.
- **Why:** the Quant selector is active, but the regime remains mixed and current Bear/Base valuation asymmetry does not support increasing the two incumbent positions. This is not a wait for a distant key-rate target and not a mechanical risk cap.
- **Immediate reopeners:** a new CBR/inflation/real-yield/fiscal/oil-netback/issuer disclosure meeting Scenario B or C; or a market-access event under Scenario D. If none occurs, retain the default action.
- **Not established:** empirical portfolio MDD from the 2025 HWM, complete portfolio covariance/stress, and reserve stress. No claim of MDD compliance or optimality is made.

