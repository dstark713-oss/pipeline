# Cumulative Decision Learning
Compact historical record. The current live state and latest full valuation matrix are in CURRENT_STATE.md. This file preserves durable decisions and corrections, not duplicate daily reports.

## 1. Portfolio baseline and key decisions
- 2026-12-14/16: portfolio restructured; accepted working allocation ultimately became SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%. Treat accepted allocation as executed working state; do not ask for broker confirmation.
- 2026-12-16 onward: new PM process, full Quant-union coverage and de-anchoring from prior weights.
- 2026-12-17 onward: HOLD repeatedly reaffirmed. Other spot/SBLB 0%; derivatives 0%.
- 2026-12-21: derivatives governance clarified. Separate Futures Agent may propose only; Portfolio PM retains whole-portfolio approval/rejection authority. No proposal is executable without contract, horizon, direction, entry/exit, stop/invalidation, size, notional, leverage, margin and stress loss.
- 2026-12-23: independent fundamental valuation approved. See VALUATION_FRAMEWORK.md.
- 2026-12-24: simplified live pseudo-RL Reward contract clarified; see Governance and CURRENT_STATE. SCIENCE-v1.0 frozen.

## 2. Performance-history pointer
The canonical exact daily return table is in CURRENT_STATE.md. Nine common owner/benchmark observations are available (14–17 and 21–25 Dec); the 18.12 owner portfolio/SBMM/SBMX returns are missing, while MCFTR is available. Do not interpolate the gap or treat old max-benchmark Reward values as the current live pseudo-RL Reward.

## 3. Durable process corrections
- Reward under the live pseudo-RL contract is not a benchmark hurdle. SBMM/SBMX are reference/diagnostic series; do not reuse the older max-benchmark Reward formula after the 24.12 update.
- Sharpe is not the only or automatically best risk-adjusted metric. Portfolio PM owns selection of a defensible target/metric set; do not hardcode a Sharpe-only decision rule.
- The dynamic MDD objective is regime-dependent: −15% at absolute negativity through −30% at absolute positivity. A static −15% hard limit is prohibited.
- Never divide equity sleeve loss by an MDD target and call the result “MDD budget used.” Sleeve shock arithmetic and portfolio MDD are different objects.
- Benchmark-relative lag does not by itself prove selector failure or justify raising equity exposure. Test participation, selection and risk separately.
- A 0% futures allocation remains the default until a separately tested FORTS signal and complete contract-level risk package exist.
- SIBN is Gazprom Neft, not Surgutneftegaz. NVTK is gas/LNG/export-energy, not simply another oil producer. Sector labels alone do not prove correlation or diversification.
- RS/Ridge ranks are relative cross-sectional evidence. They are not expected returns, probabilities, target weights or standalone BUY signals.
- If an allocation was accepted as “started work”, treat it as executed unless the owner reports a change. Do not ask for routine broker confirmation.
- YDEX outside the current selectors blocks ADD but is not an automatic SELL. Existing positions require symmetric retention/REDUCE analysis.

## 4. Evidence and methodology discipline
- Historical OOS results are stale relative to current signal dates and are not fresh absolute-return validation.
- final_lockbox was previously inspected; do not call it untouched independent confirmation.
- Scientific papers are interpretive constraints, not automatic overlays or new gates. Transferability to MOEX and the tested horizon must be explicit.
- New methodology or Quant/Research code changes require the stated owner trigger and approval. Daily noise does not unlock redesign.
- Fundamental valuation is PM work, not an optional gap to defer. Cover all current Quant-union names and incumbents. Distinguish MODELLED, CROSS-CHECK ONLY and NOT ESTIMABLE. See the 24.12 implementation matrix in CURRENT_STATE.

## 5. Historical allocation context
Earlier drafts used 5/5/2.5/87.5 and 12.5–15% equity sleeves. These are historical only. They are not current targets or priors. Current accepted allocation is recorded at the top of CURRENT_STATE.md.


