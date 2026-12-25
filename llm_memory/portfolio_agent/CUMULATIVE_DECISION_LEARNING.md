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
The canonical exact daily return table is in CURRENT_STATE.md. Eight owner-reported sessions are recovered (14–17 and 21–24 Dec); 18.12 is missing. Do not duplicate the table here, interpolate the gap, or treat old max-benchmark Reward values as the current live pseudo-RL Reward.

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
