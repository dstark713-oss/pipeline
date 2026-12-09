# Final Portfolio Construction — 2026-12-10

Status: final target construction reaffirmed by the user on 2026-12-10. This record corrects the prior erroneous SBER 5.0% state entry. User places orders manually; this is an allocation decision, not a claim that orders have filled.

## 1. Final target construction

### Russian spot / investment sleeve

| Instrument | Target weight of NAV | Role |
|---|---:|---|
| SBER | **7.5%** | Core Russian financial exposure; user-approved reduction from the initially proposed 10.0% |
| TATN | 5.0% | Oil/export exposure |
| YDEX | 2.5% | Growth/technology exposure |
| SBLB | 5.0% | OFZ bond exposure |
| SBMM | **80.0%** | Liquidity, collateral reserve and opportunity-cost anchor |
| **Spot + fund allocation** | **100.0%** | |

The investment sleeve is 20.0% NAV in SBER/TATN/YDEX/SBLB; 80.0% remains in SBMM. The SBER weight is 7.5%, not 5.0%. The original 10.0% proposal was judged too aggressive; 7.5% is the approved moderated size. Do not silently revert it to 5.0%.

### Speculative sleeve — futures overlay

| Instrument | Direction | Target gross notional |
|---|---|---:|
| SIBN-3.27 | Conditional LONG | **2.5% NAV** |
| DOMRF-3.27 | No trade | **0.0% NAV** |

Futures notional is an overlay and is **not** an additional cash allocation to be subtracted one-for-one from SBMM. Initial margin, variation-margin buffer, free collateral and stress loss must be checked separately. No futures position is represented as filled merely by this target decision.

## 2. Decision tree

### Gate 1 — Reconcile account state
- Read current broker holdings, NAV, open orders and futures positions.
- If the account still matches the last known but unconfirmed snapshot (SBER 5.0%, TATN 1.4%, SBLB 5.0%, SBMM 88.6%; no YDEX position recorded), indicative spot changes to reach target are:
  - SBER: +2.5 percentage points NAV;
  - TATN: +3.6 percentage points NAV;
  - YDEX: +2.5 percentage points NAV;
  - SBLB: no change;
  - SBMM: reduce by 8.6 percentage points NAV.
- If actual holdings differ, recalculate orders from actual NAV and positions. Never place the indicative deltas against an unverified account snapshot.

### Gate 2 — Investment sleeve
- SBER: target 7.5%. Do not increase to 10%; that was the initial aggressive proposal and was moderated by the user. Do not reduce to 5%; that was an erroneous later state-file value, not the final approved target.
- TATN: target 5.0%. Retain the approved exposure; compare incremental oil/export concentration against SIBN before adding more oil beta.
- YDEX: target 2.5%. Retain the smaller position; do not mechanically scale it to match larger holdings.
- SBLB: target 5.0%. Retain; do not cut solely to create room for a speculative trade when the macro thesis has not materially changed.
- SBMM: target residual 80.0%. It remains the liquidity and collateral anchor, not idle capital that must be deployed to meet a futures budget.

### Gate 3 — SIBN speculative entry
1. Is a fresh SIBN-3.27 quote and usable bid/ask depth available at execution?
   - No: do not enter; keep actual futures exposure at 0%.
   - Yes: continue.
2. Are current contract specification, broker initial margin, fees, account NAV, open positions and free collateral verified?
   - No: do not enter; do not infer contract count from the 9 Dec reference quote.
   - Yes: continue.
3. Does SIBN remain supported by the current RS/Ridge evidence and the fundamental/macro thesis?
   - No: cancel the candidate and reassess on the next valid data.
   - Yes: continue.
4. Is 2.5% NAV gross notional within portfolio concentration and stressed variation-margin capacity?
   - No: reduce size or do not trade.
   - Yes: conditional LONG SIBN-3.27 up to 2.5% NAV gross notional, using a limit order.
5. Review after 5 and 20 trading sessions, or earlier on a material oil, tax, FX, cash-flow, debt or signal deterioration. These are review triggers, not automatic stop orders. Standing no-stop-order rule remains in force.

### Gate 4 — DOMRF
- Current decision: 0.0% NAV, no trade.
- Do not short merely because rates and housing conditions are difficult; positive RS/Ridge evidence does not justify fading relative strength without a separate timing thesis.
- Reopen only if RS/Ridge remain compelling and evidence shows housing/project-finance conditions stabilizing or the rate headwind is already discounted.

### Gate 5 — Whole-portfolio risk
- Do not treat the proposed 50% futures capital budget as a notional quota.
- Keep the 80% SBMM reserve available for liquidity and margin resilience; release only the actual broker-required margin after stress review.
- No technical LR/R² trend filter is accepted. The user's experiment did not validate one. Use RS/Ridge as relative selectors together with macro, fundamental, market and price context.
- No order is placed by the agent. The user executes manually; actual fills and resulting holdings must be reconciled after execution.

## 3. Evidence and limits at this cutoff

- RS/Ridge report dated 2026-12-09: SIBN RS 240/60 rank 1 and Ridge B/H20 rank 2; DOMRF rank 4 and 6 respectively. Historical Ridge OOS monitor is stale (last observation 2024-10-10), so confidence is bounded.
- December 2026 Bank of Russia analyst survey (4–8 Dec): median 2027 average key-rate forecast 13.5%, revised upward by 0.7 percentage points; 2026 GDP growth forecast 0.7%. This supports caution toward rate-sensitive housing exposure.
- Latest verified MOEX futures snapshot in the research record is 2026-12-09, not a live execution quote. Contract depth, current broker GO, account NAV and current futures positions remain execution-time gates.
- The latest known holdings snapshot is historical and unconfirmed; the indicative deltas above are not executable instructions until reconciled.

## 4. Decision summary

**Target:** SBER 7.5%, TATN 5.0%, YDEX 2.5%, SBLB 5.0%, SBMM 80.0%; plus conditional SIBN-3.27 LONG up to 2.5% NAV gross notional; DOMRF 0.0%.

This corrects the prior canonical-state error that listed SBER at 5.0%. Preserve this target unless a later explicit user decision changes it.

## Sources
- RS/Ridge: `docs/tools/rs_ru_stocks/latest.md` (2026-12-09).
- Bank of Russia December 2026 macro survey: https://www.cbr.ru/eng/statistics/ddkp/mo_br/
- MOEX derivatives market data: https://www.moex.com/ru/derivatives/lastdata.aspx
- SIBN-3.27 contract: https://www.moex.com/ru/derivatives/futures-on-shares/soh7