## 6. Independent Qwen audit review — 2026-12-25
- Scope for this focused review: incumbents SBER/TATN/YDEX plus LKOH, the alternative highlighted in the Qwen comparison. FLOT/Sovcomflot was a Quant RS-only candidate, not a PM-originated investment thesis; do not describe it as the PM's own idea.
- MCFTR 24.12 close is publicly available (6,422.15, −0.33%). Finam's MOEX-linked quote and Finmarket show 52-week high 7,772.47 (drawdown −17.37%, −15% threshold crossed 04.12); Investing.com's 52-week metadata conflicts at 7,283.10. Treat the tail flag as provisional until MOEX ISS HWM is reconciled. Never claim MCFTR unavailable without checking public index data. SBMX tracks MCFTR but is only an approximation fallback, not an exact substitute.
- Matched eight-session portfolio compound +0.3303%, MCFTR +0.1404%; relative +0.1896 pp. Sharpe 8.42 vs MCFTR 0.30 and SBMM 103.52 on the same tiny sample. This does not establish skill; reserve volatility dominates the Sharpe comparison.
- Qwen correctly identified SBER ER/DDM inconsistency. Corrected both models to the same ROE, retention, sustainable growth and cost-of-equity assumptions. Revised scenario range 167/298/556 versus price ≈275; do not reuse the unreconciled ER base 445 to justify SBER 8%.
- YDEX retention is not a default HOLD. 9M CFO contains a large net working-capital inflow from Financial Services customer deposits/loans/securities; CFO less capex is not clean distributable FCFF. After removing that funding inflow, annualized cash proxy is ≈53.6bn before treating SBC as a shareholder cost, ≈25.5bn after. Primary SOTP remains incomplete; price is near the optimistic staged-FCFF case. YDEX is a REDUCE candidate, but selector exit alone is not the reason.
- LKOH is Quant RS#3/Ridge#2 and the relevant Qwen-highlighted alternative. H1 2026 FCF was strong, but working-capital timing and NCI/lease/share-count bridges matter. Normalized FCFF DCF range ≈3,026/5,522/9,494 vs price ≈5,244; Base upside only ≈5%. No automatic ADD; oil-factor overlap with TATN needs stress evidence.
- A low multiple, rank or model discount does not authorize a trade. A no-change decision must still explain the incumbent retention counterfactual and the best alternative. Conversely, an external LLM's allocation recommendation is not binding; independently reconcile its arithmetic and assumptions.


## 7. PM operating rule clarified by owner — 2026-12-25
- Quant signal flow is mandatory input to PM, not a decorative ranking. Every ticker selected by any active Quant selector receives narrative/fundamental coverage and an explicit PM disposition: supporting evidence, contradictory evidence, catalysts, regime sensitivity, key risks and what would invalidate the signal.
- Narrative coverage is not the same as mandatory valuation. Do not automatically build fresh intrinsic models for all 14 Quant-union names. Full valuation is required for current incumbents where no usable estimate exists, genuinely interesting Quant/narrative candidates under consideration for rotation/initiation, and any security whose existing valuation is invalidated by a material trigger.
- Existing completed valuations are reused until a defined trigger requires refresh: material results/disclosure, price move, capital structure, regulation, cost of capital, business mix, thesis change or review-date expiry. Always state why a valuation is reused or refreshed.
- Portfolio compilation must cover incumbents and selected candidates. Do not substitute an external LLM's idea (e.g. FLOT/Sovcomflot) for analysis of the other securities surfaced by Quant. External ideas are inputs to challenge, not PM-owned theses by default.
- Owner-approved working allocation on 2026-12-25: SBER 3.5%, TATN 2.5%, YDEX 0%, SBMM 94%, derivatives 0%. YDEX's 2.0% allocation is fully transferred to SBMM. This is the agent's accepted allocation state, not broker-order confirmation.


