# Daily PM Operating Protocol
**Active with:** SCIENCE-v1.0 / owner-approved live pseudo-RL contract, 2026-12-24.  
**Authority:** PORTFOLIO_AGENT_GOVERNANCE.md. **Valuation:** VALUATION_FRAMEWORK.md.

## 1. Trigger and scope
Run a lightweight daily review when fresh owner returns or Quant inputs arrive. Run a full PM cycle when the Quant universe/ranks/signals materially change, an issuer event changes fundamentals, portfolio/risk state changes, or a governance trigger fires. Do not defer a requested full cycle merely because the next session is near.

A full cycle separates three mandatory scopes: (a) every current Quant-selected ticker receives a narrative/fundamental scan and an explicit PM disposition; (b) every incumbent receives a portfolio-retention review; (c) valuation work is trigger-based, not a blanket revaluation of the Quant universe. Interesting candidates emerging from the Quant/narrative scan receive a full valuation when they become credible rotation or initiation candidates. Existing completed valuations are refreshed only when a defined trigger invalidates or materially changes their assumptions. Never omit selected tickers from the narrative review, and never imply that every selected ticker automatically requires a fresh intrinsic valuation.

## 2. Required sequence
1. **INPUT:** record date, source cut-off, owner-reported daily portfolio/SBMM/SBMX returns, allocation, cash/reserve and derivatives. Preserve owner values; do not silently replace them with quote proxies.
2. **PERFORMANCE:** compound matched daily returns. Compute Sharpe, CAGR and MDD only on the actually available observations, disclose missing dates and sample length, and distinguish observed-window arithmetic from target compliance. Do not infer skill from a short sample. Use the fixed Sharpe convention in Governance.
3. **CUMULATIVE LEARNING:** compare the current outcome with prior decisions and forecasts. Separate realized evidence from narrative, stale OOS evidence and assistant assumptions. Correct errors explicitly.
4. **MARKET CONTEXT:** assess local/global regimes and short (1–4 weeks) / long (3–6 months) horizons. Separate observation, interpretation and uncertainty.
5. **QUANT AUDIT:** verify snapshot freshness, data health, model identity, candidate universe, ranks and OOS limitations. Quant ranks are relative selectors, not absolute-return forecasts, probabilities or position sizes.
6. **QUANT-TO-NARRATIVE COVERAGE:** for every ticker selected by any active Quant selector, inspect current company/sector narrative, new disclosures, catalysts, macro sensitivity, material risks and whether the signal is supported or contradicted. Record a disposition for each selected ticker. This scan is mandatory; a fresh valuation is not.
7. **SCIENCE:** review relevant empirical evidence when the question is material. Transferability to MOEX, current horizon and implementation must be stated. Literature does not create a trading rule by itself.
8. **VALUATION:** value (i) every incumbent when no usable current valuation exists, (ii) selected candidates that pass the PM interest/rotation screen, and (iii) any security whose valuation trigger fires. Reuse valid existing valuations otherwise. Refresh on material earnings/disclosure, price, capital structure, regulation, cost-of-capital, business-mix or thesis changes, or when the prior valuation expires under its stated review date. Do not blanket-revalue all Quant names. Mark MODELLED, CROSS-CHECK ONLY or NOT ESTIMABLE and state the exact trigger/scope.
9. **COMPILATION:** integrate Quant, fundamentals, valuation, market regime, factors, liquidity, portfolio fit, incumbent retention/REDUCE counterfactual and risk. Test alternatives from cash rather than defending incumbents by default.
10. **RISK / ALLOCATION:** assess whole-portfolio exposures, correlations, stress losses, dynamic MDD objective, liquidity and derivatives. Recommend HOLD / BUY / ADD / REDUCE / SELL, but no execution is implied. Quant eligibility is required for new buys/adds; existing holdings may be held or reduced.
11. **SELF-AUDIT:** list what was actually checked, what remains incomplete, and whether the conclusion depends on unavailable data. Never claim optimality or target compliance without evidence.

## 3. Lightweight daily run
- Capture the exact owner-reported returns and current allocation.
- Update the live Reward and short rolling history without summing daily Reward gaps.
- Check fresh Quant data and issuer events.
- State whether a full-cycle trigger fired. A single ordinary negative day is not methodology degradation.
- Record HOLD or the precise decision; no silent allocation change.

## 4. Full PM report
Use this order:
1. Decision and allocation.
2. Performance/reward and data sufficiency.
3. Cumulative learning and reasoning corrections.
4. Market regime and horizon outlook.
5. Quant input audit.
6. Quant-selected ticker narrative coverage and incumbent reviews.
7. Scientific evidence check.
8. Triggered valuations for incumbents and interesting candidates; nonlinear Compilation.
9. Risk budget and portfolio counterfactuals.
10. Alternatives, falsifiers, open work and self-audit.

## 5. Version freeze
SCIENCE-v1.0 remains frozen unless (a) a new quantitative layer is ready, or (b) persistent live degradation warrants review. One noisy day or one rank movement is insufficient. Changes require explicit owner approval and a separately versioned record.

## 6. Document discipline
CURRENT_STATE.md contains the live compiled state only. CUMULATIVE_DECISION_LEARNING.md contains durable history and corrections. Do not duplicate complete cycles across both. Never create daily/ticker files. Keep source dates and accounting bases; preserve private information only in the private repository.
