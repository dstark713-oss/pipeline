# Cumulative Decision Learning
Compact historical record. The current live state and latest full valuation matrix are in CURRENT_STATE.md. This file preserves durable decisions and corrections, not duplicate daily reports.

## 1. Portfolio baseline and key decisions
- 2026-12-14/16: portfolio restructured; accepted working allocation ultimately became SBER 3.5%, TATN 2.5%, YDEX 2.0%, SBMM 92.0%. Treat accepted allocation as executed working state; do not ask for broker confirmation.
- 2026-12-16 onward: new PM process, full Quant-union coverage and de-anchoring from prior weights.
- 2026-12-17 onward: HOLD repeatedly reaffirmed. Other spot/SBLB 0%; derivatives 0%.
- 2026-12-21: derivatives governance clarified. Separate Futures Agent may propose only; Portfolio PM retains whole-portfolio approval/rejection authority. No proposal is executable without contract, horizon, direction, entry/exit, stop/invalidation, size, notional, leverage, margin and stress loss.
- 2026-12-23: independent fundamental valuation approved. See VALUATION_FRAMEWORK.md.
- 2026-12-24: simplified live pseudo-RL Reward contract clarified; see Governance and CURRENT_STATE. SCIENCE-v1.0 frozen.

## 2. Recovered owner-reported daily performance
| Date | Portfolio | SBMM | SBMX | Reward |
|---|---:|---:|---:|---:|
| 14.12 | +0.03% | +0.04% | +0.81% | −0.78 pp |
| 15.12 | 0.00% | +0.03% | −0.07% | −0.03 pp |
| 16.12 | +0.13% | +0.03% | +0.49% | −0.36 pp |
| 17.12 | −0.04% | +0.03% | −1.28% | −0.07 pp |
| 18.12 | MISSING | MISSING | MISSING | MISSING |
| 21.12 | −0.05% | +0.04% | −1.86% | −0.09 pp |
| 22.12 | +0.14% | +0.03% | +1.74% | −1.60 pp |
| 23.12 | +0.12% | +0.04% | +1.19% | −1.07 pp |
| 24.12 | 0.00% | +0.03% | −0.16% | −0.03 pp |

The eight known observations are not a continuous complete return series because 18.12 is missing. Do not interpolate or present the observed-only metrics as a certified MDD/CAGR or target-compliance verdict.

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