## 8. Autonomous tool orchestration — owner-approved 2026-12-25
- Portfolio PM owns the decision to REUSE, RUN NOW, REQUEST EXECUTION, DEFER or mark NOT NEEDED for each material analytical tool. It must not passively wait for a report to appear in GitHub.
- GitHub is a versioned evidence store and hand-off channel, not a scheduler or a prerequisite for deciding to request a run. Missing/stale required Quant evidence is a trigger to obtain it, not a justification for news-only analysis or default HOLD.
- Dataset refreshers may be scheduled after safety/runtime validation. Analytical signal/model tools remain PM-triggered; a data refresh does not automatically require every downstream tool.
- When local execution is required, PM must provide a verified command, working directory, expected output paths, source cutoff and validation steps. It must not invent entrypoints or claim execution it cannot perform.
- A HOLD decision remains valid when evidence supports it, but not when the PM has silently skipped a required tool. Three consecutive full PM cycles without allocation change trigger a Stagnation Audit, not a forced trade.
- First live test: begin without a newly generated Quant report; inspect available evidence, establish source freshness, independently decide whether to reuse or request a new RS/Ridge run, and record why. The test evaluates the tool decision, not whether the portfolio changes.


## 9. Live PM-cycle test — 2026-12-25

- Owner-reported daily returns: portfolio +0.14%, SBMM +0.11%, SBMX +1.55%. Across nine matched non-contiguous observations (14–17 and 21–25 Dec; 18.12 missing), compounded returns are portfolio +0.4707%, SBMM +0.3806%, SBMX +2.3735%. These are descriptive short-window results only; MCFTR 25.12 return was not independently verified.
- The latest committed RS/Ridge report is dated 24.12 and its data cutoff is 24.12. MOEX traded on 25.12, so the existing Quant snapshot is stale for the 25.12 full-cycle gate. This is not a HOLD justification.
- The dataset refresher's documented cutoff is the machine calendar yesterday. Running it on 25.12 would only fetch through 24.12. Therefore the correct action is to request the verified local refresh and RS/Ridge run on 26.12, when the refresher can include the 25.12 session. No local execution interface or GitHub Actions dispatch capability was available in this PM session; no run is claimed.
- Required local sequence from repository root: `python scripts/dataset/fresh/refresh_pipeline.py`, inspect `data/interim/fresh/refresh_summary.json` and `refresh_errors.csv`, verify adjusted SQLite and PIT TOP50 both include 2026-12-25, then `python scripts/tools/01_rs_ru_stocks/run.py`. Commit/push only `docs/tools/rs_ru_stocks/latest.md`; keep JSON/history and refreshed datasets local.
- Full PM allocation decision remains blocked pending the refreshed Quant result. The 24.12 union of 14 names is retained only as a provisional coverage universe, not represented as the latest valid selector. Once refreshed output arrives, narrative-scan every selected ticker, review incumbents, value only interesting candidates and triggered incumbents, then compile risk/allocation. No trade or allocation change is made by this test.


## 10. Full PM cycle with refreshed Quant — 2026-12-25
- Owner supplied portfolio +0.14%, SBMM +0.11%, SBMX +1.55%. Across nine matched non-contiguous observations (14–17 and 21–25 Dec; 18.12 missing), compounded results are portfolio +0.4707%, SBMM +0.3806%, SBMX +2.3735%. MCFTR 25.12 return not supplied/verified; no false matched comparison.
- Fresh Quant report `docs/tools/rs_ru_stocks/latest.md` is signal/data date 2026-12-25, generated 18:49:34 UTC, PIT TOP50 50 valid series, 49 model candidates, overall HEALTHY. Ridge `ridge-b-h20-f79c6ec71bf5`, 151,101 training rows, last matured label 24.12. Historical OOS bar remains 11.11 (44 days old), so healthy current selector status is not fresh absolute-return validation.
- Current union: CNRU, FESH, LKOH, SIBN, FLOT, TATN, DOMRF, HYDR, POSI, SBER, ROSN, NVTK, OZON, GAZP. FESH is new; HEAD has exited. Every one of the 14 received narrative review and a PM disposition in CURRENT_STATE.
- The previous 24.12 Quant universe and 25.12 "stale Quant gate" conclusion are superseded. Do not carry HEAD forward or omit FESH.
- Existing SBER/TATN/LKOH valuations reused; no trigger justified a blind refresh. New selective valuation queue: DOMRF, SIBN, ROSN, OZON, CNRU. FESH remains under watch pending full group financials and shipping/logistics inputs. This queue is not an allocation recommendation.
- Allocation unchanged: SBER 3.5%, TATN 2.5%, SBMM 94%, YDEX 0%, derivatives 0%. No new BUY/ADD. This is a bounded evidence-based HOLD, not a missing-tool default.


