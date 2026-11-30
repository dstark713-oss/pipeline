# Meta-Agent — Discrete Decision Journal

Purpose: preserve individual portfolio decisions as auditable records, separate from the chronological project journal and model register. Record what was known, what was decided, what the user approved, what was actually executed (only when verified), and what later happened.

Status labels:
- **PROPOSED** — Meta-Agent recommendation, not user-approved.
- **APPROVED** — user explicitly accepted the decision.
- **ORDER_REPORTED** — user says an order was entered; not independently verified.
- **FILLED_REPORTED** — user reports execution/fill.
- **VERIFIED** — independently confirmed from a reliable execution/account source.
- **CLOSED_REPORTED / CLOSED_VERIFIED** — closed, with evidence level stated.

Never infer an order fill from an approved idea or an order-entry confirmation. Never convert a discretionary review level into an automatic stop.

---

## D-2026-11-30-01 — IMOEXF tactical long

**Decision date:** 2026-11-30  
**Decision horizon:** tactical, 1–5 trading days, with reassessment as conditions evolve  
**Status:** APPROVED + ORDER_REPORTED  
**Instrument:** IMOEX futures (`IMOEXF`, exact contract month not recorded in this decision entry)  
**Direction:** Long

### Context and candidate set

Four independent LLM analyses were reviewed: Claude, Gemini, DeepSeek and Qwen. Candidate assets were IMOEX/MIX, Gold, Brent, Natural Gas and BTC.

The adjudication ranked MIX Long first, Gold Short second but conditional, and left Brent, NG and BTC neutral. The decision was not made by majority vote.

### Thesis

A tactical long in the Russian equity index offers potential local repricing optionality from domestic monetary conditions and a possible improvement in the negotiation backdrop. The chart context showed consolidation after a decline, not a confirmed trend reversal. The thesis is conditional, not a claim that the market has entered a new uptrend.

### Approved order instruction

- Buy Limit: **2320**
- Quantity: **1 contract**
- User subsequently confirmed that the limit order(s) were entered in the trading system.
- Order status and fill are **not independently verified**.
- Approximate notional discussed: **23,200 RUB**, based on index level near 2320 and assumed multiplier 10.
- Approximate NAV notional discussed: **15.5%**, but the underlying NAV/account-size assumption was not independently verified in this record. Recalculate from actual NAV before any further sizing.

### Explicit portfolio constraints for this decision

- No stop orders. This is the user's operating rule.
- The 2290 level is a thesis reassessment reference only. It is not a stop, guaranteed exit, or instruction to submit an order.
- No automatic averaging down.
- No second lower limit order.
- No chasing price if the order is not filled.
- No automatic add-on or second contract approved.
- Gold Short, Brent, NG and BTC positions were not approved as part of this decision.

### Risk interpretation

Risk is not capped by a stop order. Monitor notional exposure, adverse price movement, futures variation margin, liquidity, gap risk, margin-call resilience and total portfolio drawdown. Do not equate initial margin with maximum loss.

### Reassessment triggers (not automatic orders)

- Sustained trade/close below the 2290 reference: reopen the thesis and decide whether to retain exposure.
- Recovery and acceptance above 2400: reassess upside and whether to continue holding.
- Approach to 2420: review profit-taking versus continuation.
- Material deterioration in negotiation conditions or domestic market fundamentals: immediate discretionary reassessment.

### Model observations attached to this decision

- Claude: clear conditional framing; cautious on entry.
- Gemini: explicit directional candidates, but sizing was not supported by transparent contract-level risk calculations.
- DeepSeek: useful tactical challenge; some causal links and event claims needed verification.
- Qwen: strong portfolio framing and candidate discovery (MIX Long); political catalyst and precise sizing remained insufficiently verified.

These are qualitative first-round observations, not predictive performance scores.

### Follow-up fields

To be completed only when evidence arrives:
- Exact contract month / ticker:
- Actual NAV at order time:
- Broker and exchange margin:
- Order ID / order status:
- Fill price and timestamp:
- Subsequent MAE / MFE:
- Exit or current position:
- Realized P&L and costs:
- Thesis outcome:
- Which model claims were useful or wrong in hindsight:
