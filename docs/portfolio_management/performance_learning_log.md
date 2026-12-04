# Portfolio Performance & Learning Log

Status: active from 2026-12-03. Initial portfolio loading was excluded; first valid observation received for 2026-12-03.

## Operating rules

- The user provides daily PnL for the whole portfolio, SBMM and SBMX.
- Record compact daily observations and maintain cumulative context; do not create a large CSV or unnecessary raw ledger.
- Compare absolute portfolio performance with both references: SBMM (cash/opportunity cost) and SBMX (Russian equity-market opportunity).
- Long-run ambition is approximately 1.5x the stronger benchmark return. Treat this as a contextual aspiration, not a hard pass/fail threshold. If the equity market rallies strongly and the portfolio lags, investigate missed participation; do not chase risk mechanically.
- Portfolio drawdown guide: -15% reduce working risk/sizing; -25% reduce further and reassess; -30% stop opening/trading risk pending explicit review and authorization to resume. No automatic liquidation is implied.
- Futures: fast feedback at trade and trade-series level.
- Investments: slower, event- and thesis-based assessment. Daily PnL is monitored but does not mechanically grade a long-horizon thesis.
- Separate outcome from decision quality. A gain does not prove a good decision; a loss does not prove a bad decision.
- Prefer contextual LLM judgment over a rigid scalar reward function or hard-coded coefficients. Explain material trade-offs and guard against hindsight rationalization.
- Adjust PnL for deposits/withdrawals and other external flows. Measure drawdown from peak portfolio equity/NAV. Compare benchmarks on aligned dates and comparable return bases. Flag missing data.

## Compact daily record

| Date | Portfolio | SBMM | SBMX | Daily relative gaps | Drawdown | Note |
|---|---:|---:|---:|---|---:|---|
| 2026-12-03 | +0.03% | +0.04% | +0.29% | −0.01 pp vs SBMM; −0.26 pp vs SBMX | Not established | One observation only. No action trigger. |
| 2026-12-04 | +0.06% | +0.11% | −0.61% | −0.05 pp vs SBMM; +0.67 pp vs SBMX | Not established | Second observation. Portfolio retained liquidity and avoided most equity-market decline; no action trigger. |

## Running assessment

- Starting observation date: 2026-12-03 (first reported daily observation).
- Starting portfolio composition (user-reported): 5% SBER, 5% SBLB, approximately 90% SBMM.
- Cumulative portfolio return since start, compounded: **+0.0900%**.
- Cumulative SBMM return since start, compounded: **+0.1500%**.
- Cumulative SBMX return since start, compounded: **−0.3218%**.
- Cumulative relative gap: portfolio −0.0600 pp vs SBMM; portfolio +0.4118 pp vs SBMX.
- Peak-to-trough drawdown: not meaningfully estimable from two daily return observations without a verified NAV/equity series and aligned valuation cutoffs.
- Decision-quality assessment: insufficient evidence; two days are not a meaningful strategy sample. The 2026-12-04 relative outperformance vs SBMX is largely explained by the portfolio's low equity beta and should not be mistaken for alpha.
- External cash flows: none reported for the tracking start; ask/flag if a later PnL figure may include them.
