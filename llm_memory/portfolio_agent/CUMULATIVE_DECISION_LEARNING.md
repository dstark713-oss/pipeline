

## Independent audit and PM calibration — decision date 2026-12-22 (signal 22.12; finalized 2026-12-23 00:05 +05)

### Confirmed process failures
The external Qwen audit correctly identified omissions in the 22.12 PM report: it failed to show the proxy attribution already permitted by Governance §4/§9; omitted the mandate-attainability block required by §4; omitted visible incumbent de-anchoring and retention rationales; failed to show 20/60/252 shadow/benchmark comparisons; treated a sector-level factor-overlap hypothesis as if measured; and marked self-audit PASS despite missing alternatives/counterfactuals/falsifiers. It also used a stale intraday MOEX observation where the full-session close was available. These are PM execution failures, not missing governance permissions.

### Corrected quantitative interpretation
For the 21.12 and 22.12 owner-reported returns, under an explicitly labelled 8% equity / 92% SBMM proxy, the implied equity-sleeve returns are -1.085% and +1.405%. Exposure contributions to mix-relative performance are +0.798 pp and -0.718 pp; implied selection contributions are +0.062 pp and -0.027 pp. Exposure therefore explains 92.8% and 96.4% of the respective **mix-relative** observations. The residual is zero by construction because the sleeve return is inferred from portfolio return; this is not independent evidence of zero residual or proven selection skill.

The 8% equity allocation makes the max(SBMX,SBMM) hurdle structurally difficult on strong SBMX up-days. On 22.12 the implied equity sleeve would have needed +21.405% to produce non-negative daily Reward if reserve earned SBMM's +0.03%. This is not mathematical impossibility: sufficient alpha can overcome the hurdle. It is an exposure/mandate compatibility issue to surface to the owner, not a reason to silently alter the mandate or chase the index.

### Stale-snapshot correction
Qwen's SBER #10/#10 critique used the 21.12 Quant snapshot. The latest committed 22.12 snapshot is SBER RS #9 / Ridge #3, and the current 13-name union includes HYDR while HEAD is no longer present. Qwen's SBER reduction rationale is rejected as stated. Current RS/Ridge ranks remain relative evidence, not absolute forecasts or weights.

### Accepted operating corrections
- Always show actual attribution where available, otherwise clearly labelled proxy attribution with assumptions and residual caveat.
- Always show mandate attainability separately from realized skill, including 20/60/252 matched horizons where data exist and algebraic daily diagnostics when the hurdle changes benchmark.
- For every incumbent, record: would PM initiate from cash at current weight today; what is the explicit retention thesis; what would trigger HOLD/REDUCE/SELL; what transition costs/tax/liquidity data are missing. This is a diagnostic, not an automatic trade rule.
- Public valuation collection is a PM duty. If it is not completed, mark it as a PM work gap and do not claim the candidate universe has been fully investment-compiled.
- Sector/industry labels alone cannot establish portfolio concentration. Factor/covariance overlap must be measured; absent data, label the overlap hypothesis and do not use it as a decisive veto.
- Self-audit cannot PASS unless alternatives, counterfactuals, falsifiers, invalidation and open tasks are actually present in the report.
- Use full-session market observations when available and preserve signal_date, generated_at and decision_at separately.

### Rejected Qwen recommendations
- Do not reduce SBER from 3.5% to 2.5% on a stale #10/#10 premise; latest ranks are #9/#3.
- Do not initiate LKOH at 1.5% without the valuation and factor evidence that the same audit says is missing.
- Do not set YDEX to 0.5% by intuition. Its selector exit and negative short-horizon evidence block ADD and require a retention/REDUCE review, but do not derive an exact residual weight.
- Do not adopt a 7% equity target merely because it is one percentage point more defensive. No comparative portfolio evidence establishes it as superior.
- Do not describe the 8% equity mandate hurdle as mathematically impossible. It is difficult on SBMX-led up-days, not impossible.

### Current decision
HOLD, unchanged weights: SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, derivatives 0%. This is a no-trade decision pending completion of valuation, incumbent and shadow-comparison work; it is not a certification that the incumbent weights are optimal. The decision date is 22.12 and the latest available Quant signal is 22.12; the decision was finalized at approximately 00:05 (+05) on 23.12, without using any 23.12 performance or Quant data.

### Open work (not completed)
1. 20/60/252 session matched total-return comparison: actual portfolio, SBMX, SBMM, fixed 50/50 mix, mechanical RS TOP10, mechanical Ridge TOP10 and a passive equity/cash comparator at matched exposure and costs.
2. Public valuation matrix for the full current Quant union plus all incumbents; include date, source, denominator, corporate-action treatment and comparability caveats.
3. Incumbent de-anchoring and retention review for SBER, TATN and YDEX; include transition costs, taxes and liquidity only where supported.
4. NVTK gas/LNG/export factor decomposition; do not infer diversification or concentration from sector names.
5. Obtain owner-reported 18.12 return observation if available; do not interpolate.
6. Decide with owner whether up-day benchmark lag under the max(SBMX,SBMM) hurdle is an accepted cost of defensive exposure, whether exposure should be reconsidered, or whether the mandate itself should be reviewed. PM cannot choose this silently.


## PM cycle — signal date / decision date 2026-12-23

Owner supplied the missing 23.12 daily performance: portfolio +0.12%, SBMM +0.04%, SBMX +1.19%. Daily Reward = -1.07 pp; fixed 50/50 mix = +0.615%, mix-relative = -0.495 pp. On a matched 21–23.12 three-session compounded basis, portfolio +0.210038%, SBMM +0.110040%, SBMX +1.035823%, fixed daily-reset 50/50 mix +0.581743%; cumulative mandate Reward versus the compounded hurdle = -0.825785 pp and mix-relative = -0.371705 pp. This is not a 20/60/252 assessment; 18.12 remains missing.

Under the explicit 8% equity / 92% SBMM reserve proxy, 23.12 implied equity-sleeve return is +1.04%. Exposure contribution to mix-relative result is -0.483 pp; implied selection contribution -0.012 pp; residual zero by construction. The 8% sleeve would have needed +14.415% to clear the daily max(SBMX,SBMM) hurdle. These are algebraic diagnostics, not actual sleeve attribution or evidence that equity risk should be raised.

Latest Quant snapshot is signal/data date 23.12, generated 17:11:10 UTC: RS/Ridge HEALTHY; PIT TOP50 50 valid adjusted-close; 49 complete candidates; Ridge version ridge-b-h20-367bd44b2534; 151,003 training rows; last matured label 22.12. Current union expanded to 15. Historical OOS monitor remains 2,434 paired dates, latest bar 11.11 (42 calendar days old), so it is stale as fresh absolute-return validation. Current top dual-rank names are TATN (#3/#1), LKOH (#4/#2), and SIBN (#1/#6); CNRU is RS #2 / Ridge #9. YDEX remains outside the union.

Local regime remains negative, short moderately negative, long moderately negative toward neutral conditional on disinflation. Two-session MOEX recovery is not a confirmed regime reversal. CBR December survey raised 2026 CPI forecast to 7.4% and 2027 to 5.2%; key rate remains 14%. Brent's 23.12 intraday reversal after geopolitical de-escalation comments illustrates event sensitivity.

Decision: **HOLD**, unchanged SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, derivatives 0%. No BUY/ADD/REDUCE/SELL. The strongest unheld dual-rank candidate LKOH still lacks a sufficiently comparable valuation/factor-risk case; TATN's rank leadership does not justify increasing an incumbent position without valuation and marginal contribution; YDEX's selector exit blocks ADD but does not alone establish an optimal reduction weight. Futures Psycho H-FP-001/H-FP-004/H-FP-005 remain killed for their tested specifications; no derivatives signal.

The −16.5% modeled-MDD working point is retained as a qualitative PM budget, not an empirical or certified scenario constraint. Self-audit remains **INCOMPLETE, not PASS** because 20/60/252 shadow comparisons, public valuation matrix, incumbent counterfactuals, complete NAV risk and factor decomposition remain open. No Research Agent or Quant Tool code was changed.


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

# Methodological update — independent fundamental valuation (2026-12-23)

Owner approved a new valuation layer after the PM identified that sell-side target prices and qualitative "cheap/expensive" labels are insufficiently transparent as the basis for initiation and material adds.

Reusable lessons:
- DCF is not inherently objective. Its advantage is that assumptions, cash-flow mechanics, discount rates, terminal value and sensitivities are visible and challengeable.
- Method must fit the issuer: FCFF DCF for operating companies; normalized mid-cycle/scenario DCF for cyclical issuers; Excess Return / Residual Income and DDM for banks; SOTP for separable businesses. Do not force a conventional industrial DCF onto a bank.
- Build the base case from issuer filings and operating data plus explicit, sourced market assumptions. Sell-side forecasts/targets are external cross-checks only, never hidden base-case inputs.
- Show Bear/Base/Bull ranges and material sensitivities. Do not invent scenario probabilities, tune WACC to a desired answer, extrapolate peak-cycle earnings indefinitely or hide weak cash generation behind terminal value.
- Reverse valuation is useful to expose the operating assumptions embedded in the current price. Multiples are cross-checks, not standalone proof of cheapness.
- A valuation is evidence for Compilation, not an autonomous trade signal. New positions and material adds require applicable valuation evidence; insufficient data must be labelled, not filled with invented estimates. Incumbents need valuation-aware initiate-from-cash and retention/REDUCE counterfactuals.
- Simple calculations can be performed directly and checked transparently. Python/scripts are justified by scale, repeatability and auditability, not by arithmetic complexity alone.

The amendment changes valuation methodology only. It does not change the investment mandate, risk framework, Quant selectors, current allocation or execution boundary. The owner reconfirmed **HOLD** on 2026-12-23 and will make no portfolio changes.


## Owner-approved reward and learning-method correction — 2026-12-24

The owner corrected the proposed calibration approach. Portfolio Agent is **not** to be evaluated through a standalone quote-driven five-year strategy backtest. The current entity is a live daily pseudo-RL / reasoning-calibration loop: daily portfolio outcomes, prior ex-ante expectations, market/news narratives, risk state and process quality are reviewed; repeated errors and supported mechanisms update persistent working reasoning. This does not train GPT model weights.

At the owner's request, Portfolio Agent will perform a broad-brush narrative/news/macro review of approximately five years to calibrate regime interpretation. This is not a price-series replay, historical trade simulation, hypothetical PnL reconstruction or validation of quantitative performance metrics. Preserve the contemporaneous information set at each historical point; separate ex-ante beliefs from later-known outcomes and retain failed narratives and surprises.

Current target groups:
- annualized Sharpe Ratio > 1.0;
- ordinary/working-regime MDD < 25%;
- MDD < 35% in left-tail excesses / extreme downside episodes;
- absolute annualized CAGR ≥ 30%.

CAGR 30% is an absolute strategic target, not benchmark-relative and not a one-day pass/fail. It must never justify leverage or tail exposure that breaches risk constraints. A daily return is noisy and does not alone validate or invalidate a reasoning rule. Daily updates feed a multi-timescale evaluation of NAV growth, drawdown, Sharpe, CAGR, forecast maturity and decision/process quality.

MCFTR remains the primary market reference; SBMX, SBMM and future asset-class benchmarks are reference-only. The previous `PortfolioReturn - max(SBMX, SBMM)` hurdle and fixed 50/50 mix are superseded prospectively, but historical records remain unchanged.

Metric caveats still open: risk-free series and annualization convention for Sharpe; prospective classification of left-tail episodes; reliable net daily NAV/return history with external flows neutralized. No arbitrary scalar coefficients have been approved. No current allocation or execution rule changed.


## Daily observation — 2026-12-24 (refreshed Quant snapshot)

Owner-reported daily return: portfolio 0.00%, SBMM +0.03%, SBMX -0.16%. Relative observations: -0.03 pp versus SBMM and +0.16 pp versus SBMX. Benchmarks are descriptive under the current Reward contract; this single session is not degradation evidence.

Quant refreshed for signal date 24.12, generated 17:28:51.839102 UTC. Existing RS 240/60 and Ridge Target B/H20 remain HEALTHY. PIT TOP50 has 50 valid adjusted-close series and 49 complete candidates. Ridge version advanced to ridge-b-h20-544fe5ddeaf5, training rows 151,052, latest matured label 23.12. RS TOP10 now begins CNRU/SIBN/LKOH/TATN; Ridge TOP10 begins TATN/LKOH/SBER/ROSN. Historical OOS coverage remains 2,434 paired dates with last bar 11.11 (43 days old); absolute Ridge lift remains negative at 63/126 and positive at 252, while relative Ridge-minus-RS lift is positive across windows. Treat this as a fresh current signal snapshot, not fresh OOS validation or proof of new alpha.

The refresh is an updated run/retraining of the existing quantitative layer, not a newly completed model family. It supplies the current input for the next full PM allocation review. A futures-agent contract is reported prepared, but no derivative proposal/specification or approval is present in this observation; derivatives remain 0%.

Market check: IMOEX fell on 24.12 (reported approximately -0.33% to -0.50%, vendor discrepancy), with no MCFTR left-tail trigger. CBR policy rate remains 14%, with the latest statement emphasizing persistent underlying inflation pressure and high expectations. Decision remains HOLD pending the planned full allocation review on the refreshed snapshot; current weights unchanged. SCIENCE-v1.0 remains frozen. No methodology, Quant Tool, Research Agent or trading-authority change.


## Full PM cycle — 2026-12-24 (fresh Quant signals)

**Decision: HOLD, unchanged allocation** — SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%, derivatives 0%. This is a completed decision on the 24.12 signal snapshot, not a deferral. No BUY/ADD/REDUCE/SELL.

Owner daily result: portfolio 0.00%, SBMM +0.03%, SBMX -0.16%. Relative diagnostics -0.03 pp vs SBMM and +0.16 pp vs SBMX. Benchmarks are context only. A single flat session is not degradation evidence; Sharpe/CAGR/MDD are unavailable without a sufficient daily return series.

Quant 24.12: RS 240/60 and Ridge B/H20 HEALTHY; PIT TOP50 50 valid, 49 complete candidates; Ridge `ridge-b-h20-544fe5ddeaf5`, 151,052 training rows, last matured label 23.12. Historical OOS 2,434 paired dates, latest 11.11 (43 days stale); absolute Ridge lift negative at 63/126, positive at 252; relative Ridge-minus-RS positive across all three. `final_lockbox` was previously inspected, not independent. Current RS: CNRU/SIBN/LKOH/TATN/FLOT/HYDR/POSI/DOMRF/HEAD/SBER. Current Ridge: TATN/LKOH/SBER/ROSN/SIBN/NVTK/OZON/GAZP/CNRU/DOMRF. Union 14; YDEX outside both. MOEX exited Ridge TOP10. Scores are relative ranks, not expected returns or sizing.

Market: IMOEX -0.50% on 24.12. CBR rate 14%, November inflation 7.29%; Urals Baltic discount widened to $35.95/bbl, while Russian oil export earnings fell 22% m/m in November. This materially weakens Brent-only oil theses. Global equities rose in thin holiday trading, but US 10Y yields near 5% and trade/critical-mineral risks remain. MCFTR latest available 23.12 was +1.49%, 11.5% below its 52-week high; 24.12 close/long HWM unavailable, so tail trigger classification provisional and no trigger observed in available data.

Scientific check applied existing peer-reviewed evidence: Moskowitz et al. (2012) supports time-series momentum only within its tested futures sample; Dierkes & Krupski (2022) document momentum-crash risk around sharp rebounds; Cederburg et al. (2020) caution against assuming volatility-managed portfolios reliably outperform in real time; Page & Panariello (2018) warn that downside dependence differs from average correlation; Harvey, Liu & Zhu (2016) raise the multiple-testing bar. These are interpretive constraints, not new trading rules; external validity to MOEX remains limited.

Current per-ticker assessments (current / short 1–4w / long 3–6m): CNRU neutral / moderately negative / neutral; SIBN neutral / moderately negative / neutral; LKOH neutral / moderately negative / neutral; TATN neutral / moderately negative / neutral→moderately positive; FLOT moderately positive / moderately positive / neutral→moderately positive; HYDR neutral / neutral / neutral→moderately positive; POSI neutral / moderately negative / moderately positive; DOMRF moderately negative / negative / neutral; HEAD neutral / moderately negative / neutral; SBER moderately positive / neutral / moderately positive; ROSN neutral / moderately negative / neutral; NVTK neutral / moderately negative / moderately positive; OZON neutral / moderately positive / moderately positive; GAZP moderately negative / moderately negative / neutral; YDEX (incumbent, no Quant signal) moderately positive / moderately negative / moderately positive.

Material fundamentals: SBER 9M IFRS profit +17%, ROE 24%, H20.0 13.7%; TATN interim dividend 32.88 RUB/share and 1H IFRS profit growth, but oil netback discount and sanctions; FLOT 9M TCE +65%, EBITDA +114%, adjusted profit RUB30.8bn, net debt +80% to USD648m; ROSN 9M EBITDA +38%, FCF RUB733bn, capex RUB1.276tn, net debt/EBITDA 1.5x; YDEX 9M revenue +16%, adjusted EBITDA +30%, adjusted net profit +46%, ROIC 32%, but withdrew FY26 guidance after data-centre incidents; POSI revenue +48%, shipments +54%, IFRS loss narrowed to RUB0.7bn; HEAD 9M revenue broadly flat, IFRS profit -2.7%; HYDR 9M revenue incl. subsidies +18.2%, with high debt/capex; NVTK production +3.3% but gas/LNG sales -1.1%. These facts do not replace independent valuation.

No comparable independent DCF/DDM/Excess Return matrix was completed. New entries and material adds remain blocked by the approved valuation gate. Existing holdings are not automatically sold for selector absence alone. Strongest dual-ranked names TATN/LKOH/SIBN share energy/export risks; FLOT is a priority research candidate but not approved; SBER remains a hold; YDEX remains a hold pending explicit retention/REDUCE counterfactual.

Risk: 8% spot equity / 92% SBMM reserve, no reported leverage, futures 0%. A 50% loss on the full equity sleeve is about -4% NAV; total wipeout about -8% before reserve/operational risks. This is arithmetic, not empirical MDD or certification against targets. No certified covariance/stress matrix or sufficient daily return path; self-audit INCOMPLETE.

Futures Psycho interface and ledgers were checked: H-FP-001 pure cross-asset RS top-three remains PROPOSED, no supported 1–5-day FORTS hypothesis and no current executable contract-level signal. Spot RS/Ridge and global H20 results cannot be ported to FORTS 1–5 days. Derivatives remain 0%.

No methodology or version change. SCIENCE-v1.0 remains frozen. No Research Agent or Quant Tool code changed.
