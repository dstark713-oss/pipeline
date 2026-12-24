# FULL PM CYCLE — signal / decision date 2026-12-24 — SCIENCE-v1.0

## Decision
**HOLD. No allocation change.** Working portfolio remains SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, other spot/SBLB 0%, derivatives 0%. This is a fresh full-cycle decision on the 24.12 Quant snapshot, not a deferral to the next day. No BUY/ADD/REDUCE/SELL.

## 1. Input and data-quality gate
- Owner-reported daily return: portfolio 0.00%; SBMM +0.03%; SBMX -0.16%. Matched cutoff not independently verified; owner values are accepted as the daily observation.
- Relative diagnostics: -0.03 pp vs SBMM and +0.16 pp vs SBMX. Benchmarks are descriptive only under the live pseudo-RL contract.
- Current holdings use the latest owner-accepted state carried forward from 16.12; no new holdings or derivatives were reported.
- Quant snapshot: `docs/tools/rs_ru_stocks/latest.md`, signal/data date 24.12, generated 17:28:51.839102 UTC.
- Missing: full daily portfolio-return history for current Sharpe/CAGR/MDD; 24.12 MCFTR total-return close; current broker NAV is not required by the live contract and was not requested. No 20/60/252 matched portfolio/benchmark series were available in this run.
- Futures agent: read `llm_memory/futures_psycho/PORTFOLIO_INTERFACE.md`, `OPERATING_PROTOCOL.md`, `HYPOTHESIS_LEDGER.md`, and `RESEARCH_LEDGER.md`. This is a portfolio interface/operating contract, not a validated live futures signal. No supported 1–5 day FORTS hypothesis or complete current contract trade proposal is recorded.

## 2. Daily reflection and Reward
Portfolio returned 0.00% on the session. It slightly lagged the cash-like SBMM reference and outperformed the falling SBMX reference. Neither comparison is a Reward hurdle. This is a neutral single-session observation, not evidence of skill or degradation.
Sharpe >1, ordinary MDD <25%, left-tail MDD <35% and absolute CAGR ≥30% cannot be assessed from one daily observation. Status: **INSUFFICIENT HISTORY**, not pass or breach. Do not infer the long-term Reward state from a flat day.

## 3. Cumulative reflection and correction
No new repeatable reasoning defect is established by one flat session. The main new information is the changed 24.12 Quant ranking and the macro update: oil export netback pressure is materially worse than a Brent-only narrative would suggest; the Russian key rate remains 14% with inflation at 7.29% y/y in November. This reinforces the prior caution on Russian energy names and rate-sensitive domestic equities. No methodology correction is justified.

## 4. Market context
**Russia:** current state **негативное**; short horizon (1–4 weeks) **умеренно негативное**; long horizon (3–6 months) **умеренно негативное → нейтральное**, conditional on renewed disinflation and credible easing.
- IMOEX closed 24.12 at 2,181.47, -0.50% on the day. The 21.12 decline (-2.22%) was followed by two positive sessions and another decline; no confirmed regime reversal.
- CBR held the key rate at 14% on 18.12; underlying price pressure and expectations remain high. November inflation was 7.29% y/y. CBR notes monetary transmission typically takes 3–6 quarters.
- Urals Baltic discount widened by $3.15 to $35.95/bbl for the week to 18.12, the widest since early 2023. Russian oil export earnings fell 22% m/m in November to $16.7bn in KSE's December chartbook. Brent fell 3.46% on 23.12 after immediate Iran-escalation risk receded; the geopolitical premium is unstable.
- EU's 22nd sanctions package (17.12) extends economic restrictions and adds energy/infrastructure restrictions, including port/refinery measures. Issuer and route-specific exposure remains material.

**Global:** current state **нейтральное**; short horizon **нейтральное → умеренно позитивное**, conditional on continuation of the US–China tariff truce and stable risk appetite; long horizon **умеренно негативное → нейтральное** due elevated rates, trade/critical-mineral uncertainty and energy-route risk.
- Christmas Eve global equity gains occurred in thin liquidity; US 10Y yield around 5.03% and a firm dollar remain a headwind for long-duration assets.
- Oil fell after geopolitical de-escalation comments, but shipping/energy infrastructure risks remain unresolved.

**MCFTR tail classification:** latest available MCFTR observation in the searched source is 23.12 (+1.49%), 6,443.70; 52-week high 7,283.10, about 11.5% below that high. No one-session -10% fall or observed 15% drawdown from the available 52-week high. The 24.12 MCFTR close and longer high-water series were unavailable, so the classification is provisional, not certified.

## 5. Quant audit
- Overall status HEALTHY; RS 240/60 HEALTHY; Ridge Target B/H20 HEALTHY.
- PIT TOP50: 50 valid adjusted-close series; 49 complete model candidates.
- Ridge version `ridge-b-h20-544fe5ddeaf5`; 151,052 training rows; last matured label 23.12.
- Historical OOS: 2,434 paired dates; latest bar 11.11 (43 calendar days old). The previously inspected `final_lockbox` is not untouched independent confirmation.
- Ridge absolute lift: negative at 63 and 126 observations, positive at 252; Ridge-minus-RS lift positive at all three windows. This is stale historical relative evidence, not fresh absolute-return validation.
- Current RS and Ridge scores remain relative ranks, not probabilities, expected returns, position sizes or standalone BUY instructions.

Current RS TOP10: CNRU #1, SIBN #2, LKOH #3, TATN #4, FLOT #5, HYDR #6, POSI #7, DOMRF #8, HEAD #9, SBER #10.
Current Ridge TOP10: TATN #1, LKOH #2, SBER #3, ROSN #4, SIBN #5, NVTK #6, OZON #7, GAZP #8, CNRU #9, DOMRF #10.
Current union: 14 tickers. MOEX exited the Ridge TOP10 (was #10 in the previous snapshot); it is not a holding and this alone creates no action. YDEX is outside both current selectors.

## 6. Per-ticker assessments
Horizons: short 1–4 weeks; long 3–6 months. States are PM judgements, not mechanical rank translations.

| Ticker | RS / Ridge | Current state | Short | Long | Main synthesis / action |
|---|---:|---|---|---|---|
| CNRU | 1 / 9 | нейтральное | умеренно негативное | нейтральное | Highest RS, weaker Ridge; housing/consumer credit and high-rate sensitivity. No valuation; no initiation. |
| SIBN | 2 / 5 | нейтральное | умеренно негативное | нейтральное | Strong dual selector, but oil netback, export discounts, sanctions and debt sensitivity. No independent valuation; no initiation. |
| LKOH | 3 / 2 | нейтральное | умеренно негативное | нейтральное | Strong dual selector; issuer-specific sanctions, foreign asset/settlement and export netback risks. No independent valuation; no initiation. |
| TATN | 4 / 1 | нейтральное | умеренно негативное | нейтральное → умеренно позитивное | Strongest Ridge, top-4 RS; integrated business and declared interim dividend support, but Urals discount/sanctions/factor overlap limit adds. HOLD existing 2.5%; no ADD without valuation and marginal risk test. |
| FLOT | 5 / — | умеренно позитивное | умеренно позитивное | нейтральное → умеренно позитивное | 9M TCE revenue +65%, EBITDA +114%, adjusted profit RUB30.8bn; net debt rose 80% to USD648m, cash/financial assets fell. Freight upside vs sanctions, fleet and route risk. Priority research candidate, not an approved position. |
| HYDR | 6 / — | нейтральное | нейтральное | нейтральное → умеренно позитивное | 9M revenue incl. subsidies +18.2%; H1 financial debt RUB883bn, +8.8% YTD; capex and state tariff/regulatory dependence. No Ridge confirmation or valuation. |
| POSI | 7 / — | нейтральное | умеренно негативное | умеренно позитивное | 9M revenue +48%, shipments +54%, IFRS net loss narrowed to RUB0.7bn; still weak cash conversion/seasonality and heavy R&D. No valuation or Ridge confirmation. |
| DOMRF | 8 / 10 | умеренно негативное | негативное | нейтральное | Dual selector but mortgage/real-estate credit cycle and high-rate sensitivity; no current issuer valuation/credit review. |
| HEAD | 9 / — | нейтральное | умеренно негативное | нейтральное | 9M revenue roughly flat and IFRS profit down 2.7%; Q3 adjusted EBITDA down 8.8%, staff costs up 11.9%. Labour-demand recovery depends partly on easing. |
| SBER | 10 / 3 | умеренно позитивное | нейтральное | умеренно позитивное | 9M IFRS profit +17%, ROE 24%, H20.0 13.7%. Strong Ridge/weak-edge RS; capital, credit costs and payout constrain. HOLD 3.5%; no ADD before Excess Return/DDM and credit-cycle valuation. |
| ROSN | — / 4 | нейтральное | умеренно негативное | нейтральное | 9M EBITDA +38%, FCF RUB733bn; capex RUB1.276tn and net debt/EBITDA 1.5x. Export netback and logistics constrain; no RS confirmation or valuation. |
| NVTK | — / 6 | нейтральное | умеренно негативное | умеренно позитивное | 9M production +3.3%, but gas sales incl. LNG -1.1%; export/LNG infrastructure and EU restrictions. No RS confirmation or independent valuation. |
| OZON | — / 7 | нейтральное | умеренно позитивное | умеренно позитивное | Ridge-only signal; e-commerce growth potential, but consumer demand, logistics/capex and high-rate valuation sensitivity. Current comparable valuation missing. |
| GAZP | — / 8 | умеренно негативное | умеренно негативное | нейтральное | Ridge-only; high capex/debt, export-market reset and weak distributable cash flow remain the main constraints. No independent valuation. |
| YDEX (holding) | — / — | умеренно позитивное | умеренно негативное | умеренно позитивное | Outside both selectors: blocks ADD, not automatic SELL. 9M revenue +16%, adjusted EBITDA +30%, adjusted net profit +46%, ROIC 32%; 2026 guidance withdrawn after data-centre attacks. HOLD 2% pending retention/REDUCE valuation counterfactual. |

## 7. Scientific evidence check
The live question: does a refreshed cross-sectional momentum shortlist, following a sharp down session and short rebound, justify more equity risk or a momentum-led add?
- Moskowitz, Ooi & Pedersen (2012), “Time Series Momentum,” JFE: persistence documented across 58 liquid futures/forwards and multiple asset classes, but this is time-series momentum, not this stock cross-sectional selector.
- Dierkes & Krupski (2022), “Isolating Momentum Crashes,” JEF: momentum crash risk clusters around sharp rebounds after bear markets. This supports explicitly separating selector strength from downside/reversal safety; it is not a direct MOEX signal.
- Cederburg et al. (2020), “On the Performance of Volatility-Managed Portfolios,” JFE: broad real-time evidence challenges universal benefit from volatility management. No automatic volatility overlay is justified.
- Page & Panariello (2018), “When Diversification Fails,” FAJ: downside dependence can differ from full-sample correlation; our missing factor/covariance evidence cannot be replaced by sector labels.
- Harvey, Liu & Zhu (2016), “... and the Cross-Section of Expected Returns,” RFS: multiple testing raises the evidence bar; current RS/Ridge agreement is not independent replication because inputs/data context overlap.

Disposition: apply these as interpretive constraints only. No new rule, score, gate or allocation is derived from papers. Transferability to MOEX remains limited and must be justified by mechanism.

## 8. Valuation and compilation
The independent valuation framework is binding. A new position or material ADD requires an issuer-appropriate independent valuation; ranks, dividend yield, ROE and analyst targets do not waive this gate.
- SBER: Excess Return/DDM required. 9M profit/ROE support operating quality but capital adequacy and normalized credit costs/payout remain unresolved.
- TATN/SIBN/LKOH/ROSN/GAZP/NVTK: normalized scenario FCFF with realized export netbacks, tax, logistics, capex, debt and issuer-specific sanctions. Brent alone is not a cash-flow proxy.
- FLOT: normalized mid-cycle scenario FCFF with TCE/fleet/contract mix, utilization, capex, debt, insurance and sanctions.
- YDEX/OZON/POSI/HEAD: segment-level/staged cash-flow model and reverse valuation; infrastructure, consumer demand, labor costs, capex and working capital need explicit treatment.
- CNRU/DOMRF: housing/credit-cycle and funding/capital model, not a generic industrial DCF.
- HYDR: regulated utility scenario valuation with capex, debt, tariffs and subsidy assumptions.

A complete comparable DCF/DDM matrix was **not** produced in this cycle. This is an explicit PM work gap, not an implied cheap/expensive verdict. Therefore all new initiations and ADDs remain blocked by missing valuation evidence. Existing positions are not automatically sold because the selector signal is absent or valuation work is incomplete.

Compilation: TATN/LKOH/SIBN are strong dual-ranked names but share material energy/export/netback exposure; TATN is already held. SBER is a dual-ranked incumbent with better operating evidence. FLOT has the strongest fresh operating momentum among RS-only names but leverage/cash and freight-normalization questions remain. YDEX has operating growth but no selector support and unresolved incident/valuation risk. No unheld candidate has a complete quant + fundamental + valuation + portfolio-fit package.

## 9. Risk budget
- Empirical MDD/Sharpe/CAGR: unavailable from the single supplied daily observation and incomplete return history; no pass/breach claim.
- Scenario risk: no certified current covariance/stress matrix. Do not present sector overlap as measured correlation.
- Spot exposure: 8% NAV (SBER 3.5%, TATN 2.5%, YDEX 2.0%), reserve 92%, no reported leverage, derivatives 0%.
- Arithmetic sleeve diagnostics: a 50% loss across the entire 8% equity sleeve contributes about -4% to NAV; a total wipeout of that sleeve contributes -8% before any loss/marking/operational risk in SBMM or other effects. This is not a portfolio MDD estimate or proof of the <25% / <35% targets.
- TATN is 31.25% of the equity sleeve and is the only direct oil producer holding; no evidence here proves a measured factor concentration breach.
- No FORTS position: futures hypothesis H-FP-001 remains PROPOSED, not SUPPORTED; transfer of spot RS/Ridge or global H20 findings to 1–5 day FORTS is invalid without a separate test. No contract-level current signal, entry, expiry, invalidation, margin and lot specification was supplied. Futures allocation remains 0%.

## 10. Allocation and alternatives
**Decision: HOLD.**
- SBER 3.5% — HOLD. Strong Ridge, weaker RS, good reported earnings; no valuation/capital-cycle case to increase.
- TATN 2.5% — HOLD. Strongest dual ranking; oil netback and sanctions pressure argues against ADD, not enough to REDUCE.
- YDEX 2.0% — HOLD. Selector exit blocks ADD, but operating growth and lack of a completed retention/REDUCE valuation counterfactual do not justify forced exit.
- SBMM 92.0% — retain reserve. High-rate carry is useful, but not treated as guaranteed risk-free or as a substitute for MCFTR.
- Other spot/SBLB 0%; derivatives 0%.

Rejected alternatives:
- TATN ADD / SBER ADD: valuation and marginal risk contribution missing.
- LKOH/SIBN/ROSN/NVTK initiation: oil netback, sanctions, factor overlap and valuation unresolved.
- FLOT initiation: strong operating data but no normalized freight valuation or portfolio diversification proof.
- HYDR/POSI/DOMRF/HEAD/CNRU/OZON initiation: single-selector or rate/cycle risks plus missing valuation.
- YDEX REDUCE/SELL: no completed counterfactual establishing that capital should be redeployed now.
- Futures LONG: no supported hypothesis or executable contract signal.

Falsifiers/triggers: material Quant deterioration; fresh issuer data changing cash flow/debt/capital; sustained improvement/worsening in Urals netback and sanctions routes; verified valuation showing an incumbent dominated by a candidate after costs/taxes; measured factor/stress evidence; owner-reported holdings or derivatives changes.

**Self-audit: INCOMPLETE.** Full signal universe covered and decision made, but the comparable valuation matrix, complete daily return history, factor/covariance stress and 24.12 MCFTR close remain unavailable. This prevents a claim of optimal allocation or quantified target compliance. No Research Agent or Quant Tool code changed. SCIENCE-v1.0 methodology remains frozen.

---

# DAILY OBSERVATION — 2026-12-24 — Quant refresh received

**Owner-reported returns:** portfolio 0.00%; SBMM +0.03%; SBMX -0.16%. Portfolio lagged SBMM by 0.03 percentage points and beat SBMX by 0.16 pp. These are descriptive benchmark comparisons only; under the current live pseudo-RL contract they are not a benchmark-hurdle Reward. One session is not evidence of performance degradation.

**Quant snapshot:** `docs/tools/rs_ru_stocks/latest.md`; signal/data date 2026-12-24; generated 2026-12-24T17:28:51.839102Z. RS 240/60 and Ridge Target B/H20 both HEALTHY. PIT TOP50 50 valid adjusted-close observations; 49 complete model candidates. Ridge version `ridge-b-h20-544fe5ddeaf5`; 151,052 training rows; latest matured label 2026-12-23. Historical OOS monitor HEALTHY, 2,434 paired dates; latest OOS bar 2026-11-11, 43 calendar days old. Historical absolute Ridge lift remains negative at 63/126 and positive at 252; Ridge-minus-RS lift positive at all three windows. This remains stale historical evidence, not fresh absolute-return validation.

**Current selector output:** RS TOP10 = CNRU, SIBN, LKOH, TATN, FLOT, HYDR, POSI, DOMRF, HEAD, SBER. Ridge TOP10 = TATN, LKOH, SBER, ROSN, SIBN, NVTK, OZON, GAZP, CNRU, DOMRF. Relative ranks are not absolute-return forecasts, probabilities, position sizes or standalone trade instructions.

**Interpretation:** this is a refresh/retrain of the existing RS 240/60 + Ridge H20 quantitative layer, not evidence that a new model family or new quantitative layer has been completed. The signal output has changed and is the input for the next full PM/allocation review. The futures-agent contract is reported as prepared, but no actual derivative signal, complete trade specification or owner approval is recorded here; derivatives exposure remains 0%.

**Market check:** IMOEX closed lower on 24.12 (sources report approximately -0.33% to -0.50%; vendor values differ), following two recovery sessions. This is not a left-tail trigger. The CBR key rate remains 14%; its 18.12 statement highlighted renewed underlying price pressure and high inflation expectations. No single-day performance or market move justifies changing the portfolio.

**Decision for this observation:** maintain current owner-approved portfolio pending the planned full allocation review on the refreshed Quant snapshot. HOLD; SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, other spot/SBLB 0%, derivatives 0%. No BUY/ADD/REDUCE/SELL. SCIENCE-v1.0 remains frozen; this data refresh does not itself authorize a methodology redesign.

---

# PM VERSION FREEZE — SCIENCE-v1.0 — 2026-12-24

- Initial scientific-literature calibration completed and committed in `SCIENTIFIC_EVIDENCE_REVIEW.md`.
- Standing scientific layer is active for every full PM cycle: after current market/narrative assessment, before final compilation. Targeted review; no fixed daily paper count.
- Three evidence streams: accumulated live learning / historical narrative; current Quant-market-issuer-portfolio evidence; scientific literature.
- Literature informs mechanisms, counterarguments, limitations and testable hypotheses. It does not independently authorize trades, override Quant gates or change allocation.
- **Version freeze:** no methodology/protocol redesign until either (1) a new quantitative layer is ready, or (2) degradation in live results warrants review. One noisy daily return is not enough by itself.
- No allocation, Reward target, Quant Tool, Research Agent or trading-authority change is part of this update.

---

# Owner-approved live pseudo-RL clarification — 2026-12-24

- Daily input: owner-supplied actual portfolio percentage return. No routine NAV reconstruction, broker ledger or custom monitoring tool.

**Authority:** this top block is the current owner-approved operating state and supersedes older Reward, NAV and dynamic-MDD wording retained in historical entries below. Do not treat superseded instructions as active.

- Targets: simplified annualized Sharpe (r=0) >1; ordinary working MDD <25%; MDD during MCFTR left-tail episodes <35%; absolute annualized CAGR ≥30%.
- Sharpe convention: mean daily return / daily standard deviation × sqrt(252), with risk-free rate fixed at zero.
- CAGR and MDD use the compounded daily-return path.
- MCFTR left-tail flags: (1) one-session fall ≥10%; (2) accumulated drawdown ≥15% from prior high-water mark. Public sources only; no custom monitor.
- MCFTR remains primary market reference; SBMX/SBMM and other benchmarks are descriptive context, not Reward hurdles.
- Daily pseudo-RL is verbal/multi-timescale reasoning feedback against actual results and prior ex-ante reasoning. No GPT-weight training.
- Five-year narrative calibration covers approximately 2021-12-24 to 2026-12-24. It is not a quote-driven backtest and creates no historical PnL or metric validation.
- No allocation, trade authority, Quant Tool or Research Agent change.

# Owner-approved live pseudo-RL reward contract — 2026-12-24

This is the current Portfolio Agent objective and supersedes earlier benchmark-hurdle and dynamic-MDD wording for prospective reward evaluation.

**Live targets**
- Annualized Sharpe Ratio > 1.0.
- Working-regime MDD < 25%.
- Left-tail / extreme-downside episode MDD < 35%.
- Absolute annualized CAGR ≥ 30%.

**Benchmarks:** MCFTR remains the primary market reference. SBMX, SBMM and future cross-asset benchmarks are descriptive references only. No benchmark hurdle defines Reward; the former `PortfolioReturn - max(SBMX, SBMM)` and fixed 50/50 mix are historical methodology.

**Learning mode:** existing live daily pseudo-RL loop. Daily portfolio outcomes, rolling risk/growth metrics, ex-ante forecast maturity, decision/process quality and narrative context update persistent reasoning. No quote-driven five-year strategy backtest. The five-year broad-brush narrative/news pass requested by the owner is for qualitative reasoning calibration only and must control hindsight bias. It does not validate quantitative performance metrics.

**Important:** CAGR 30% is a hard strategic objective, not a daily pass/fail trigger or permission to chase risk. Risk limits take precedence. A single daily return is not a standalone reward verdict. GPT base-model weights are not updated by this process.

**Current portfolio remains unchanged:** HOLD; SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, other spot/SBLB 0%, derivatives 0%. No trade authority is created by the reward update.

---

# Independent Qwen review — signal/decision date 2026-12-23

**Disposition: HOLD. Qwen's proposed allocation is not adopted.** This is an independent PM review of the external opinion, not an owner instruction and not an execution. Owner-approved allocation remains SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, other spot/SBLB 0%, derivatives 0%.

## Accepted corrections to the prior PM analysis

1. The prior oil-market framing was too coarse. Brent alone is not the realized Russian producer price. The Urals Baltic discount to Dated Brent widened to $35.95/bbl for the week ending 18.12.2026, a material negative netback signal. Reassess oil producers using realized export netbacks, tax/logistics, refining and domestic sales, not Brent alone.
2. The 18.12 CBR decision at 14% and the raised 2027 average-rate path (12.5–13.5% baseline) strengthen the high-for-longer downside for long-duration and rate-sensitive equities.
3. Sanctions must be issuer- and jurisdiction-specific. Gazprom Neft is on the US SDN list; Lukoil and Rosneft were designated in the October 2025 OFAC package. PJSC Tatneft is subject to UK sanctions (18.12.2025); absence of US SDN designation does not mean low overall sanctions exposure. EU listings in November 2026 include Tatneft subsidiaries.
4. SBER's 9M26 IFRS net profit grew 17%, ROE was 24%, and H20.0 was 13.7%. This strengthens the fundamental case, but forecast dividends are not declared dividends and the capital-policy conditions do not guarantee a payout.
5. FLOT's 9M26 TCE revenue grew 65%, EBITDA 114%, adjusted profit was RUB30.8bn / RUB12.97 per share, and net debt/EBITDA was 0.7x. However, absolute net debt rose about 80% to USD648m from USD359m and cash/financial assets declined. FLOT is promoted to a priority research candidate, not an approved position.
6. TATN's 9M26 board recommendation is RUB64.32/share in total, with RUB31.44/share as the additional cash tranche. The disclosure found for the register date states 10.01.2027, not 22.01.2027. Verify final AGM/corporate-action status before relying on payment timing.

## Rejected parts of Qwen's reasoning

1. Do not replace the owner-approved mandate with a cash-carry objective. The mandate hurdle remains max(SBMX, SBMM), assessed on matched total-return periods. SBMM yield is an important opportunity-cost input, not a substitute mandate.
2. The five daily SBMM observations do not establish a 9.1–13.1% annual yield range. Those are alternative annualizations under different day-count assumptions, not verified fund yields. Reconcile NAV total return over longer calendar periods, including fees and actual accrual.
3. Dividend yield, ROE and capital adequacy are not a complete valuation. Qwen's SBER 8% and TATN 5% weights are not supported by comparable P/E, P/B, normalized earnings, credit-cost and marginal portfolio-risk analysis.
4. FLOT's freight mechanism is plausible but not proven as portfolio diversification. No measured covariance/factor contribution or full position-level spot/contract exposure was supplied. Its 6.5–7.55 RUB dividend is a forecast, not an announced payment.
5. The 15% equity-sleeve stress arithmetic (15% × -80% = -12% NAV; total wipeout = -15% NAV) is a single-sleeve shock, not portfolio MDD utilization or proof that the dynamic MDD target is respected. The current -16.5% point remains qualitative, not a certified binding constraint.
6. YDEX being outside the selector union and failing a fresh initiation test blocks ADD but does not automatically imply SELL to zero. Retention/REDUCE requires a valuation, transition-cost and tax counterfactual.
7. No-carry or current IFRS losses alone do not eliminate every capital-appreciation thesis. Each exclusion needs an explicit expected-return/risk comparison.

## Decision and portfolio implications

**HOLD, no BUY / ADD / REDUCE / SELL.** Retain SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%; derivatives 0%.

- SBER: stronger operating evidence; no increase until valuation, capital/dividend and credit-cycle analysis are complete.
- TATN: retain current position; no increase until netback, sanctions, valuation and marginal oil-factor contribution are assessed.
- FLOT: elevate to priority research candidate; no 2% initiation until valuation, dividend status, sanctions, fleet/contract mix and portfolio factor contribution are measured.
- SIBN/LKOH/ROSN: stricter oil-netback and issuer-specific sanctions review; no automatic liquidation or initiation from rank alone.
- YDEX: retain pending explicit retention/REDUCE counterfactual; no ADD.
- Dynamic MDD working point remains -16.5% qualitative; no claim that a 15% equity sleeve fits a certified risk budget.

Qwen correctly identified material omissions in the prior PM analysis. The review therefore changes the research priorities and strengthens the negative oil/high-rate risk assessment, but does not supply enough evidence to change the portfolio weights. The 8% equity sleeve is not declared optimal; it remains the owner-approved current state pending comparative portfolio tests.

## Required follow-up work

1. Reconcile SBMM calendar total return and effective annual yield using actual NAV history over 20/60/252 sessions and longer calendar windows.
2. Build comparable valuation and downside matrices for SBER, TATN and FLOT, including declared vs forecast distributions.
3. Build issuer-specific Urals/netback, sanctions, tax, logistics and refining exposure for SIBN/TATN/LKOH/ROSN.
4. Test FLOT's actual spot/contract fleet mix, freight sensitivity and portfolio factor/covariance contribution.
5. Complete 8/10/12/15% equity-sleeve counterfactuals under matched expected-return, benchmark, stress and liquidity assumptions. Do not infer risk capacity from the isolated -80% sleeve shock.
6. Complete YDEX retention/REDUCE counterfactual with valuation, transition costs and tax data.

**Self-audit: INCOMPLETE.** No portfolio weights changed. No Research Agent or Quant Tool code was modified.


---

# ACTIVE PM DECISION — signal date 2026-12-23 / decision date 2026-12-23

**Status: HOLD. No allocation change.** Full PM cycle triggered by material Quant rank/universe changes. Quant signal/data date 2026-12-23; generated 2026-12-23T17:11:10.933365Z. Owner-reported daily performance for 23.12 was received before this decision. The owner-accepted portfolio state remains the 16.12 allocation, last reaffirmed 21.12: SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%; other spot/SBLB 0%; derivatives 0%.

## 1. Daily reflection and mandate scorecard

Owner-reported returns for 23.12: Portfolio +0.12%; SBMM +0.04%; SBMX +1.19%.

- Hurdle = max(SBMM, SBMX) = +1.19%.
- Mandate Reward = +0.12% - 1.19% = **-1.07 pp**.
- Portfolio vs SBMM = **+0.08 pp**.
- Portfolio vs SBMX = **-1.07 pp**.
- Fixed 50/50 benchmark mix = **+0.615%**; portfolio vs mix = **-0.495 pp**.

Three-session matched compounded observations for 21–23.12, using owner-reported returns:
- Portfolio: **+0.210038%**
- SBMM: **+0.110040%**
- SBMX: **+1.035823%**
- Fixed daily-reset 50/50 mix: **+0.581743%**
- Three-session mandate Reward vs compounded hurdle: **-0.825785 pp**
- Portfolio vs compounded 50/50 mix: **-0.371705 pp**

This is only a three-session observed window, not a 20/60/252-session performance assessment. 18.12 owner performance remains missing; do not interpolate. No full NAV/flow/fee ledger was supplied, so these are owner-reported daily returns, not independently reconciled total-return series.

### 23.12 proxy attribution

Assumptions only: constant 8% equity / 92% SBMM reserve proxy, no other sleeve, no leverage, no external flows. Actual sleeve returns were not supplied.

- Implied equity-sleeve return: **+1.04%**, solved from portfolio +0.12% and SBMM +0.04%.
- Exposure contribution to fixed 50/50 mix-relative result: **-0.483 pp**.
- Implied selection contribution: **-0.012 pp**.
- Residual: **0.000 pp by construction**, because the equity sleeve is inferred; this is not independent validation.

Exposure explains almost all of the observed -0.495 pp mix-relative result under this proxy. This does not prove that the underlying stock selection was poor or that the implied sleeve return was actually +1.04%; it demonstrates the arithmetic consequence of the 8/92 split under the stated assumptions.

At 8% equity, with SBMM +0.04% and SBMX +1.19%, the equity sleeve would have needed approximately **+14.415%** to clear the daily mandate hurdle. This again exposes structural tension between a defensive allocation and a max(SBMX,SBMM) daily hurdle. It does not justify increasing risk mechanically.

## 2. Quant input audit — 23.12

Source: `docs/tools/rs_ru_stocks/latest.md`; generated 2026-12-23 17:11:10.933365 UTC. Overall, RS and Ridge **HEALTHY**; PIT TOP50 has 50 securities with valid adjusted closes; 49 complete model candidates. Ridge version `ridge-b-h20-367bd44b2534`; 151,003 training rows; last matured label 2026-12-22.

| Ticker | RS rank | Ridge rank |
|---|---:|---:|
| SIBN | 1 | 6 |
| CNRU | 2 | 9 |
| TATN | 3 | 1 |
| LKOH | 4 | 2 |
| FLOT | 5 | — |
| HYDR | 6 | — |
| DOMRF | 7 | — |
| POSI | 8 | — |
| HEAD | 9 | — |
| SBER | 10 | 3 |
| ROSN | — | 4 |
| NVTK | — | 5 |
| OZON | — | 7 |
| GAZP | — | 8 |
| MOEX | — | 10 |

Union: **15 tickers**. Relative ranks are not absolute-return forecasts, probabilities, position sizes or standalone BUY instructions. RS/Ridge share overlapping data and model context; agreement is corroborating evidence, not independent replication.

Historical OOS monitor: HEALTHY/COMPLETE, 2,434 paired dates; latest OOS bar 2026-11-11, **42 calendar days old**. Ridge absolute lift remains negative over 63 and 126 observations and positive over 252; Ridge-minus-RS relative lift is positive across all three windows. This is stale historical validation for current absolute-return expectations, not fresh proof of alpha. `final_lockbox` was previously inspected and is not untouched independent confirmation.

Material changes versus 22.12:
- CNRU moves to RS #2 / Ridge #9.
- TATN becomes RS #3 / Ridge #1.
- LKOH RS #4 / Ridge #2.
- SBER RS #10 / Ridge #3.
- HYDR and HEAD enter RS TOP10; OZON enters Ridge TOP10.
- ROSN remains Ridge #4 but drops out of RS TOP10.
- FLOT remains RS TOP10 but is no longer in Ridge TOP10.
- Current union expands to 15; YDEX remains outside.

## 3. Market context

Local market: IMOEX recovered on 23.12 after the 21.12 selloff; one current historical feed reports a 23.12 close of 2,188.97 (+1.18%), following +1.68% on 22.12. Treat the two-session rebound as a recovery attempt, not a confirmed regime reversal. Data vendors show inconsistent provisional 23.12 values, so the exact close should be refreshed against MOEX official end-of-day data before using it in a later cumulative market study.

The CBR's December macro survey raised its 2026 year-end CPI forecast to 7.4% from 7.1% and 2027 CPI to 5.2% from 5.0%; expected 2026 GDP growth is 0.7%. The policy rate remains 14% after the 18.12 decision, with the CBR retaining an explicitly hawkish risk balance. On 23.12 Brent moved sharply lower intraday after US comments reduced immediate Iran-escalation concerns, illustrating that the recent oil risk premium is event-sensitive.

- Russia/local: current state **негативное**; short horizon **умеренно негативное**; long horizon **умеренно негативное → нейтральное**, conditional on sustained disinflation and a credible easing path.
- Global: current state **умеренно негативное**; short horizon **умеренно негативное**; long horizon **нейтральное**, with geopolitical supply shocks and high-rate sensitivity as the main counterforces.

The local equity rebound improves near-term price action but does not neutralize the domestic discount-rate problem. The oil impulse is not a stable substitute for company cash-flow and valuation work.

## 4. Per-ticker assessment — full current union plus incumbent YDEX

These are PM qualitative states, not a mechanical translation of ranks. Short horizon is 1–4 weeks; long horizon 3–6 months.

| Ticker | RS / Ridge | Current state | Short horizon | Long horizon | PM synthesis / status |
|---|---:|---|---|---|---|
| SIBN | 1 / 6 | нейтральное | умеренно позитивное | нейтральное | Strong selector rank; 9M EBITDA growth, but net debt rose materially. Oil/export and sanctions sensitivity. No valuation or measured diversification case; no ADD. |
| CNRU | 2 / 9 | нейтральное | умеренно негативное | нейтральное | High-rate and housing-credit sensitivity; selector rank improved sharply but does not offset rate regime. No ADD pending valuation and balance-sheet review. |
| TATN | 3 / 1 | умеренно позитивное | умеренно позитивное | нейтральное → умеренно позитивное | Strong dual-rank evidence and 9M RAS earnings growth; RAS is not a consolidated valuation substitute. Existing 2.5% HOLD; no ADD until valuation, taxes and marginal factor contribution are reviewed. |
| LKOH | 4 / 2 | нейтральное | нейтральное → умеренно позитивное | нейтральное | Strong dual-rank unheld candidate. Sanctions, foreign-asset, fiscal and oil risks; no sufficiently comparable consolidated valuation. No initiation. |
| FLOT | 5 / — | умеренно позитивное | умеренно позитивное | нейтральное → умеренно позитивное | Strong 9M operating growth and lower reported leverage; tanker rates, sanctions, insurance and route risk. No valuation or portfolio diversification proof; no ADD. |
| HYDR | 6 / — | нейтральное | нейтральное → умеренно позитивное | нейтральное | New RS candidate and strong single-session market move; utility balance-sheet/capex and rate sensitivity remain. One-day strength is not an entry thesis. |
| DOMRF | 7 / — | умеренно негативное | негативное | нейтральное | Rate-sensitive housing finance; high-for-longer pressure dominates near-term. No ADD. |
| POSI | 8 / — | нейтральное | умеренно негативное | умеренно позитивное | Revenue/shipments growth is encouraging, but IFRS loss and cash-conversion/execution risk remain; high rates weigh on valuation. |
| HEAD | 9 / — | нейтральное | умеренно негативное | нейтральное | Recruitment demand and wage cycle remain cyclical; no Ridge confirmation and no valuation case. |
| SBER | 10 / 3 | умеренно позитивное | нейтральное → умеренно негативное | умеренно позитивное | 9M IFRS net profit +17%, ROE 24%; H20.0 capital adequacy 13.7% is a constraint after payout. Existing 3.5% HOLD; no ADD without valuation and credit-cycle review. |
| ROSN | — / 4 | нейтральное | умеренно позитивное | нейтральное | Ridge support and strong 9M EBITDA/profit/FCF growth; capex and net leverage elevated, plus sanctions/oil-factor risk. No ADD. |
| NVTK | — / 5 | нейтральное | нейтральное → умеренно позитивное | умеренно позитивное | Production grew 3.3% over 9M, while total gas sales including LNG fell 1.1%; export/LNG infrastructure and sanctions remain key. No ADD. |
| OZON | — / 7 | нейтральное | умеренно позитивное | нейтральное → умеренно позитивное | New Ridge candidate; operating growth potential but consumer demand, logistics/capex and valuation sensitivity. Need fresh comparable fundamentals before any proposal. |
| GAZP | — / 8 | умеренно негативное | умеренно негативное | нейтральное | Debt, capex and weak distributable cash constrain equity thesis despite improved EBITDA; no ADD. |
| MOEX | — / 10 | нейтральное | умеренно негативное | нейтральное | Exchange earnings can benefit from volatility/turnover, but lower market activity and market-structure/regulatory risks remain. No ADD. |
| YDEX (incumbent) | — / — | умеренно позитивное | умеренно негативное | умеренно позитивное | Outside current selector union. Prior growth was solid but FY26 guidance was withdrawn after infrastructure incidents; capex, infrastructure and high-rate valuation risk. No ADD; retention vs REDUCE remains an explicit open counterfactual, not an automatic sale. |

## 5. Nonlinear compilation and incumbent tests

- **TATN** is the strongest dual-rank name in the current snapshot, but it is already held at 2.5%. Rank improvement does not independently justify increasing the position. Valuation and marginal contribution remain missing.
- **LKOH** is the strongest dual-rank unheld candidate. Its selector evidence is not enough to clear valuation, sanctions and whole-portfolio risk gates. No initiation.
- **CNRU** has a very high RS rank but weak Ridge confirmation (rank 9) and direct exposure to the still-restrictive rate regime. Not a clean new buy.
- **SIBN** ranks RS #1 but has material debt and oil/export exposure. Do not equate rank leadership with best risk-adjusted entry.
- **FLOT** and **HYDR** have strong RS positions, but no current valuation or measured factor-diversification case.
- **SBER** remains a hold, not an automatic reduction. Its #10 RS / #3 Ridge position is mixed, while operating profitability is strong and capital adequacy is a genuine constraint. The fresh initiation-from-cash test is incomplete.
- **YDEX** is outside both current TOP10 selectors. This blocks ADD but is not a sufficient standalone SELL signal. The 2% holding needs a full retention/REDUCE comparison with valuation, transition costs and tax data.
- Sector labels are not a measured factor model. Oil/export overlap among SIBN, TATN, LKOH and ROSN remains a hypothesis until covariance/factor decomposition is run.
- Futures Psycho H-FP-001, H-FP-004 and H-FP-005 are KILLED for their tested specifications. No approved derivatives signal exists; futures exposure remains 0%.

## 6. Risk budget

Local regime remains negative but not absolute-collapse; the recent rebound does not justify moving to the permissive end of the MDD range. Retain the **−16.5% qualitative modeled-MDD working point** from the prior PM calibration. This is not a measured empirical MDD, a certified scenario limit or a guarantee. Empirical risk remains unavailable without complete NAV/flows/fees; current scenario covariance/stress inputs remain uncertified; the approximate 8% sleeve total-loss tail bound remains a separate tail diagnostic and cannot be treated as MDD utilization.

No increase in equity exposure is justified by one day of SBMX underperformance. The 8% equity / 92% reserve construction naturally lags a strong equity benchmark day; the mandate hurdle tension must be surfaced, not solved by chasing the index.

## 7. Allocation decision — 23.12.2026

**HOLD. No allocation changes.**

| Instrument | Current / target weight | Decision |
|---|---:|---|
| SBER | 3.5% | HOLD |
| TATN | 2.5% | HOLD |
| YDEX | 2.0% | HOLD pending retention/REDUCE test; no ADD |
| SBMM | 92.0% | HOLD |
| Other spot / SBLB | 0.0% | No position |
| Futures / derivatives | 0.0% | No exposure; no approval |
| **Total** | **100.0%** | |

No BUY / ADD / REDUCE / SELL. This is a conservative no-trade decision under incomplete valuation and risk evidence, not a claim that the incumbents are optimal. Owner approval is required before changing capital.

## 8. Alternatives, counterfactuals, falsifiers and open work

Alternatives considered:
1. Add TATN due to dual-rank leadership: rejected pending valuation and marginal portfolio contribution.
2. Initiate LKOH: rejected pending consolidated valuation and factor-risk review.
3. Initiate CNRU/FLOT/HYDR due to high RS ranks: rejected because rank alone does not clear valuation, regime and risk gates.
4. Reduce YDEX because it left the selector: rejected as an automatic action; the exact residual weight and full exit case are not established.
5. Increase equity to reduce SBMX up-day lag: rejected because one-day benchmark lag is not a risk-budget signal and the current mandate does not authorize chasing the benchmark.

Decision falsifiers / review triggers:
- New Quant deterioration, technical DEGRADED/BLOCKED status, or a persistent loss of incumbent selector/fundamental support.
- Material change in CBR policy/inflation path, fiscal/tax regime, sanctions, oil/export logistics or issuer guidance.
- Fresh valuation showing an incumbent's expected return is inferior to a feasible alternative after risk, costs and taxes.
- Verified portfolio covariance/stress analysis showing current equity weights breach the dynamic risk budget.
- Owner reports a holdings change, execution deviation or new cash-flow/position data.

Open PM work (not completed):
1. Matched 20/60/252-session total-return comparisons for actual portfolio, SBMX, SBMM, fixed 50/50 mix, mechanical RS TOP10, mechanical Ridge TOP10 and matched-exposure passive equity/cash comparator.
2. Public valuation matrix for all 15 current Quant names plus YDEX and other incumbents, with timestamp, source, denominator and accounting comparability.
3. Explicit initiation-from-cash and retention/REDUCE counterfactuals for SBER, TATN and YDEX, including transition costs/taxes only where evidenced.
4. Factor/covariance and NVTK gas/LNG/export decomposition.
5. Obtain owner-reported 18.12 performance if available; do not interpolate.
6. Reconcile 23.12 IMOEX close from official MOEX EOD data before using market close in a later performance study.

**Self-audit: INCOMPLETE, not PASS.** This report includes the full current Quant union, current holdings, daily reward, three-session compounding, proxy attribution, market context, alternatives and falsifiers. It does not claim that valuation, 20/60/252 shadow comparisons, full NAV risk or factor decomposition are complete.


---

# ACTIVE PM DECISION — signal date 2026-12-22 / decision date 2026-12-22

**Status:** HOLD. No allocation change. Decision date is **2026-12-22**, based on the Quant signal and owner-reported portfolio performance through **2026-12-22**. The decision was finalized at approximately **2026-12-23 00:05 (+05)**; this post-midnight wall-clock timestamp does not change the decision/session date. No 2026-12-23 market data, owner performance observation or Quant signal was used.

## Decision and working allocation

| Instrument | Weight | Action |
|---|---:|---|
| SBER | 3.5% | HOLD; re-run incumbent initiation/retention test |
| TATN | 2.5% | HOLD; no ADD |
| YDEX | 2.0% | HOLD pending explicit retention/REDUCE case; no ADD |
| SBMM | 92.0% | HOLD |
| Other spot / SBLB | 0.0% | No position |
| Futures / derivatives | 0.0% | No exposure, no approval |
| **Total** | **100.0%** | |

No BUY / ADD / REDUCE / SELL is authorized. The prior 16.12 owner-confirmed allocation remains factual portfolio state, not an optimality anchor. This HOLD is a no-trade decision under incomplete valuation and portfolio-risk evidence; it is not a claim that every incumbent has passed a fresh initiation test or that current weights are optimal.

## Latest Quant snapshot: signal/data date 2026-12-22

Source: `docs/tools/rs_ru_stocks/latest.md`; generated 2026-12-22 17:48:54.662670 UTC. Overall, RS and Ridge HEALTHY; PIT TOP50 50/50 valid adjusted-close; 49 complete model candidates. Ridge version `ridge-b-h20-7c376013acc2`; 150,954 training rows; last matured label 2026-12-21.

| Ticker | RS rank | Ridge rank |
|---|---:|---:|
| SIBN | 1 | 6 |
| TATN | 2 | 1 |
| LKOH | 3 | 2 |
| CNRU | 4 | 7 |
| FLOT | 5 | — |
| DOMRF | 6 | 10 |
| POSI | 7 | — |
| HYDR | 8 | — |
| SBER | 9 | 3 |
| ROSN | 10 | 4 |
| NVTK | — | 5 |
| GAZP | — | 8 |
| MOEX | — | 9 |

Current union: 13 names above. YDEX remains outside the current union. **This 22.12 snapshot supersedes the 21.12 ranks used in the external Qwen audit.** In particular, SBER is RS #9 / Ridge #3, not #10/#10. The audit's proposed SBER reduction on the basis of #10/#10 is therefore stale and rejected as stated.

Historical OOS monitor is HEALTHY/COMPLETE, 2,434 paired dates, but latest OOS bar remains 2026-11-11 (41 calendar days old). Ridge absolute lift is negative over 63 and 126 observations and positive over 252; relative Ridge-minus-RS lift is positive across all three windows. Do not describe the monitor as fresh absolute-return validation.

## Latest owner-reported performance

| Date | Portfolio | SBMM | SBMX | Mandate Reward | Mix-relative |
|---|---:|---:|---:|---:|---:|
| 21.12 | -0.05% | +0.04% | -1.86% | -0.09 pp | +0.860 pp |
| 22.12 | +0.14% | +0.03% | +1.74% | -1.60 pp | -0.745 pp |

21–22.12 compounded returns: portfolio +0.089930%; SBMM +0.070012%; SBMX -0.152364%; cumulative two-day Reward +0.019918 pp. This is only a two-session matched observation, not a full-period performance conclusion. Owner-reported return for 18.12 is still missing; do not interpolate or invent it.

## Proxy attribution required by Governance §4

Assumptions: constant equity NAV weight (w=8\%) on both dates; reserve sleeve is proxied by SBMM; no other sleeve, leverage or external-flow effect. Equity-sleeve return is inferred from portfolio return, not observed independently.

| Metric | 21.12 | 22.12 |
|---|---:|---:|
| Implied equity-sleeve return | -1.085% | +1.405% |
| Exposure contribution | +0.798 pp | -0.718 pp |
| Selection contribution | +0.062 pp | -0.027 pp |
| Residual | 0.000 pp* | 0.000 pp* |
| Exposure share of mix-relative result | 92.8% | 96.4% |
| Selection share of mix-relative result | 7.2% | 3.6% |

\*Residual is zero by construction because equity return is solved from portfolio return under the SBMM reserve proxy. It is not independent validation. The 92.8%/96.4% figures refer to the **mix-relative result**, not to mandate Reward or a multi-period skill estimate. This proxy shows that the observed two-day benchmark-relative movement was dominated by the 8%/92% exposure split; it does not establish selection skill.

## Mandate attainability diagnostic

For a two-sleeve portfolio with equity weight (w), cash proxy return (R_C), equity return (R_E), and hurdle (H=\max(R_M,R_C)):

`Reward = (1-w)(R_C-R_M)+w(R_E-R_M)`.

At (w=8\%):
- On 21.12, hurdle was SBMM +0.04%; implied equity return needed for non-negative Reward was +0.04%. Actual implied equity proxy was -1.085%.
- On 22.12, hurdle was SBMX +1.74%; implied equity return needed for non-negative Reward was **+21.405%**. If the equity sleeve merely matched SBMX (+1.74%), daily Reward would still be approximately **-1.573 pp**.

This is a structural hurdle/exposure tension, not mathematical impossibility: sufficiently strong equity-sleeve outperformance can still clear the hurdle. With only 8% equity, however, an up-day hurdle dominated by SBMX requires exceptionally large sleeve alpha. The owner must explicitly decide whether to accept this up-day lag as the cost of defensive exposure, change exposure, or separately revisit the mandate. PM must not silently change the hurdle or increase risk merely to chase it.

## Macro / market context

The 18.12 CBR decision kept the key rate at 14%, but the official statement described elevated underlying inflation (5–7% annualised), stronger recent price pressure and increased pro-inflationary risks; the Bank explicitly retained the possibility of a rate increase if disinflation does not resume. Local regime remains **негативное**; short horizon **негативное**; long horizon **умеренно негативное → нейтральное** conditional on sustained disinflation.

MOEX 22.12 full-session close in the Investing.com IMOEX series was 2,138.99 (+0.53%), following 2,127.74 (-2.22%) on 21.12. This is a modest rebound after a sharp fall, not a confirmed regime reversal ([22.12 history](https://ca.investing.com/indices/mcx-historical-data)). Reuters' 22.12 global wrap reported US declines (Nasdaq -1.6%, S&P 500 -0.8%, Dow -0.3%) while oil rose on geopolitical supply concerns; European equities were firmer in the same session ([Reuters](https://www.reuters.com/world/china/global-markets-global-markets-2026-12-22/); [CaixaBank daily report](https://www.caixabankresearch.com/es/publicaciones/financial-markets-daily-report/22-diciembre-2026)). Global regime is therefore **умеренно негативное**, short horizon **умеренно негативное**, long horizon **нейтральное** pending clearer evidence. Do not use the unsupported 22.12 upgrade to neutral from the previous report.

## Qwen external audit — disposition

**Accepted as process corrections:**
1. Mandatory proxy attribution when actual sleeve data are absent but a clearly labelled proxy is permissible.
2. Mandatory mandate-attainability analysis at 20/60/252 sessions and a daily algebraic diagnostic when relevant.
3. Mandatory de-anchoring/“would initiate today from cash?” review for every incumbent, alongside an explicit retention rationale.
4. Valuation collection is a PM responsibility. Missing valuation cannot become a permanent veto caused by PM non-performance; where unavailable, record attempts and the decision limitation.
5. Sector labels are not evidence of measured concentration. Factor overlap must be tested; absent covariance/factor data, describe it as a hypothesis, not a rejection reason.
6. Self-audit PASS requires visible report sections for alternatives, counterfactuals, invalidation/falsifiers and open tasks.
7. Correct stale intraday market references with the full-session close when that close was available at decision time; preserve observation and decision timestamps.

**Rejected / not adopted:**
1. Qwen's SBER #10/#10 rationale is stale relative to the 22.12 Quant snapshot (#9/#3); its proposed SBER reduction is not supported by that premise.
2. The proposed LKOH 1.5% initiation is internally inconsistent: Qwen itself notes missing valuation, then overrides that missing evidence with a discretionary “evidence-limited” size. No fresh comparable valuation or portfolio factor test is supplied.
3. YDEX reduction to 0.5% is not adopted as a precise weight: absence from the selector and negative short-horizon assessment justify no ADD and mandatory retention review, but do not determine 0.5% as an optimal residual weight. No explicit valuation, tax, transition-cost or full exit/retention comparison supports that exact size.
4. The claim that the mandate is impossible at 8% equity is too strong. It is structurally difficult on strong SBMX days, not impossible under sufficiently large selection outperformance.
5. The proposed 7% equity allocation is not adopted. A lower aggregate equity weight does not by itself prove a better portfolio, and the proposed rotation lacks a consistent valuation and measured factor-risk basis.

## Portfolio decision rationale and limits

- No new name clears a complete current valuation + marginal-return + whole-portfolio risk review. This remains a real PM work gap, not an external impossibility and not a permanent excuse.
- SBER is not at the bottom of both current selectors; the prior rationale was stale. Reassess its 3.5% holding under the common incumbent test.
- YDEX is outside the current union and has adverse short-horizon execution/guidance evidence; it is not eligible for ADD. Its existing 2% must be explicitly tested for retention versus REDUCE, rather than automatically protected.
- TATN has strong current dual-rank evidence but still needs valuation and marginal portfolio contribution before ADD.
- LKOH is the strongest unheld dual-rank candidate (RS #3 / Ridge #2), but rank alone and an unverified “net cash” narrative do not justify opening 1.5%.
- SIBN, TATN, LKOH and ROSN must not be grouped into a measured “energy concentration” without actual factor/covariance evidence. Factor overlap remains a hypothesis to test, not a sector-label veto.
- **Risk hierarchy binding status:** Empirical risk is unavailable without complete NAV/flows/fees; Scenario risk is not certified without current covariance/stress inputs; Tail bound says total loss of the 8% equity sleeve is approximately -8% NAV before gaps/liquidity. None of these currently provides a certified binding MDD constraint. The -16.5% modeled-MDD working point remains a qualitative PM budget, not the quantified cause of HOLD.
- Futures Psycho H-FP-004 remains KILLED / NO_SIGNAL; no derivatives exposure or approval.

**Self-audit status:** previous 22.12 report was incomplete and must not be marked PASS. This addendum closes the proxy-attribution, attainability, current-quant freshness, global-regime evidence, factor-label and risk-binding-status corrections. Full 20/60/252 matched shadow comparisons, public valuation matrix, incumbent counterfactuals and NVTK factor work remain open; they are not claimed complete.



---


## Latest full PM cycle — signal date 2026-12-21 / decision 2026-12-22

**Decision timestamp:** 2026-12-22 00:39 (+05). **Market/data signal date:** 2026-12-21. This section is the active PM state and supersedes the older 2026-12-17 verbal market/ticker assessment below. It does not alter Portfolio Agent version or governance.

### 1. Input, provenance and cutoff

- Owner-reported 2026-12-21 daily returns, same reported interval: portfolio -0.05%; SBMM +0.04%; SBMX -1.86%.
- RS/Ridge Quant Tool: signal/data date 2026-12-21; generated 2026-12-21 18:48:51.661443 UTC; overall/RS/Ridge HEALTHY; PIT TOP50 50/50 valid adjusted-close; 49 complete model candidates.
- Ridge: `ridge-b-h20-65c5dea17ca0`; 150,905 training rows; train period 2005-12-21 to 2026-11-30; last matured label 2026-12-20; alpha 1000; 10 features.
- Historical OOS monitor HEALTHY/COMPLETE, 2,434 paired dates; latest historical OOS bar 2026-11-11 (40 calendar days old). This is historical selector evidence, not fresh absolute-return validation. `final_lockbox` was previously inspected and is not an untouched independent confirmation.
- Futures Psycho corrected H-FP-001 results generated 2026-12-21 19:33:54 UTC; frozen 57-stock-underlying universe generated 19:14:58 UTC, current MOEX ISS FORTS listing intersected with observed stock panel. The underlying result is spot-proxy research, not FORTS futures PnL.
- Owner-confirmed portfolio snapshot in Futures Psycho state: unchanged from 2026-12-16 as of 2026-12-21: SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%; no new futures. This is the current working state unless the owner reports a later change.
- Separate working Global Macro refresh script is committed, but its state record says the end-to-end refresh and full unit suite have not been run against the owner's local databases. Generated working SQL/Parquet/metadata outputs are not present in the repository. Do not mark that pipeline runtime-verified. This does not invalidate the fresh RS/Ridge signal snapshot dated 21.12, but limits claims about the separate working Global Macro panel.

### 2. Daily reflection and Reward

- Mandate hurdle = max(SBMM, SBMX) = +0.04%.
- Exact daily Reward = -0.05% - 0.04% = **-0.09 percentage points**.
- Portfolio relative to SBMX = **+1.81 pp**.
- Fixed 50/50 attribution mix = (-1.86% + 0.04%) / 2 = -0.91%; portfolio relative to mix = **+0.86 pp**.
- Interpretation: strong downside protection versus the equity benchmark, but missed the stricter mandate hurdle because SBMM was positive. This is a one-day result, not selection attribution. No sleeve attribution without actual holdings/returns/transactions/flows/costs.
- Owner-reported exact Reward observations: 14.12 -0.78 pp; 15.12 -0.03 pp; 16.12 -0.36 pp; 17.12 -0.07 pp; 21.12 -0.09 pp. These are five observations, not a continuous complete series. Do not sum daily gaps or label the sum cumulative return; cumulative return requires matched compounded total-return series.

### 3. Market context — post-CBR decision

- On 2026-12-18 the CBR kept the key rate at 14%, but the information content was materially hawkish: current price pressure strengthened; seasonally adjusted price growth in Oct-Nov averaged 9.2% annualized versus 8.0% in Q3; core inflation measure 8.8% versus 6.3%; annual inflation was estimated at 7.8% as of 14 December; underlying inflation assessed at 5-7%. The CBR stated that pro-inflationary risks increased and dominate medium-term risks and that it will assess the need for a rate increase at upcoming meetings. A February cut is not the base case.
- Market repricing continued on 21.12: the MOEX index moved below 2,150 intraday, with contemporaneous reporting around -1.3% at 11:40 Moscow time. On 18.12 the RGBI fell 0.67% to 108.40. The bond and equity reaction is consistent with higher-for-longer / renewed-hike risk, not merely an unchanged-rate outcome.
- Brent remained elevated around $90 on 18.12 amid supply/geopolitical premium. This supports energy cash flows in the short run but is event-sensitive and does not neutralize domestic discount-rate, tax, sanctions, capex and export risks.
- **Russia/local market:** current state **негативное**; short horizon **негативное**; long horizon **умеренно негативное → нейтральное** only after sustained disinflation and a credible return to easing.
- **Global market:** current state **нейтральное**; short horizon **нейтральное → умеренно негативное** under high global yields and geopolitical/energy risk; long horizon **нейтральное**. Global regime evidence is less decisive than the local CBR shock.

### 4. Quant input audit — complete current union

Current RS 240/60 and Ridge B/H20 outputs are both HEALTHY. The current union is 13 names; it is not the previous 15-name union. RS ranks and Ridge ranks are relative ordering evidence, not absolute-return forecasts, probabilities or weights.

| Ticker | RS rank | Ridge rank | Current state | Short horizon | Long horizon |
|---|---:|---:|---|---|---|
| SIBN | 1 | 4 | нейтральное | умеренно позитивное | нейтральное |
| TATN | 2 | 1 | умеренно позитивное | умеренно позитивное | нейтральное → умеренно позитивное |
| LKOH | 3 | 2 | нейтральное | умеренно позитивное | нейтральное |
| CNRU | 4 | 6 | нейтральное | умеренно негативное | нейтральное |
| FLOT | 5 | 8 | умеренно позитивное | умеренно позитивное | нейтральное → умеренно позитивное |
| POSI | 6 | — | нейтральное | умеренно негативное | умеренно позитивное |
| DOMRF | 7 | — | умеренно негативное | негативное | нейтральное |
| HEAD | 8 | — | нейтральное | умеренно негативное | нейтральное |
| ROSN | 9 | 3 | нейтральное | умеренно позитивное | нейтральное |
| SBER | 10 | 10 | умеренно позитивное | нейтральное → умеренно негативное | умеренно позитивное |
| NVTK | — | 5 | нейтральное | нейтральное → умеренно позитивное | умеренно позитивное |
| GAZP | — | 7 | нейтральное | умеренно негативное | нейтральное |
| MOEX | — | 9 | нейтральное | умеренно негативное | нейтральное |

Existing YDEX holding is outside the current RS/Ridge TOP10 union. This blocks a new ADD under the quant-only gate but does not force an automatic exit. Its separate PM state remains: current moderately positive; short horizon moderately negative under higher-for-longer rates and infrastructure/capex uncertainty; long horizon moderately positive conditional on execution and normalized infrastructure risk.

### 5. Research evidence and nonlinear compilation

- H6 shared-market-state M1 reports: 80/80 available joint tests; 0/80 Holm rejections across the fixed family of 140. Local profile stability gates passed 70/200 cells, but these are diagnostics, not confirmatory inference or a branch survival verdict. M2/M3 are not implemented in this M1 stage. Do not treat this as a validated market-state alpha signal or use it to authorize allocation.
- H-FP-001 corrected Futures Psycho result: Rank IC is positive and Holm-significant for H2-H5, but TOP3 excess over equal-weight universe has a negative one-sided 95% bootstrap lower bound at every horizon even at zero costs. At 20 bp round trip, excess is negative for H1-H3/H5 and effectively flat for H4; higher costs worsen results. Decision: **NO TRADES**. This is spot-proxy research, not a FORTS futures backtest or live signal. No derivative recommendation is available for Portfolio PM approval.
- **SBER:** HOLD. 9M26 IFRS net profit +17%, ROE 24%; capital adequacy H20.0 fell to 13.7% after dividend payout. Strong profitability, but higher-for-longer rates, credit-cycle and capital constraints argue against ADD without valuation proof.
- **TATN:** HOLD. RS #2/Ridge #1; 9M26 RAS revenue +28%, net profit nearly 2.9x, but RAS is not a full IFRS valuation case. Oil supports near-term cash generation; tax/fiscal, oil-price and local-regime risks remain. Existing 2.5% is not increased.
- **YDEX:** HOLD, no ADD. It left the current quant union. 9M26 revenue +16%, adjusted EBITDA +30%, adjusted net profit +46%, but Q3 growth slowed and the company withdrew its FY26 revenue/EBITDA guidance after data-centre attacks. High-rate/capex/infrastructure uncertainty and missing fresh valuation prevent adding; absence from the selector does not force sale.
- **SIBN:** watch/no ADD. RS #1/Ridge #4; Gazprom Neft 9M26 EBITDA +60%, but net debt rose to RUB 1.283tn (+36.8% y/y). Oil-factor overlap with TATN is a portfolio risk hypothesis to test, not a sector-label certainty. No valuation proof or diversification evidence justifies a new position.
- **LKOH:** no ADD. RS #3/Ridge #2, strong relative signal; current public RAS result is not a substitute for consolidated valuation. Sanctions, foreign-asset, fiscal and oil-factor risks remain; valuation evidence is insufficient.
- **ROSN:** no ADD. RS #9/Ridge #3; 9M26 EBITDA +38%, net profit +70.8%, adjusted FCF +24%, but capex +14% and net debt/EBITDA 1.5x. Strong operating evidence does not remove oil-factor concentration, sanctions and capex risk.
- **FLOT:** watch/no ADD. RS #5/Ridge #8; 9M26 revenue +67%, EBITDA +114%, adjusted profit RUB 30.8bn, net debt/EBITDA 0.7x. Stronger business evidence, but tanker rates, sanctions, fleet/insurance and geopolitical route risks are material; no current valuation or executable diversification analysis.
- **CNRU / DOMRF:** no ADD. Both remain rate-sensitive housing/credit exposures; CBR repricing is a near-term headwind even where company-level earnings growth is positive.
- **POSI / HEAD:** no ADD. POSI's 9M26 revenue +48% and shipments +54% are encouraging, but the company still reported an IFRS loss and needs Q4 conversion/plan execution; high rates weigh on growth valuations. HEAD remains exposed to cooling hiring demand.
- **NVTK:** no ADD. Keep its factor classification as gas/LNG/export-energy, not oil producer. Ridge #5 is relative eligibility only; sanctions, LNG infrastructure, shipping and export constraints remain unresolved.
- **GAZP:** no ADD. Ridge #7; 9M26 EBITDA +34% but net profit roughly flat/down 1%, with net debt/EBITDA around 1.76x. Export, capex, debt and policy risks persist.
- **MOEX:** no ADD. Ridge #9; market activity/turnover weakness and lower equity-market participation weigh on transaction-sensitive revenues; rate income is a counterfactor, not a complete thesis.
- No new valuation multiples/intrinsic-value ranges were available for the full 13-name union. Quant eligibility plus operating growth is not enough for BUY/ADD. No candidate passed the complete marginal-return, valuation and portfolio-risk compilation.

### 6. Risk budget

- Dynamic modeled-MDD target moved from the prior -18% working point to **-16.5%** as a PM judgment: local regime has become more adverse after the CBR's explicit hike option and the continued equity/bond repricing, but this is not an absolute-collapse regime. This is a risk-budget objective, not measured MDD, a guaranteed loss cap or a mechanically optimized value.
- Empirical portfolio MDD remains unverified without a complete NAV/flows/fees ledger. No certified current covariance/stress matrix is available; scenario risk therefore remains qualified, not fully quantified.
- Current equity sleeve is 8% NAV. A total wipeout of this sleeve is a simple approximately -8% NAV tail bound before gaps, liquidity and residual effects; it is not comparable to the -16.5% modeled-MDD objective and must not be used to calculate “risk budget utilization.”
- Current futures/derivatives exposure remains 0%; no approved futures recommendation exists. SBMM reserve is not risk-free, but no evidence justifies reallocating it into equities today.

### 7. Allocation decision — HOLD

No BUY / ADD / REDUCE / SELL. No derivatives approval. Maintain the owner-confirmed allocation:

| Instrument | Weight |
|---|---:|
| SBER | 3.5% |
| TATN | 2.5% |
| YDEX | 2.0% |
| SBMM | 92.0% |
| Other spot equities / SBLB | 0.0% |
| Futures / derivatives | 0.0% |
| **Total** | **100.0%** |

Reason: the hawkish CBR repricing strengthens the case for preserving risk capacity; the 8% equity sleeve already provides limited participation, and no new candidate has cleared the full valuation/factor/risk test. The changed quant union updates the eligible universe but does not compel turnover. YDEX's exit from the selector blocks ADD, not automatic liquidation. Futures Psycho has no supported strategy or trade proposal.

### 8. Self-audit

- Full current quant union reviewed: 13/13.
- Existing holdings reviewed, including YDEX outside the current union.
- Exact owner-reported Reward and fixed 50/50 mix-relative arithmetic checked.
- CBR event incorporated; local market/bond reaction incorporated.
- H6 M1 and Futures Psycho results interpreted within their documented boundaries.
- No Research Agent or Quant Tool code/design changed.
- No unsupported valuation, covariance, empirical MDD, futures margin or execution data invented.
- Allocation weights sum to 100%; no trades authorized.


# Owner-approved working state — 2026-12-16 (authoritative)

Владелец подтвердил: allocation первого полного PM-цикла принята, все доли исполнены в портфеле. Это теперь действующее owner-accepted рабочее состояние, а не proposal.

| Инструмент | Исполненный рабочий вес |
|---|---:|
| SBER | 3.5% |
| TATN | 2.5% |
| YDEX | 2.0% |
| SBMM | 92.0% |
| Прочие cash equities / SBLB | 0.0% |
| Новые futures positions | 0.0% |
| **Итого** | **100.0%** |

- Рабочие веса приняты как исполненные по прямому подтверждению владельца; отдельная брокерская сверка не требуется.
- **Owner correction (2026-12-16): SIBN futures давно закрыт.** Не учитывать его как текущую экспозицию, не запрашивать notional/margin и не переносить старое предположение об открытой позиции в следующие циклы. Это не отменяет оценки SIBN как cash-equity кандидата и его нефтяной факторной нагрузки.
- С 2026-12-17 разрешён быстрый Daily Run: (1) свежий quant snapshot и проверка изменений сигналов/здоровья; (2) существенный информационный фон; (3) текущий состав портфеля и отклонения от owner-accepted весов.
- Если существенных изменений нет, зафиксировать краткий контроль без полного цикла и без изменения весов. При существенном изменении, особенно quant output, запустить полный PM cycle по DAILY_PM_OPERATING_PROTOCOL.
- Не считать proposal pending approval. Не возвращаться к прежним весам и не использовать их как anchor.

---

# Актуальное состояние портфельного мандата

### Словесная оценка состояния — актуальный срез 2026-12-17

Числовые PM Grade/Sure из прежних циклов выведены из активного использования: это были субъективные оценки без статистической калибровки. Исторические значения не переводятся механически в слова и не переписываются задним числом. Текущая оценка ниже сформирована заново по фактическим основаниям.

Словарь: крайне негативное / негативное / умеренно негативное / нейтральное / умеренно позитивное / позитивное / крайне позитивное. Короткий горизонт — 1–4 недели; длинный — 3–6 месяцев. Оценка описывает состояние/инвестиционную среду, а не вероятность доходности и не команду на сделку.

**Рынки и режимы**

| Объект | Текущее состояние | Ожидание, короткий горизонт | Ожидание, длинный горизонт |
|---|---|---|---|
| Россия / локальный рынок | негативное | негативное, высокая чувствительность к решению ЦБ и инфляционным данным | умеренно негативное → нейтральное только при устойчивом снижении инфляции и ставок |
| Глобальный рынок | умеренно негативное | умеренно негативное, повышенная волатильность из-за энергетического/геополитического шока | нейтральное, с потенциалом улучшения при нормализации поставок и сохранении роста |

**Тикеры актуального quant union (15/15)**

| Тикер | Текущее состояние | Ожидание, короткий горизонт | Ожидание, длинный горизонт |
|---|---|---|---|
| SIBN | нейтральное | умеренно позитивное | нейтральное |
| FESH | нейтральное | нейтральное | нейтральное |
| TATN | умеренно позитивное | умеренно позитивное | нейтральное → умеренно позитивное |
| CNRU | нейтральное | умеренно негативное | нейтральное |
| FLOT | нейтральное | нейтральное → умеренно позитивное | нейтральное |
| DOMRF | умеренно негативное | негативное | нейтральное |
| POSI | нейтральное | умеренно негативное | умеренно позитивное |
| LKOH | нейтральное | умеренно позитивное | нейтральное |
| HEAD | нейтральное | умеренно негативное | нейтральное |
| SBER | умеренно позитивное | нейтральное → умеренно негативное | умеренно позитивное |
| YDEX | умеренно позитивное | нейтральное | умеренно позитивное |
| ROSN | нейтральное | умеренно позитивное | нейтральное |
| MOEX | нейтральное | умеренно негативное | нейтральное |
| NVTK | нейтральное | умеренно позитивное | умеренно позитивное |
| PHOR | умеренно негативное | негативное | нейтральное → умеренно негативное |

Словесные оценки являются PM-суждениями, а не выводом из quant rank. Quant rank описывает относительное положение в срезе и не доказывает абсолютный рост. Для SIBN/PHOR и части кандидатов valuation и полный актуальный фундаментальный срез отсутствуют; долгосрочные ожидания ограничены. Не трактовать таблицу как рейтинг ожидаемой доходности. Сравнивать следующие текущие состояния с этим датированным срезом, прогнозы проверять по maturity. Allocation и прочие правила не меняются.


Последняя компиляция: 2026-12-17 после полного PM-цикла, вызванного существенным обновлением quant output. Quant signal/data date: 2026-12-17. Первый полный цикл 16.12 остаётся историческим baseline; актуальный снимок и решение 17.12 имеют приоритет. Это рабочее состояние, не неизменяемая история. Перед каждым новым решением проверять свежесть данных.

**Правило чтения состояния:** актуальные owner-accepted веса, последний доступный quant snapshot, последняя датированная оценка режима и раздел Governance update задают рабочее состояние. Остальные датированные decision/review sections ниже — исторические записи. Разделы с пометками rejected/withdrawn/proposed не являются активными рекомендациями. При конфликте исторической записи с последним явно owner-accepted состоянием приоритет у последнего owner-accepted состояния.


## Первый полный автономный PM-цикл по новой методологии — 2026-12-16

Это первичная baseline-сборка по обновлённому governance, перенесённая владельцем с 17 на 16 декабря. С 17.12 начинается быстрый Daily Run. Старые веса не использовались как target/prior; последнее известное рабочее состояние использовано только для оценки перехода.

### 1. Input / data-quality gate
- Quant snapshot: signal/data date 2026-12-16; generated 17:44:07 UTC; HEALTHY.
- PIT TOP50: 50/50 valid adjusted-close; 49 complete model candidates.
- RS 240/60 и Ridge Target B/H20: HEALTHY.
- Historical OOS monitor reports HEALTHY/COMPLETE, 2,434 paired dates; latest historical OOS bar 2026-11-11 (35 calendar days old). This is historical selector evidence, not fresh confirmation of today's absolute return.
- Current quant union: 14 names. Full coverage completed below.
- Input limitation: no fresh valuation multiples/price targets for all 14, no current NAV/cash-flow/transaction ledger, no certified current futures gross notional or margin.

### 2. Daily reflection / reward
Owner-reported 2026-12-16: portfolio +0.13%, SBMM +0.03%, SBMX +0.49%.
- Mandate Reward = +0.13% − max(+0.03%, +0.49%) = −0.36 pp.
- Fixed 50/50 benchmark mix = +0.26%; portfolio relative to mix = −0.13 pp.
- No valid selection/exposure attribution without exact NAV weights, sleeve returns, transactions, flows and costs.
Single-day observation only. Do not change risk because of one daily result.

### 3. Cumulative reflection
- 2026-12-14: portfolio +0.03%, SBMM +0.04%, SBMX +0.81%; Reward −0.78 pp.
- 2026-12-15: portfolio 0.00%, SBMM +0.03%, SBMX −0.07%; Reward −0.03 pp.
- 2026-12-16: Reward −0.36 pp.
Three consecutive observations lag the mandate hurdle. This is a participation/benchmark-lag diagnostic, not proof of poor selection or a reason to increase equity risk. Keep tracking on matched intervals and total-return basis.

### 4. Reasoning corrections
- Correct calendar: 15.12 yesterday; 16.12 first full portfolio rebuild; 17.12 first lightweight daily run.
- Previous allocation 5% SBER / 5% TATN / 2.5% YDEX / 87.5% SBMM is not a target, prior or starting vector. It is only the last known working holdings snapshot for transition analysis.
- RS/Ridge overlap, rank-sum and equal-weight baskets are not selection rules.
- No changes to Research Agent or Quant Tool code.

### 5. Market context
As of 16.12:
- Россия: текущее состояние негативное; короткий горизонт негативный с риском кратких отскоков; длинный горизонт умеренно негативное → нейтральное при устойчивом смягчении инфляции и ставок.
- Глобальный рынок: текущее состояние умеренно негативное; короткий горизонт умеренно негативное и хрупкое; длинный горизонт нейтральное → умеренно позитивное при сохранении роста и отсутствии нового шока.
Это словесные суждения PM, не статистически откалиброванные вероятности.
- CBR key rate 14%; October inflation 6.87%; December analyst survey median: 2026 CPI 7.4%, 2027 CPI 5.2%, 2026 GDP 0.7%, 2027 GDP 1.1%, average 2027 key rate 13.5%. Next CBR decision 18.12.
- MOEX fell 1.12% on 15.12 to a three-month low; breadth 158 decliners vs 85 advancers and RVI rose to 35.67. On 16.12 the index rebounded around 0.7% intraday; this is not regime confirmation.
- Brent settled near $83.17 on 15.12, a four-month low, then rebounded above $85 on 16.12 amid a US inventory draw and shipping incidents. Demand/supply concerns remain: IEA expectation of a 2027 surplus is a counterweight to the geopolitical premium.
- Local regime remains negative: high real financing costs, inflation above target, weak growth forecasts, oil demand/supply uncertainty and geopolitical/logistics risk. Global short-term conditions are also fragile.

### 6. Quant input audit
RS 240/60 TOP10:
1 FESH 2 TATN 3 SIBN 4 CNRU 5 DOMRF 6 FLOT 7 LKOH 8 POSI 9 HEAD 10 SBER.
Ridge Target B/H20 TOP10:
1 TATN 2 SBER 3 SIBN 4 YDEX 5 LKOH 6 POSI 7 NVTK 8 ROSN 9 MOEX 10 DOMRF.
Union (14): TATN, SIBN, FESH, CNRU, FLOT, DOMRF, LKOH, POSI, HEAD, SBER, ROSN, MOEX, YDEX, NVTK.
Ridge version ridge-b-h20-e57274e3848b; 150,660 training rows; train period 2005-12-21 to 2026-11-23; last matured label 2026-12-15; alpha 1000; 10 features.
RS and Ridge scores remain distinct ranks, not calibrated return forecasts.

### 7. Словесная оценка тикеров (14/14 quant union)

| Тикер | RS | Ridge | Текущее состояние | Короткий горизонт | Длинный горизонт | Основной конфликт / риск |
|---|---:|---:|---|---|---|---|
| TATN | 2 | 1 | нейтральное | умеренно негативное | умеренно позитивное | сильные quant-сигналы и FCF против нефти, налогов и локального режима |
| SBER | 10 | 2 | умеренно позитивное | нейтральное | умеренно позитивное | сильный бизнес и Ridge против кредитного цикла и капитала |
| YDEX | — | 4 | умеренно позитивное | нейтральное | позитивное | рост бизнеса против оценки, CAPEX и отсутствия RS |
| SIBN | 3 | 3 | нейтральное | негативное | нейтральное | сильный quant против долга и дублирования нефтяного фактора |
| CNRU | 4 | — | нейтральное | умеренно негативное | нейтральное | рост операционных показателей против высокой ставки и жилищного цикла |
| FLOT | 6 | — | нейтральное | умеренно негативное | нейтральное | рост ставок фрахта против санкций, флота и логистики |
| LKOH | 7 | 5 | нейтральное | умеренно негативное | нейтральное | денежная генерация против нефтяного/санкционного и зарубежного риска |
| POSI | 8 | 6 | нейтральное | умеренно негативное | умеренно позитивное | рост отгрузок и снижение долга против убытка, оценки и бюджетной цикличности |
| DOMRF | 5 | 10 | умеренно негативное | негативное | нейтральное | прибыль растёт, но ипотека и кредитный цикл чувствительны к ставкам |
| FESH | 1 | — | нейтральное | негативное | нейтральное | RS-лидерство не подтверждает устойчивую прибыльность |
| HEAD | 9 | — | нейтральное | умеренно негативное | нейтральное | маржинальность против охлаждения найма и спроса |
| NVTK | — | 7 | нейтральное | умеренно негативное | умеренно позитивное | ресурсная база против технологий, перевозок и санкций |
| ROSN | — | 8 | нейтральное | негативное | нейтральное | масштаб бизнеса против CAPEX, долга, санкций и фискального изъятия |
| MOEX | — | 9 | нейтральное | умеренно негативное | нейтральное | доходы от активности/ставок против снижения оборотов и рыночной активности |

### 8. Nonlinear compilation
- TATN: best quant evidence across both selectors, but commodity exposure and negative local regime argue against adding. Retain a smaller core.
- SBER: strong operating franchise and best current fundamental visibility; Ridge #2 offsets weaker RS #10. Retain as the largest equity weight, but reduce concentration and account for capital/credit-cycle pressure.
- YDEX: Ridge-only eligibility is valid; fundamentals are strong enough for a small retained growth sleeve, but no current valuation proof for adding.
- SIBN: high rank in both selectors does not override overlapping oil exposure and leverage. Futures position is closed per owner correction (2026-12-16); no current SIBN futures exposure is assumed. No new cash-equity or futures addition.
- FLOT, CNRU, POSI and LKOH are credible watchlist alternatives, not automatic purchases. Current valuation, downside sensitivity and portfolio marginal risk are not sufficiently established to displace cash.
- FESH's RS #1 is not enough: quant rank is not a business-quality score. No add.
- DOMRF, HEAD, NVTK, ROSN and MOEX remain eligible candidates but fail the current risk/valuation compilation for a new position.
- No BUY/ADD today. This is a deliberate abstention, not a mechanical refusal to act because of selector disagreement.

### 9. Risk budget
- Dynamic modeled-MDD target selected: −18.0%. Regime is materially adverse but not judged an absolute-negative tail state; therefore not the −15% endpoint. This is a PM risk-budget target, not a measured or certified portfolio MDD.
- Empirical layer: current complete portfolio NAV series and trade/fee ledger unavailable; no defensible empirical portfolio MDD estimate.
- Scenario layer: no certified current covariance/stress model or futures notional/margin snapshot. Treat sector common factors explicitly: oil complex (TATN/SIBN/LKOH/ROSN/NVTK), domestic credit/property (SBER/DOMRF/CNRU), and transport/logistics (FESH/FLOT).
- Tail bound: a complete loss of the proposed 8% equity sleeve contributes −8% NAV before futures, fees, liquidity effects or other residual exposures. This does not certify the −18% target.
- SIBN futures position was closed long before 2026-12-16, per owner correction. It is not a current exposure and requires no ongoing notional/margin monitoring. New futures risk = 0.

### 10. Fresh allocation proposal — not yet owner-approved
| Instrument | Target weight |
|---|---:|
| SBER | 3.5% |
| TATN | 2.5% |
| YDEX | 2.0% |
| SBMM | 92.0% |
| All other cash equities / SBLB | 0.0% |
| New futures risk | 0.0% |
| **Total** | **100.0%** |

This target was rebuilt from current evidence and the risk budget, not carried forward from the previous PM allocation. Relative to the last known working holdings snapshot (SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%), transition would be: SBER −1.5 pp, TATN −2.5 pp, YDEX −0.5 pp, SBMM +4.5 pp. The proposal is not implemented until owner approval. If actual holdings or open futures differ from the last known state, recalculate transition and total NAV risk before execution.

Trade-off: high reserve protects optionality and limits adverse-regime exposure, but will lag materially if the equity market rebounds. The mandate hurdle remains active; do not solve the benchmark lag by increasing risk without evidence.

### 11. Unknowns / invalidation
- Valuation multiples and intrinsic-value ranges are not refreshed for the full union; this blocks confident new purchases.
- Exact NAV weights, cash flows, fees and sleeve attribution are unavailable.
- SIBN futures are closed; no current SIBN futures notional/margin or execution details are relevant to the active portfolio state.
- Reconsider equity risk after the 18.12 CBR decision, a sustained improvement in inflation/rate expectations, oil stabilization and broad market breadth, not one session of rebound.
- Revisit candidate weights if quant ranks/status change materially, valuation becomes compelling, fundamentals deteriorate, or common-factor stress increases.


## Режим и риск — актуальный срез 2026-12-17

- Россия: текущее состояние негативное; короткий горизонт негативный; длинный горизонт умеренно негативное → нейтральное при подтверждённом замедлении инфляции и смягчении ставок.
- Глобальный режим: умеренно негативное состояние; короткий горизонт умеренно негативный и волатильный; длинный горизонт нейтральный при условии нормализации энергетических поставок.
- Ноябрьская инфляция РФ ускорилась до 7,29% г/г с 6,87% в октябре; месячный рост цен 0,81%. Заседание ЦБ 18.12.2026: консенсус 29 из 30 опрошенных экономистов — сохранение 14%, при этом часть аналитиков ожидает жёсткую риторику.
- Нефтяной шок поставок поддерживает экспортёров на коротком горизонте, но не отменяет риска слабого спроса и прогнозируемого профицита нефти в 2027 году.
- Динамический target моделируемой MDD сохраняется на −18% как рабочая точка materially adverse, но не абсолютного негативного режима. Это PM risk-budget judgment, не измеренная фактическая MDD и не гарантия просадки.
- Empirical layer: полноценный актуальный NAV/trade/fee ledger отсутствует. Scenario layer: нет подтверждённой свежей covariance/stress матрицы на текущие позиции. Tail bound: текущий equity sleeve 8% NAV; полный убыток этого sleeve дал бы около −8% NAV до дополнительных эффектов. Это не доказывает, что портфельная MDD ограничена этим уровнем.
- Фьючерсная экспозиция — 0%; SIBN futures закрыт давно и не учитывается как текущая позиция.

## Allocation status — owner-accepted and executed

Действующая allocation подтверждена владельцем как принятая и исполненная 2026-12-16:

| Инструмент | Рабочий вес |
|---|---:|
| SBER | 3.5% |
| TATN | 2.5% |
| YDEX | 2.0% |
| SBMM | 92.0% |
| Прочие cash equities / SBLB | 0.0% |
| Новые futures positions | 0.0% |
| **Total** | **100.0%** |

Эти веса являются текущим owner-accepted working state до следующего принятого решения. Старые веса SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5% не являются target/prior/anchor и сохраняются только как исторический снимок.

**Correction 2026-12-16:** SIBN futures давно закрыт. Это не текущая экспозиция; notional/margin мониторинг не требуется.

С 2026-12-17 действует быстрый Daily Run по трём блокам: quant refresh, существенный информационный фон, состав портфеля. При отсутствии существенных изменений фиксируется краткий контроль без полного цикла и изменения весов. При существенном триггере выполняется полный цикл по DAILY_PM_OPERATING_PROTOCOL.

Следующий исторический baseline и proposal-раздел выше/ниже сохраняют состояние на момент принятия решения; если их формулировки расходятся с этим owner-accepted state, приоритет имеет текущая allocation здесь и в верхнем authoritative status block.

## Последние количественные сигналы — 2026-12-17

RS/Ridge signal date **2026-12-17**, generated **2026-12-17T18:10:14.785122Z**, data through 2026-12-17. Overall status **HEALTHY**; PIT TOP50 50/50 valid adjusted-close; 49 complete model candidates.

**RS 240/60 TOP10:** 1 SIBN, 2 FESH, 3 TATN, 4 CNRU, 5 FLOT, 6 DOMRF, 7 POSI, 8 LKOH, 9 HEAD, 10 SBER.

**Ridge Target B/H20 TOP10:** 1 TATN, 2 SIBN, 3 LKOH, 4 SBER, 5 YDEX, 6 ROSN, 7 MOEX, 8 NVTK, 9 POSI, 10 PHOR.

**Union — 15 unique names:** SIBN, FESH, TATN, CNRU, FLOT, DOMRF, POSI, LKOH, HEAD, SBER, YDEX, ROSN, MOEX, NVTK, PHOR.

Ridge version **ridge-b-h20-a7325d150cda**; 150,709 training rows; training period 2005-12-21 — 2026-11-24; last matured label 2026-12-16; alpha 1000; 10 features. No look-ahead: only labels whose H20 endpoint is strictly earlier than signal date are eligible.

Historical OOS monitor: **HEALTHY / COMPLETE**, 2,434 paired dates; latest historical OOS bar 2026-11-11, 36 calendar days old. This is historical relative-selector evidence, not fresh absolute-return confirmation. Previously inspected final_lockbox is part of historical coverage and is not an untouched independent confirmation sample.

**Изменения к 2026-12-16:** SIBN rose from RS #3/Ridge #3 to RS #1/Ridge #2; FESH RS #1→#2; TATN RS #2→#3 while retaining Ridge #1; LKOH Ridge #5→#3; SBER Ridge #2→#4; YDEX Ridge #4→#5; PHOR entered Ridge TOP10 and union; DOMRF left Ridge TOP10 but remains RS TOP10. Union expanded 14→15.

RS/Ridge scores are distinct relative ranks, not calibrated return forecasts or position weights. Current HEALTHY status confirms technical signal generation only; it does not prove positive absolute returns or authorize a trade.

## Full PM cycle — 2026-12-17 (triggered by quant change)

### 1. Input / data-quality gate
- Latest committed RS/Ridge report: signal/data date 2026-12-17; generated 18:10:14 UTC; overall HEALTHY.
- PIT TOP50 50/50 valid adjusted-close; 49 complete candidates; RS and Ridge independently HEALTHY.
- Historical OOS: HEALTHY/COMPLETE, 2,434 paired dates; last historical bar 2026-11-11 (36 calendar days old). Do not call this fresh OOS confirmation.
- Current quant union expanded from 14 to 15 with PHOR; all 15 names reviewed.
- No fresh comprehensive valuation package or verified current portfolio NAV/transaction/fee ledger available. Public quote-derived P&L is proxy only.

### 2. Daily reflection & reward
Public quote snapshot for 17.12 suggests SBER approximately −0.19% (source discrepancy to another quote), TATN +1.47%, YDEX +0.11%, SBMM +0.03%. Applying working weights 3.5/2.5/2.0/92.0 gives a rough portfolio price-return proxy around +0.055% to +0.064%, before distributions, costs and exact cutoff reconciliation.
Most SBMX public quotes cluster around +0.14% to +0.18%, while one feed reports −0.18%; SBMM is +0.03%. Because of this source conflict, indicative mandate Reward spans roughly −0.08 to −0.13 pp under the majority quote set, but the official Reward remains unfinalized; fixed 50/50 SBMX/SBMM reference mix is around +0.09% to +0.11%, implying proxy underperformance around −0.03 to −0.05 pp. These are not certified actual NAV results. Keep the official daily Reward unfinalized until matched official closing/total-return series and the owner's actual portfolio return are reconciled.
The 14–16 Dec owner-reported Rewards remain −0.78, −0.03 and −0.36 pp respectively. The 17 Dec proxy is directionally another lagging session, not a verified fourth exact Reward observation. Do not aggregate daily proxy values as cumulative performance.

### 3. Cumulative reflection
- Four sessions cannot establish a stable portfolio-skill conclusion. Three exact owner-reported observations already lagged the mandate hurdle; the current fourth is only a market-price proxy.
- High cash reserve is doing what it was designed to do: reducing participation in equity moves. It also creates a structural risk of lagging SBMX during equity rebounds. This is the known trade-off, not by itself a reason to increase exposure.
- The daily performance gap must be assessed over matched total-return windows, not by chasing the latest benchmark.

### 4. Reasoning corrections
- Quant ranks are relative cross-sectional evidence, not absolute directional states. Do not mechanically promote SIBN to bullish because it became RS #1 and Ridge #2.
- PHOR's Ridge entry makes it quant-eligible for compilation, not automatically investable.
- The fresh quant change is material, so the full cycle is triggered. This does not imply a mandatory allocation change.

### 5. Market context
- Russia remains **negative**; short horizon **negative**; long horizon **moderately negative → neutral** only if inflation and rates sustainably improve.
- Global regime remains **moderately negative**; short horizon **moderately negative/volatile**; long horizon **neutral** conditional on normalization of energy supply risks.
- Rosstat November CPI: 7.29% y/y versus 6.87% in October; monthly CPI +0.81%. Weekly inflation remained elevated in December. The 18 Dec CBR meeting consensus is overwhelmingly a 14% hold (29 of 30 economists in the Vedomosti poll), with some expectation of hawkish rhetoric.
- Brent rose above $88 intraday on 17 Dec after tanker attacks and supply-disruption fears. This supports near-term oil pricing but is a geopolitical risk premium, not a clean demand-led growth signal. Weak demand and expected 2027 supply surplus remain counterarguments.
- Local index data providers show inconsistent 17 Dec session values/cutoffs; no precise MOEX close/breadth conclusion is recorded from those conflicting feeds.

### 6. Quant input audit
RS 240/60: SIBN #1, FESH #2, TATN #3, CNRU #4, FLOT #5, DOMRF #6, POSI #7, LKOH #8, HEAD #9, SBER #10.
Ridge H20: TATN #1, SIBN #2, LKOH #3, SBER #4, YDEX #5, ROSN #6, MOEX #7, NVTK #8, POSI #9, PHOR #10.
Union 15: SIBN, FESH, TATN, CNRU, FLOT, DOMRF, POSI, LKOH, HEAD, SBER, YDEX, ROSN, MOEX, NVTK, PHOR.
Current source health is HEALTHY. Ridge model a7325d150cda, 150,709 training rows, last matured endpoint 16 Dec. Historical OOS is COMPLETE but latest bar is 36 days old.

### 7. Per-ticker verbal assessment
See the active 15-name table above. The main changes from the previous snapshot are SIBN stronger relative rank; TATN still Ridge #1; LKOH and SBER strengthened in Ridge; PHOR is a new Ridge-only candidate. These ranks do not mechanically change absolute verbal states.

### 8. Nonlinear compilation
- **SBER:** keep. Current holding; business profitability remains strong (10M26 net profit +17.6% y/y, ROE 22.9%, cost of risk 1.4%), but high rates, capital consumption and credit-cycle risks argue against adding without valuation evidence.
- **TATN:** keep. Both selectors remain strong; short-term oil shock helps, but oil-factor concentration, tax/regulatory risk and weak local regime prevent automatic ADD.
- **YDEX:** keep. Ridge #5 supports eligibility; 9M26 revenue +16%, adjusted EBITDA +30%, adjusted net profit +46%. However, forecast visibility was affected by data-centre attacks and capex remains material; no valuation proof for ADD.
- **SIBN:** watch, no BUY/ADD. RS #1 and Ridge #2 are a strong relative signal, and near-term oil pricing helps. But 9M EBITDA growth was materially tax-driven; construction repayments left only RUB 63bn cash after construction financing, with debt/FX/financing risks. No fresh valuation and adding would increase oil-factor concentration.
- **PHOR:** watch, no BUY/ADD. Ridge-only #10 is a valid quant gate input, but 9M net debt rose to RUB 359bn (2.61x EBITDA), operating cash flow fell, and fertilizer pricing/margins remain uncertain. World Bank outlook expects fertilizer price index decline in 2027; shipping constraints create upside risk but not a sufficient investment thesis.
- **LKOH / ROSN / NVTK:** oil price support improves short-term context, but common oil exposure and unresolved sanctions/capex/tax/valuation risks mean no new position.
- **FESH / FLOT:** strong or improved RS rank and possible logistics/freight sensitivity are worth monitoring; no verified evidence yet that the move translates into durable earnings and attractive valuation.
- **CNRU / DOMRF:** high-rate and housing-credit exposure remains a short-term headwind.
- **POSI / HEAD / MOEX:** no new evidence sufficient to overcome current demand, valuation, execution or market-activity risks.
- No BUY/ADD. The new names do not yet displace the current holdings or cash reserve after nonlinear compilation.

### 9. Risk budget
- Market regime remains materially adverse, not absolute-negative tail: maintain modeled-MDD target at −18% as a working PM risk-budget point. This is not a measured MDD or guarantee.
- Empirical portfolio MDD cannot be independently calculated without a complete NAV series and transaction/fee/flow ledger.
- Scenario layer remains limited by absence of a certified current covariance/stress matrix. Common-factor concentration is chiefly oil/commodity exposure across TATN, SIBN, LKOH, ROSN and NVTK; current portfolio holds only TATN among them.
- Current equity sleeve remains 8% NAV; complete loss of the sleeve contributes approximately −8% NAV before liquidity, gap, cost and other residual effects. This is a simple tail bound, not a portfolio MDD estimate.
- No futures positions; SIBN futures remains closed.

### 10. Allocation
**Maintain owner-approved working allocation unchanged:**
- SBER 3.5%
- TATN 2.5%
- YDEX 2.0%
- SBMM 92.0%
- Other equities / SBLB 0%
- Futures 0%

No BUY/ADD/REDUCE/SELL today. The quant update changes candidate ordering and adds PHOR to the union, but does not yet provide enough incremental evidence to justify a capital change. Do not raise equity risk to chase the benchmark.

### 11. Unknowns / checkpoints
- Obtain matched official 17 Dec total-return or adjusted-price closes for SBER, TATN, YDEX, SBMM and SBMX to finalize daily Reward.
- Refresh valuation and latest issuer disclosures for the full union before considering new positions.
- Watch 18 Dec CBR decision and guidance; a hold at 14% is consensus, not a fact until announced.
- Monitor whether tanker disruptions persist and whether Brent's rise is sustained or fades as alternative routes/supply respond.
- Reassess oil-factor exposure and PHOR debt/cash conversion on next material fundamental or price change.
- No current SIBN futures exposure; no broker reconciliation required absent owner-reported deviation.

### Self-audit
- Full current quant union covered: PASS (15/15).
- Current-signal health and historical OOS freshness separated: PASS.
- Verbal state format used; no numeric Grade/Sure: PASS.
- BUY/ADD gate respected: PASS.
- Allocation totals 100%: PASS.
- No prior allocation anchoring or stale SIBN futures exposure: PASS.
- Daily Reward and index close: PARTIAL / proxy only; not treated as verified actual NAV.
- Research Agent and Quant Tool code untouched.


## Архивный нарративный скоркард (неактивен)

Прежний скоркард использовал числовые категории −1/0/+1 и несколько временных окон. Он не был статистически калиброван и не является действующей шкалой. Не использовать его в новых решениях и не переводить старые значения в новый словарь. Для актуального состояния и ожиданий использовать только три поля из раздела «Словесная оценка состояния».

## Фундаментальные опорные тезисы

Последние исследовательские выводы, не вечные факты. Перед новым решением обновлять цифры и оценку.

- SBER: сильная банковская франшиза; 9М26 прибыль 1.5299 трлн руб. (+17%), ROE 24%, кредитный портфель +8%, H20 капитал 13.7% после дивидендов. Риски: кредитный цикл, качество корпоративных кредитов и запас капитала.
- T: выручка +26%, операционная чистая прибыль +35%, IFRS прибыль +15%, ROE 29.1%, CoR около 5%, кредитный портфель +28%. Высокая чувствительность к кредитному циклу и качеству активов.
- YDEX: выручка 1.17 трлн руб. (+16%), скорр. EBITDA 250 млрд (+30%), скорр. прибыль 128 млрд (+46%), ROIC 32%. Риски: нормализованный FCF не установлен, CAPEX/инфраструктура, разводнение, качество прогноза и оборотный капитал.
- TATN: 1П26 выручка 881.6 млрд (+16%), EBITDA 263 млрд, чистая прибыль 165 млрд, FCF 145.5 млрд, CAPEX 62.5 млрд, чистая денежная позиция 133.4 млрд. Нормализовать цены, налоги и переработку; локальные топливные ограничения.
- LKOH: 1П26 EBITDA 815.3 млрд, прибыль 430.9 млрд, FCF 550.9 млрд, чистая денежная позиция. Риски санкций, зарубежных активов, логистики; нормализованный netback/FCF и оценка не завершены.
- OZPH: 9М26 выручка +6%, sell-out +13%, EBITDA +19%, прибыль +52%, FCF 3.635 млрд, net debt/EBITDA 0.53x (0.83x с факторингом). Упаковки -4%, 74% долга плавающие ставки, оборотный капитал и сезонность.
- BAZA: OIBDA-маржа около 55%, выручка +29%, прибыль +28%; 9М26 FCF -380 млн руб., слабая конверсия прибыли в деньги и дебиторская задолженность.
- SIBN: сильный quant-сигнал, но не основной долгосрочный актив. 9М26 выручка 3.078 трлн, скорр. EBITDA 1.266 трлн, чистая прибыль 495 млрд; чистый долг 1.889 трлн, leverage 1.4x. Налоговая база и инфраструктурные риски требуют осторожности.

## Риск-методология

- В стресс-сценарии владельца 2022 трактуется как полное обесценение доли акций. Это консервативное сценарное допущение, не утверждение о фактическом обнулении внутренних акций.
- Пять выбранных стресс-эпизодов за 21 год (~23.8%) — частота выбранного набора, не калиброванная вероятность будущего кризиса.
- Историческая просадка 42.74% — только грубый линейный прокси. Она не учитывает беты, ковариацию, гэпы, ликвидность, фьючерсный номинал и маржу.
- Для сертификации лимита нужна модель фактических NAV-весов, ковариаций, сценариев, фьючерсов и обеспечения. Без данных соответствие лимиту не подтверждать.
- Всегда разделять целевые веса, фактические NAV-веса, futures gross/net notional, маржу, свободное и зарезервированное обеспечение.

## Неизвестные данные

На последнем подтверждённом наборе отсутствуют актуальный брокерский снимок, NAV, точные исполнения/цены/комиссии, внешние денежные потоки, подтверждённый статус текущих фьючерсов и маржа, позиционная атрибуция PnL и непрерывная согласованная серия портфеля/SBMM/SBMX. Эти пробелы ограничивают фактическую атрибуцию и проверку исполнения, но не отменяют правило: принятая allocation считается рабочим исполненным состоянием без брокерской сверки. Не заполнять неизвестные факты предположениями.


## Operating governance (2026-12-12)

- Владелец делегировал PM самостоятельное прохождение цикла и принятие аналитических решений в рамках мандата; роль владельца — архитектор процесса и контролёр качества reasoning.
- Не подстраивать выводы под удовлетворённость пользователя. Praise/disapproval не являются reward labels и не свидетельствуют о качестве инвестиционного решения.
- Учитывать feedback только как проверяемые данные, корректное замечание о дефекте или явно утверждённое ограничение. Необходимо объяснять и исправлять подтверждённые ошибки, а не автоматически соглашаться.
- Метрики и оценка ex ante фиксируются до наблюдения результата. Процессный контроль отделён от результата рынка и от человеческого одобрения.


## Утверждённая архитектура автономного цикла (2026-12-13)

Полный цикл выполняется по содержательному триггеру, а не механически каждый день: INPUT → DAILY REFLECTION & LEARNING → CUMULATIVE REFLECTION & REASONING → REASONING CORRECTION → MARKET CONTEXT → INPUT QUANT → PER-TICKER GRADES по полному актуальному quant union → COMPILATION → RISK BUDGET → ALLOCATION → условия и falsifiers. Между полными циклами действует лёгкий ежедневный контроль.

Reward для сопоставимого интервала: PortfolioReturn - max(SBMXReturn, SBMMReturn). Дневной Reward является наблюдением, не самостоятельной командой на изменение стратегии. Он оценивается вместе с накопленной доходностью, MDD, калибровкой прогнозов, риском и качеством процесса.

Роли: PM самостоятельно проходит все этапы и принимает аналитические решения в рамках мандата и риск-ограничений. Владелец — архитектор и контролёр полноты/качества reasoning, утверждает изменения капитала и исполняет сделки. Будущего обязательного owner-vs-PM consensus нет. Сравнения owner/PM в CUMULATIVE_DECISION_LEARNING остаются историческими записями прежнего режима, а не шаблоном будущего цикла.


## Утверждённые рамки PM (2026-12-14)

- **Quant-only BUY/ADD gate:** новые покупки с нуля и докупки существующих позиций рассматриваются только при сигнале количественного слоя. Фундамент/нарратив/макро/valuation не дают самостоятельного разрешения на BUY/ADD. Для существующих позиций возможны HOLD или SELL/REDUCE без нового quant-сигнала; отсутствие сигнала не означает автоматическую продажу. Quant-сигнал необходим, но не достаточен: далее compilation, risk budget и allocation.
- **Динамический таргетинг MDD:** допустимая моделируемая MDD меняется в зависимости от степени позитива/негатива инвестиционного режима. Границы: −15% в абсолютно негативном режиме и −30% в абсолютно позитивном режиме. Это endpoints, а не фиксированный лимит 15%, не автоматическое переключение и не цель 30%. PM обязан определять степень режима по evidence, обосновывать выбранную точку внутри диапазона, учитывать uncertainty, калибровку, портфельную экспозицию и стресс-тесты. Запрещено хардкодить 15% как постоянный максимум, default target, fallback или безусловный gate. Не разгонять риск ради отыгрыша бенчмарка. Метод оценки режима и выбранный target версионировать по накопленному evidence.
- **Прозрачность:** в полном PM-отчёте раскрывать все этапы цикла по порядку и проверяемое обоснование каждого этапа; нельзя выдавать allocation как black box. GitHub служит накопительной документацией и должен быть обновлён/закоммичен после цикла, без создания отдельных daily-файлов.


## Daily benchmark observation — 2026-12-14

Owner-reported returns: portfolio +0.03%, SBMM +0.04%, SBMX +0.81%. Reward = portfolio − max(SBMM, SBMX) = −0.78 pp; relative to SBMM −0.01 pp, relative to SBMX −0.78 pp. Single-day observation only; no attribution without actual NAV weights, transactions and costs. Track whether quant-only BUY/ADD gate contributes to systematic participation lag across a meaningful sample; no policy change from this datapoint alone.


## Autonomous PM cycle — 2026-12-14 (latest)

### Portfolio source-of-truth qualification
Owner explicitly reported the following last weights and accepted the allocation for execution on 2026-12-14: SBER 7.5%, TATN 5.0%, YDEX 2.5%, SBLB 2.5%, SBMM 82.5%; other listed equities T, OZPH, LKOH, BAZA are 0%. Accepted working allocation: SBER 5.0%, TATN 5.0%, YDEX 2.5%, SBLB 0%, SBMM 87.5%, T/OZPH/LKOH/BAZA 0%, new futures risk 0%. We treat this as implemented working state; do not request broker confirmation unless owner reports a deviation. This totals 100%.

### Updated macro/market read (14 Dec)
- Russia: key rate latest confirmed 14.0%; monthly official series showed Oct inflation 6.87% y/y. December CBR analyst survey revised 2026 inflation forecast to 7.4%, 2027 to 5.2%; 2027 average key-rate expectation 13.5%, GDP forecast 1.1%. This is not a benign easing backdrop; sticky inflation and weak growth imply restrictive policy.
- Market price action: IMOEX fell 1.8% on 11 Dec to 2203.27; 14 Dec intraday it rebounded roughly 1.5% vs Friday, after late-Friday geopolitical optimism; analyst framed recovery as technical and conditional. Brent had fallen below $85 then bounced to ~$85.8. The intraday bounce is not enough to reclassify local regime.
- Local long-horizon Grade -0.60, Sure-score 0.76; short-horizon Grade +0.12, Sure-score 0.42 (weak countertrend rebound, not regime confirmation). Global long Grade -0.20, Sure-score 0.56; global short Grade -0.10, Sure-score 0.48. Scores are PM judgment, not calibrated probabilities.

### Quant refresh 2026-12-14
Current report HEALTHY, 50/50 adjusted-price PIT names valid, 49 complete model candidates. RS 240/60: TATN #1, SIBN #2, CNRU #3, FESH #4, FLOT #5, DOMRF #6, LKOH #7, POSI #8, HEAD #9, SBER #10. Ridge Target B/H20: TATN #1, SIBN #2, YDEX #3, ROSN #4, LKOH #5, MOEX #6, SBER #7, POSI #8, DOMRF #9, NVTK #10. Ridge version ridge-b-h20-8d01fda5c72a; 150,562 training rows; last matured label 2026-12-13. Historical OOS monitor remains STALE (last 2024-10-10, 795 calendar days old), so healthy current fit/data is not fresh proof of current predictive edge. Quant scores are ranks, not return forecasts.

### Compilation and decision
- BUY/ADD gate: TATN and SBER appear in both selector TOP10s; YDEX is Ridge #3 but absent RS. These pass the necessary quant gate, not the sufficient decision test. T and OZPH are absent from both current TOP10s and cannot be initiated/increased under the approved rule.
- TATN: strongest concordant signal, but already 5% in latest reported snapshot; HOLD 5%, no chase/add in negative local regime.
- YDEX: Ridge #3 provides gate; RS absence and stale OOS evidence lower confidence; HOLD 2.5%, no add.
- SBER: dual-selector signal, but RS #10 and Ridge #7 are only mid/low TOP10 placements; trim latest reported 7.5% toward 5% target, not add.
- T / OZPH: no quant gate, target weight 0% for now. Previous consensus weights 2.5% each are superseded by this quant-gated allocation; no new purchases.
- SBLB: long-duration OFZ fund, not cash substitute. With no durable local regime improvement, 2.5% reported position is REDUCE to 0%; do not treat one-day equity rebound as an OFZ trigger. Redirect to SBMM.
- Historical status as recorded on 2026-12-14: POSI/ROSN/SIBN futures status was then unverified and broker reconciliation was requested. This historical note is superseded for SIBN by the owner correction dated 2026-12-16: SIBN futures had long been closed. Do not treat that old uncertainty as current SIBN exposure.

### Accepted allocation for execution — working implemented state (2026-12-14)
Last reported weights: SBER 7.5%; TATN 5.0%; YDEX 2.5%; T 0%; OZPH 0%; LKOH 0%; BAZA 0%; SBLB 2.5%; SBMM 82.5%. Accepted target: SBER 5.0%; TATN 5.0%; YDEX 2.5%; T 0%; OZPH 0%; LKOH 0%; BAZA 0%; SBLB 0%; SBMM 87.5%; new futures risk 0%. Sum 100%. Changes: SBER -2.5 pp, SBLB -2.5 pp, SBMM +5.0 pp; other listed weights unchanged. Treat accepted allocation as implemented working state, not a pending proposal; no broker confirmation request unless owner reports a deviation. Total equity allocation 12.5%, cash-management sleeve 87.5%. This allocation has a 12.5% equity sleeve, but exposure weight is not a substitute for the regime-dependent modeled-MDD target. The target must be set from the current investment-regime assessment within the approved −15% to −30% boundary; actual modeled MDD cannot be certified without NAV series, stress covariance, current holdings and execution data. Under a deliberately extreme 100%-loss-on-equities stress, the 12.5% equity sleeve alone contributes -12.5% NAV before cash/fees/other instruments; this is a bound scenario, not expected MDD.

### Invalidation / triggers
1. Local regime reclassify only after more than a single session: sustained index/price breadth recovery, oil stabilization, and improving rate/inflation evidence; not merely geopolitical headlines.
2. Add T/YDEX/OZPH or other names only after current quant output includes an eligible signal and full risk/valuation compilation passes.
3. Reconsider SBLB only with credible disinflation/CB easing trajectory and long-bond risk premium improvement; current survey revisions argue against rushing.
4. Quant OOS monitor becoming current is required to raise confidence in Ridge-derived exposure, not to retroactively invalidate today's signal.
5. Accepted allocation is treated as implemented; no broker evidence request. Revise only if owner reports deviation or failure.


## Quant evidence interpretation — current rule

Portfolio Agent consumes the actual current output of the approved RS/Ridge tool. Current signal health and historical evidence status are distinct fields and must be interpreted according to the tool documentation. PM does not impose a separate pristine-holdout requirement, infer independence from fold labels, or modify tool code/research artifacts to create a preferred validation structure. The latest known signal snapshot and its reported status are summarized above; refresh before the next triggered full cycle.



## Архив исторических PM-циклов и оценок

Все последующие датированные записи ниже сохранены как исторические артефакты. Содержащиеся в них Grade/Sure, числовые режимные баллы и старые allocation относятся только к моменту соответствующей записи; они не являются активным форматом или текущим состоянием. Не переписывать задним числом. Новые циклы используют словесный формат из актуального раздела выше и последнюю owner-approved allocation.

## Daily observation — 2026-12-15

Owner-reported returns for the stated daily interval: portfolio 0.00%, SBMM +0.03%, SBMX −0.07%. Reward = portfolio − max(SBMM, SBMX) = **−0.03 pp**; relative to SBMM −0.03 pp; relative to SBMX +0.07 pp. Interpretation: portfolio preserved capital during a negative benchmark session, but lagged the cash benchmark by 3 bp. Single observation, not evidence for allocation change. Attribution remains approximate because exact NAV weights/flows and intraday execution are not supplied; public price changes are not a substitute for exact portfolio attribution.


## Автономный PM цикл — 2026-12-15 (fresh quant rerun)

- Quant data date 2026-12-15; report pushed at 18:29 UTC; current and historical monitor HEALTHY/COMPLETE (details above). This supersedes 11/14 Dec rank snapshot.
- Owner-reported same-date return observation retained: portfolio 0.00%, SBMM +0.03%, SBMX -0.07%; reward -0.03 pp. Market proxies from Finmarket for 15 Dec: SBER -0.35%, TATN -0.62%, YDEX -2.18%, SBMM +0.03%. Using adopted weights 5/5/2.5/87.5 yields estimated weighted price/NAV proxy ≈ -0.077%, not 0.00%. This ~7.7 bp discrepancy likely reflects different cutoff/return basis, prices or other attribution effects; do not overwrite owner-reported return or claim exact attribution. Needs a same-cutoff reconciliation only if it becomes recurring.
- Market grades (PM judgment, not calibrated): global long -0.25 / Sure 0.62; global short -0.45 / Sure 0.70. Russia long -0.65 / Sure 0.82; short -0.45 / Sure 0.70. Local regime remains negative; short-term pressure elevated.
- Allocation unchanged: SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%; all other named equities and SBLB 0%; new futures risk 0%.
- Dynamic modeled-MDD allowance selected at -17.5% within policy endpoints [-15%, -30%], because local risk regime is distinctly adverse but not an absolute global collapse. This is a risk-budget objective, not measured portfolio MDD; current 12.5% equity sleeve's total-equity-loss stress alone is -12.5% NAV before costs and residual risks. Full model certification remains unavailable without portfolio covariance/NAV/futures.
- Decision: HOLD existing SBER/TATN/YDEX weights; no additions. No new SIBN or other signal candidate despite quant eligibility: TATN already supplies oil/refining exposure with stronger balance-sheet profile, adding SIBN raises correlated commodity/geopolitical risk and its leverage is materially higher. Keep SBMM reserve.


## Process correction — 2026-12-15: selector-only reconstruction error

The 15 Dec review correctly identified that a BUY/ADD must pass the quant gate, and that current quant coverage must be complete. It did **not** authorize a mechanical dual-selector intersection, rank-sum, equal-weight basket, or a rule that existing holdings must be rebuilt from selector overlap.

Correct interpretation:
- The union of current approved quant selectors defines the eligible candidate set for new equity BUY/ADD decisions.
- RS and Ridge remain separate evidence sources. Their overlap is informative but is not a mandatory gate; RS-only and Ridge-only candidates must be evaluated rather than automatically discarded.
- Current holdings remain part of the decision scope even when outside the latest quant union; absence of a fresh signal prevents BUY/ADD but does not force automatic liquidation.
- Fundamentals, valuation and narrative participate in nonlinear compilation after quant eligibility; they do not bypass the quant gate.
- No rank aggregation, fixed candidate count or equal-weight sizing rule is implied. Portfolio Agent must explain the synthesis and sizing from the full evidence and risk budget.
- The full актуальный quant union must be covered on each triggered full cycle.

The earlier suggestion that the process required a deterministic dual-selector intersection/rank aggregation was an invented rule and is withdrawn.



## Rejected PM proposal — 2026-12-15 (historical error; not current allocation)

**This entire proposal was rejected and is retained only as an audit trail of a Portfolio Agent process error. It did not change the accepted allocation and must not be treated as an active recommendation or working state.** The current known quant report at the time was the 15 Dec 18:29 UTC HEALTHY report, full union 14, historical monitor HEALTHY/COMPLETE with 2,434 paired dates; latest historical OOS endpoint 2026-11-11.

### Rejected selector method (do not reuse)
- The proposal used the RS/Ridge intersection and rank-sum as a mandatory selector. This was an invented rule, rejected by the owner and explicitly superseded by nonlinear evidence compilation.
- The six-name intersection and the exclusion of one-selector-only candidates are historical details of the rejected proposal only. They are not a current selector, basket, or presumption about the merits of those names.

### Rejected target (never accepted; do not execute)
- Equal-weight consensus basket, deliberately avoiding pseudo-precision in rank-to-risk conversion: TATN 1.5%, SIBN 1.5%, DOMRF 1.5%, LKOH 1.5%, POSI 1.5%, SBER 1.5% = 9.0% equities.
- SBMM 91.0%; other equities 0%; SBLB 0%; new futures 0%.
- Equal weights only within the selector consensus set; total risk exposure scaled down to 9% due adverse local/global short-term regime, oil shock/downside, high policy rate and missing current portfolio covariance/NAV stress model. Do not treat 9% as a model-optimized weight.
- Current accepted working allocation before owner acceptance remains SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%. Recommendation does not become implemented until owner says accepted.
- Dynamic modeled-MDD target selected -16.5% (conservative region, but not absolute-negative endpoint), judgmental regime score -0.62/1 with high uncertainty; not an observed/model-certified MDD. Actual portfolio MDD cannot be certified absent NAV history, covariance, and complete current holdings/futures notional.

### Context and triggers
Russia long Grade -0.68/Sure0.84, short -0.52/Sure0.73; global long -0.28/Sure0.64, short -0.48/Sure0.72. CBR rate 14%, October inflation 6.9%, December survey 2026 CPI 7.4% and 2027 5.2%; Brent near $82.86 on 15 Dec amid demand concerns. Upcoming CBR meeting 18 Dec. Revisit after decision, inflation/FX/oil stabilization and quant rerun; remove/trim only under explicit updated decision, not mechanical one-day noise.


## Методологическая коррекция — отмена dual-selector reconstruction (2026-12-16)

Владелец отклонил предложенную 15 Dec реконструкцию с шестью бумагами по 1.5%, построенную на пересечении RS/Ridge и rank-sum. Это предложение **не принято и не является рабочей allocation**. Оно сохраняется выше только как историческая запись ошибки.

Ошибка PM: вместо самостоятельной интеграции разнородных свидетельств PM превратил отсутствие формального rank-to-weight mapping в выдуманное правило dual-selector intersection, затем использовал равные веса без достаточного основания. Это не соответствует ожидаемому reasoning process.

Обязательная замена:
- отдельно оценивать RS и Ridge, не превращая overlap в обязательный gate;
- независимо формировать long/short ticker Grades и Sure-scores;
- оценивать long/short market regime и показывать, как он меняет условную интерпретацию каждого значимого ticker;
- включать fundamentals, valuation и narrative в compilation quant-допущенных имён, но не использовать их для обхода quant-gate;
- учитывать горизонты, корреляции, общие факторы и предельный вклад в портфельный риск;
- объяснять конфликты источников, контрфактические условия и причины отказа от альтернатив;
- выводить risk budget и allocation после compilation, не назначать равные веса ради простоты.

Global Macro, когда отдельный слой будет реализован, станет полноценным источником режима в compilation и потенциально самостоятельным торгуемым слоем. Это будущая работа; текущий учебный цикл остаётся на акциях.

**Рабочая allocation не меняется этим методологическим коммитом.** Последнее owner-accepted состояние остаётся SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%, остальные акции и новые фьючерсы 0%. Шестипозиционное предложение 1.5% × 6 не принято.


## Historical Narrative Calibration v0.1 — 2026-12-16

Создан и проверен файл `llm_memory/portfolio_agent/HISTORICAL_NARRATIVE_CALIBRATION.md` (v0.1). Это самостоятельный качественный исторический обзор режимов 2022/2023/2024/2025–2026 и нарративов нефтегазового сектора, банков/финансовой инфраструктуры, технологий/платформ, транспорта/логистики. Основан на публичных источниках; пользователь не предоставлял исторические CSV, ценовые датасеты или ежедневные отчёты. Не использовалась Python-песочница.

Статус: qualitative reasoning prior, не обучение модели, не изменение весов GPT, не статистическая калибровка Grade/Sure и не quant signal. Использовать в ежедневном цикле только с проверкой текущей применимости, point-in-time ограничений, контрпримеров и свежих источников. Allocation не меняется этим исследовательским документом: последнее owner-confirmed состояние остаётся SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%, остальные активы 0%.



**Final disposition:** the proposal above is not active. The owner-confirmed working allocation remains SBER 5%, TATN 5%, YDEX 2.5%, SBMM 87.5%, other assets 0%. No trade or allocation change is authorized by the rejected proposal.


## Governance update (2026-12-16)

- Canonical operating rules: `PORTFOLIO_AGENT_GOVERNANCE.md`.
- Authority: Research Agent → ready Quant Tools → Portfolio Agent. PM interprets outputs and does not rewrite quant code/signals or research hypotheses.
- Daily control covers quant signal refresh, material information-background changes and portfolio composition. Full ten-stage cycle runs only when a substantive change is detected; quant-output changes have primary trigger priority.
- Attribution reference mix is fixed permanently at 50% SBMX / 50% SBMM. Original mandate Reward remains PortfolioReturn − max(SBMX, SBMM).
- Risk hierarchy: Empirical → Scenario → Tail bound. Dynamic modeled-MDD target remains −15% at the extreme negative regime through −30% at the extreme positive regime.
- Full independent meta-audit cadence: every 12 weeks, plus material-change triggers. Next planned full audit: 2027-03-10.
- No allocation change was made by this governance update.


## Owner correction — allocation de-anchoring (2026-12-16)

Владелец отменил статус ранее принятой allocation SBER 5% / TATN 5% / YDEX 2.5% / SBMM 87.5% как оптимальной или целевой. Она принадлежит предыдущей версии Portfolio Agent и не может использоваться как anchor, prior или starting vector. Все упоминания этих весов в датированных записях ниже являются историей предыдущего решения, а не действующим target. Первый полный прогон по новым настройкам завершён 2026-12-16; свежая allocation находится в CURRENT_STATE и ожидает owner approval. С 2026-12-17 действует лёгкая ежедневная версия.

## Quantitative knowledge calibration

Portfolio Agent must use `PORTFOLIO_AGENT_QUANT_KNOWLEDGE.md` as a reusable source of quantitative findings, alongside canonical Research Agent reports and current state. It covers Russian-equity PIT TOP50 research and Global Macro findings separately, including positive, negative and descriptive evidence. The knowledge synthesis does not override the Research Agent's latest status or current Quant Tool output.


## Owner-reported exact daily result and independent audit — 2026-12-17

**Exact owner-reported daily returns supersede the earlier public-quote proxy recorded below in the historical 17.12 cycle note:**
- Portfolio: -0.04%.
- SBMM: +0.03%.
- SBMX: -1.28%.
- Mandate hurdle = max(SBMM, SBMX) = +0.03%; exact daily Reward = -0.07 percentage points.
- Portfolio relative to SBMX: +1.24 pp.
- Fixed 50/50 attribution mix return = (-1.28% + 0.03%) / 2 = -0.625%; portfolio relative to this mix = +0.585 pp.
- Therefore 17.12 was not a lagging session versus SBMX. It beat the equity benchmark materially, but missed the stricter mandate hurdle because SBMM was positive. Owner-reported exact result replaces the previous quote-based proxy; do not retain the old proxy as the 17.12 result.

**Independent Qwen audit: PM disposition**
1. **SIBN identity correction accepted.** SIBN is Gazprom Neft, not Surgutneftegas. Correct the issuer identity wherever the prior analysis mislabeled it. The oil-factor overlap hypothesis with TATN remains plausible but must be supported by factor/correlation and stress evidence, not sector label alone.
2. **NVTK factor correction accepted.** Novatek is primarily gas/LNG, not an oil producer. The prior blanket grouping of NVTK with common oil exposure was too coarse and is withdrawn. Reclassify as a distinct gas/LNG/export-energy factor. This does not establish that it is a low-correlation diversifier: LNG contract pricing, energy prices, sanctions, infrastructure and export exposure can create shared stress drivers. Reassess with empirical rolling correlations, factor attribution and scenario stress before sizing.
3. **TATN rank statement corrected.** On the 17.12 quant snapshot TATN is RS #3 and Ridge #1, not #1/#1. SIBN is RS #1 and Ridge #2. Both are strong relative signals; rank does not itself settle marginal portfolio preference.
4. **Risk-budget arithmetic rejected.** 8% / 18% = 44% is arithmetically correct but has no valid interpretation as “44% of MDD budget used.” The -8% figure is a simple tail bound from total loss of the current 8% equity sleeve; -18% is a dynamic modeled-MDD objective for the portfolio. These are different risk measures. The ratio does not quantify unused risk capacity or authorize an automatic increase.
5. **Equity-sleeve sizing remains an open challenge, not a confirmed process defect.** An 8% equity sleeve may be too conservative, but that cannot be established from the invalid 44% ratio, HEALTHY quant status, or benchmark lag alone. Test counterfactual sleeves (e.g. 8%, 10%, 12%, 15%) using comparable expected-return assumptions, current covariance/factor exposures, drawdown scenarios, liquidity and downside stress. Do not promote 12–15% to a target without that analysis.
6. **Futures suggestions are not free risk.** Futures create gross exposure, leverage, margin/liquidation, gap, basis, roll and liquidity risks even if cash-equity sleeve is unchanged. SIBN futures remain closed; current futures exposure is zero. LKOH/ROSN/SIBN futures are possible research candidates only if a dedicated derivative signal, contract/basis assessment, sizing and portfolio-risk framework is established. Relative cash-equity selector ranks alone do not authorize futures trades.
7. **Anchoring challenge retained for next full comparison.** Changing weights on 16.12 and holding them on 17.12 is not by itself proof against anchoring. Run a de-anchoring counterfactual: if starting from cash today, would the PM initiate each current holding at its current weight, and how do SIBN, NVTK, LKOH, ROSN and other eligible candidates compare on marginal expected return, valuation and portfolio risk? No forced replacement follows from this test.
8. **Mandate balance clarified.** The 17.12 result demonstrates strong downside protection relative to SBMX on a sharply negative equity-benchmark day, while the portfolio still missed SBMM and therefore the max-benchmark Reward. Four exact daily Rewards (14–17.12) are -0.78, -0.03, -0.36, -0.07 pp respectively. This short sample is a diagnostic, not proof of structural failure or a reason by itself to raise risk. Do not sum daily Reward gaps and label the result cumulative total return.

**Decision:** no allocation change authorized by this audit. Owner-approved allocation remains SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%; other cash equities/SBLB 0%; futures 0%. NVTK factor classification and marginal contribution, portfolio sleeve counterfactuals, and futures framework are explicit follow-up research items.


## Owner confirmation — HOLD / allocation reaffirmed as executed (2026-12-17)

После рассмотрения независимого аудита Qwen PM принял решение **HOLD без изменений**. Владелец подтвердил, что портфель сегодня не трогает; текущая allocation подтверждена как фактически исполненное состояние на 2026-12-17:

| Инструмент | Фактически исполненный вес |
|---|---:|
| SBER | 3.5% |
| TATN | 2.5% |
| YDEX | 2.0% |
| SBMM | 92.0% |
| Прочие cash equities / SBLB | 0.0% |
| Futures | 0.0% |
| **Итого** | **100.0%** |

Новых BUY / ADD / REDUCE / SELL и новых futures позиций нет. Это подтверждение неизменности уже исполненной allocation, а не новая заявка или ожидающее исполнения предложение.

Основание: аудит выявил фактическую ошибку в классификации NVTK и ошибку идентификации SIBN, а также важные направления дальнейшего анализа (контрфактическая оценка equity sleeve, de-anchoring current holdings, отдельная framework для futures). Однако ни один из этих пунктов пока не предоставляет достаточного количественного основания для изменения весов сегодня. Исправления и исследования не должны автоматически менять allocation.

Открытые задачи сохраняются: (1) факторная модель NVTK как отдельного gas/LNG/export-energy фактора; (2) сравнение equity sleeve 8/10/12/15% по доходности, Reward и downside risk; (3) контрфактический тест текущих holdings против полного eligible universe; (4) отдельный derivatives risk framework до рассмотрения любых futures.


## Owner-approved mandate clarification — derivatives interface (2026-12-21)

**This is a responsibility-boundary clarification, not a Portfolio Agent version change or a change to its reasoning, research methodology, investment mandate, risk framework, or existing portfolio allocation.**

Portfolio Agent retains unchanged responsibility for whole-portfolio management and all spot/cash-equity positions. A separate speculative entity may research and recommend trades **only in derivatives**. Its recommendations are proposals, never execution instructions or autonomous permissions.

Every derivatives recommendation must be submitted to Portfolio Agent for portfolio-level review. Portfolio Agent alone decides whether it fits the whole portfolio and may APPROVE, MODIFY, REJECT, or DEFER it. Review must account for spot holdings, existing derivatives, gross and net exposures, factor/correlation overlap, effective leverage, margin, liquidity, gap/basis/roll risks, stress loss and the dynamic MDD framework.

Portfolio Agent owns the final consolidated allocation across spot, derivatives and cash/reserve. The speculative entity cannot open positions, execute, increase its own risk limit, or reallocate capital on its own authority. A derivatives proposal without sufficient contract, direction, horizon, entry/exit, stop/invalidation, size/notional, effective leverage, margin and loss/stress details is incomplete and must not be approved.

No derivatives exposure is currently implied or authorized by this clarification. The owner-approved allocation remains unchanged: SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, other spot equities/SBLB 0%, futures/derivatives 0%. This note does not create a derivatives allocation or alter the Portfolio Agent's version.


## Owner-reported performance addendum — 2026-12-22

Owner supplied the previously missing matched daily returns for 22.12:
- Portfolio: +0.14%.
- SBMM: +0.03%.
- SBMX: +1.74%.
- Daily mandate hurdle = max(SBMM, SBMX) = +1.74%.
- Daily Reward = +0.14% - 1.74% = **-1.60 percentage points**.
- Portfolio relative to SBMM: **+0.11 pp**; relative to SBMX: **-1.60 pp**.
- Fixed 50/50 daily attribution mix = (+0.03% + 1.74%) / 2 = **+0.885%**; portfolio relative to this mix: **-0.745 pp**.

The 21.12 and 22.12 observations are consecutive and owner-reported on the same stated basis. Compounding those two daily returns (rather than summing daily Reward gaps) gives:
- Portfolio: **+0.089930%**.
- SBMM: **+0.070012%**.
- SBMX: **-0.152364%**.
- Two-day cumulative mandate hurdle = max(compounded SBMM, compounded SBMX) = **+0.070012%**.
- Two-day cumulative Reward = **+0.019918 pp**.

Interpretation: 22.12 was a strong equity-benchmark rebound day. The portfolio captured only a small positive return and materially lagged SBMX, while still slightly outperforming SBMM. Across the two consecutive days, compounding leaves the portfolio marginally ahead of the mandate hurdle because SBMM is the stronger cumulative benchmark over that pair. This is not a full-period cumulative result and does not replace a complete matched total-return/NAV series. No sleeve attribution is possible without holdings-level returns, flows and costs.

The performance addendum does not change the prior 22.12 decision. Its rationale is superseded by the active PM review below: the latest Quant snapshot is 22.12; energy-factor overlap is a hypothesis, not measured concentration; and incumbent retention, proxy attribution and mandate attainability require explicit treatment.

# Owner-approved valuation methodology amendment — 2026-12-23

The owner approved an independent fundamental-valuation layer for Portfolio Agent. The governing contract is `llm_memory/portfolio_agent/VALUATION_FRAMEWORK.md`, with the policy integrated into `PORTFOLIO_AGENT_GOVERNANCE.md` §16.

Key operating rule: do not use sell-side forecasts or target prices as the base case. Build the valuation from traceable issuer financial/operating data and explicit PM assumptions; use sell-side material only as a separately labelled cross-check. Select the method by business model (FCFF DCF for operating companies, normalized scenarios for cyclical businesses, Excess Return / DDM for banks, SOTP where appropriate). Show scenarios, sensitivities, market-implied expectations and limitations; do not manufacture precision or probabilities.

An applicable independent valuation is required evidence for a new position or material ADD. Existing holdings must be assessed through valuation-aware initiate-from-cash and retention/REDUCE counterfactuals where a suitable method applies. Valuation informs but does not issue BUY/ADD/SELL instructions. If data or method are inadequate, report **INSUFFICIENT DATA / NOT ESTIMABLE** and identify the gap.

This amendment does not alter the current owner-confirmed decision: **HOLD, no portfolio changes**. Allocation remains SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, other spot/SBLB 0%, derivatives 0%. No Research Agent or Quant Tool code was changed.