## 11. Corrected valuation and benchmark audit — 2026-12-25
- The 25.12 PM pass was correctly rejected as incomplete: it named DOMRF, SIBN, ROSN, OZON and CNRU as candidates for valuation without doing the work. The queue is now closed with independent scenario models or explicit not-estimable boundaries in CURRENT_STATE. No candidate remains as an unowned future task.
- MCFTR source correction: the public daily history contains 18.12.2026 (−1.027% calculated from index closes 6,472.72 to 6,406.23). The missing input is the owner's portfolio/SBMM/SBMX return for 18.12, not MCFTR. The latest retrieved MCFTR close is 6,422.15 on 24.12; no 25.12 MCFTR close was present in the retrieved series. MOEX defines MCFTR as gross total return including reinvested dividends and publishes it daily.
- MCFTR HWM correction: historical maximum 8,244 on 25.02.2025; 24.12.2026 close 6,422.15 gives approximately −22.10% drawdown. The former −17.37% was measured against the 52-week high 7,772.47, not the preceding all-time HWM. The −15% accumulated-drawdown flag is active. Portfolio tail MDD cannot be measured from the available short portfolio series because daily portfolio returns from the February 2025 peak are not in the current record.
- Eight common daily observations (14–17 and 21–24 Dec; 18.12 omitted because owner returns are missing; 25.12 omitted because MCFTR was not yet published): portfolio +0.3303%, SBMM +0.2703%, SBMX +0.8109%, MCFTR +0.1462%. Portfolio excess: +0.060 pp vs SBMM, +0.184 pp vs MCFTR, −0.481 pp vs SBMX. This is descriptive only, not skill evidence. On the nine owner-reported sessions through 25.12, portfolio +0.4707%, SBMM +0.3806%, SBMX +2.3735%.
- For the eight common observations, Sharpe (r=0, 252) is portfolio 8.42, SBMM 103.52, SBMX 1.40, MCFTR 0.30; observed MDD is −0.09%, 0.00%, −3.12%, −3.73%, respectively. These are tiny-sample diagnostics only; SBMM Sharpe is unstable because volatility is close to zero. Portfolio 18.12 is the only missing owner return needed to complete 14–24 portfolio-vs-MCFTR comparison. If that return exceeded approximately −1.209%, portfolio would still have outperformed MCFTR over the interval; exact result must wait for the owner value.
- Durable process correction: (1) MCFTR must be retrieved as a standard benchmark input every full PM pass, not left to owner supply; (2) distinguish benchmark-data gaps from portfolio-data gaps; (3) use MCFTR as primary market reference per Governance, with SBMX/SBMM as secondary references; (4) compute observed-window Sharpe/MDD from supplied daily returns and label sample limitations, rather than calling all metrics unavailable; (5) never write “candidate for valuation” as the end-state of a full PM pass.
- Valuation conclusions: DOMRF ER steady-state cross-check RUB1,740/2,498/3,185 vs RUB2,130 market price; best candidate but capital adequacy 12.8% vs 11.5% minimum and Bear/Base −18%/+17% make margin of safety insufficient for ADD in current tail regime. SIBN FCFF cross-check RUB41/453/939 vs RUB484.25; current price implies normalized FCFF ~RUB470bn and cash-conversion uncertainty remains. ROSN FCFF cross-check RUB0/256/613 vs RUB312.10; current price implies ~RUB1.03tn FCFF, close to annualized 9M adjusted FCF. CNRU staged DCF RUB290/499/839 vs RUB852.60; price exceeds Bull case. CNRU 9M OCF was RUB3.671bn, capex RUB0.243bn and lease-principal repayment RUB0.034bn; annualized OCF less capex ~RUB4.57bn, while reverse valuation requires ~RUB6bn FCFF. OZON SOTP component screen RUB609/914/1,219bn before debt/holdco/regulatory-capital bridge; 9M OCF RUB560.4bn included RUB476.4bn working-capital inflow, largely client funds and marketplace liabilities; balance sheet includes RUB466.4bn leases, RUB120.8bn borrowings, RUB872.1bn cash and RUB1.032tn client funds. It is not a per-share value and is not actionable until segment bridge is reconciled.
- Reflection correction: the previous claim “portfolio slightly beats reserve but trails market proxy” was underspecified. Portfolio beat MCFTR on the eight common sessions but lagged SBMX. The 25.12 daily return beat SBMM and lagged SBMX; MCFTR 25.12 was not yet available. Benchmark roles must be stated explicitly.
- Allocation conclusion: no new BUY/ADD recommended after completing the queue. This is not a blanket HOLD: CNRU is above Bull value; SIBN/ROSN lack a cash-flow margin of safety; OZON equity bridge is incomplete; DOMRF has the strongest valuation but insufficient risk-adjusted margin in the active MCFTR drawdown regime and adds bank-factor concentration alongside SBER. The operational owner-approved allocation remains SBER 3.5%, TATN 2.5%, YDEX 0%, SBMM 94%, derivatives 0%; the owner has NOT ACCEPTED this PM pass/allocation recommendation, and no trade was executed.
- 30% CAGR objective is not compatible with a 94% reserve allocation as a base-case expectation. This pass does not solve that strategic conflict by forcing a low-conviction trade. The objective, dynamic MDD risk budget and equity allocation need to be assessed together on a longer evidence set.


## 12. Second MCFTR correction — 2026-12-25
- The prior section 11 correction was itself incomplete: it still treated 24.12 as the latest MCFTR date. Investing historical data now confirms 25.12.2026 close 6,490.26, +1.06% from 6,422.15 on 24.12. The earlier stale search result was not the full daily history. Do not mark 25.12 MCFTR as missing.
- Correct nine-session matched sample (14–17 and 21–25 Dec; 18.12 excluded only because owner portfolio/SBMM/SBMX returns are missing): portfolio +0.4707%, SBMM +0.3806%, MCFTR +1.2083%, SBMX +2.3735%. Relative result: portfolio +0.0901 pp vs SBMM, −0.7376 pp vs MCFTR, −1.9027 pp vs SBMX. The portfolio underperformed the primary market benchmark MCFTR and SBMX on this matched sample; it only modestly beat the reserve.
- Correct 25.12 daily comparison: portfolio +0.14%, SBMM +0.11%, MCFTR +1.06%, SBMX +1.55%. The portfolio lagged MCFTR by 0.92 pp and SBMX by 1.41 pp, while beating SBMM by 0.03 pp.
- Correct nine-observation Sharpe (r=0, 252): portfolio 10.39, SBMM 25.91, MCFTR 1.65, SBMX 3.44. Observed MDD: portfolio −0.09%, SBMM 0.00%, MCFTR −3.73%, SBMX −3.12%. All remain tiny-sample diagnostics, not evidence of stable skill or long-run risk.
- MCFTR compounds to +0.1687% from 14–25 Dec when all ten market sessions including 18.12 are included. Portfolio's 18.12 return is still missing. A portfolio return better than approximately −0.301% on 18.12 would preserve outperformance over the full 14–25 interval; a lower return would mean underperformance. Do not infer this missing return.
- The first corrected matched sample (eight sessions) and its conclusion that portfolio beat MCFTR are superseded. The correct matched sample contains nine sessions because MCFTR 25.12 is available.
- Durable control: always inspect the actual daily historical table through the requested end date, not just the quote-card timestamp or the first search result. Reconcile all benchmark dates against the owner-return dates before calculating matched compounding. The MCFTR row must be updated for 25.12 before PM reflection.

- HWM status as of the newly verified 25.12 close: 6,490.26 / 8,244 − 1 = approximately −21.27%. The −15% accumulated-drawdown flag remains active; update the level from 24.12 (−22.10%) to 25.12 (−21.27%) when reporting the current episode.


## 13. Independent Qwen audit and owner-directed reflection — 2026-12-26
- The external audit is evidence to test, not authority. Owner's telegraphic messages are distinguished from auditor commentary; accepted claims are recorded with counterarguments and limitations.
- Correct the regime-analysis failure: static “negative” labels hid the distinction between long-cycle drawdown, medium-term trend and short-term acceleration. Full cycles must compare these dimensions with the previous snapshot.
- Public RGBI was available and should have been checked without waiting for the owner's dataset. Main-session history around 25.12 shows a one-month decline (about −1.4% from 25.11) but a rebound from 107.42 on 21.12 to about 109.30 on 25.12 (+1.75%). The proposed positive 20-session T1 is therefore not met; the short-term turn is real. Never leave a public lead indicator “unknown” without a public-source check.
- Market context is mixed: MCFTR drawdown remains about −21.27%, while the last four sessions rose +3.27%; CBR held 14% and reported sticky inflation, but business sentiment and investment activity improved; ruble strengthened, while oil-export receipts and budget revenues weakened. “All bad” is not an adequate regime description.
- Factor correction: current portfolio energy exposure is TATN only. Other energy issuers are candidates, not holdings. DOMRF and SBER share some rate/credit/liquidity channels but have materially different mechanisms; DOMRF is housing/mortgage/developer-finance/state-policy sensitive.
- Payout/growth correction: one-stage ER/DDM must reconcile ROE, retention and payout. DOMRF g=4% contradicts a 50% target payout at ~20% ROE. SBER's 50% payout at 20% ROE implies near-term g≈10%; however neither 10% nor Qwen's 8% should be accepted automatically as perpetual terminal growth. Use a multi-stage fade toward long-run nominal growth and sustainable ROE.
- Exposure/selection arithmetic is valid only as an illustrative constant-weight decomposition. Because actual holdings/weights changed during the measured period, inferred +0.674pp equity-sleeve excess over MCFTR is not realized selection alpha. Keep the underexposure hypothesis, downgrade the numerical attribution until actual daily weights are recovered.
- MDD limits are portfolio path constraints, not maximum equity weights calculated from total-wipeout arithmetic. A single Bear-price scenario is not empirical MDD.
- SBMM +0.10–0.12% returns recur on Fridays in the public price series; the 25.12 print is not a unique anomaly. Do not annualize sparse, non-contiguous observations into a stable yield.
- TATN is Ridge #1 and RS #6, not universal TOP1. Sharpe remains a metric but does not choose between reserve and equity.
- Current PM recommendation after this audit is 8% equity (SBER 3.5%, TATN 4.5%), SBMM 92%, DOMRF/YDEX/derivatives 0%, pending owner acceptance. Only TATN receives a +2.0pp first tranche; SBER stays unchanged pending payout-consistent multi-stage valuation. This is a first transition tranche, not a confirmed positive-regime allocation. No trade is implied.
- Durable lesson: use public leading indicators, show level/direction/acceleration, explain what would trigger staged risk deployment before a fully positive macro regime, and define the later de-risking state. Do not confuse “within risk limits” with “optimal allocation”; do not confuse “not at the risk ceiling” with proof that more risk is warranted.
