# Meta-Agent Project Journal

Chronological record of project-level architecture, governance, model and portfolio process decisions. Scientific research chronology belongs to the Research Agent journal.

---

## 2026-11-29 — Investment sleeve retired; discretionary market layer approved

### User decision

- Retire the separate fundamental Investment Agent and its dedicated investment sleeve.
- Remove the strategic 50/50 capital split between investment and model portfolios.
- Portfolio decisions are now considered as a whole; no predetermined sleeve budget and no forced deployment. Cash is valid.
- Research Agent and research process remain unchanged.
- Add a discretionary market-analysis layer as a bridge to future portfolio allocation with validated research-model outputs.

### Discretionary workflow

1. ChatGPT scans narrative, information flow, macro/events and cross-market context across the approved futures universe; shortlist no more than five candidates.
2. Claude (LLM1) and Gemini (LLM2) independently analyze the same candidate packet, including context/chart evidence, catalysts, counter-narratives, scenarios, invalidation and uncertainty.
3. ChatGPT adjudicates the reasoning, identifies unsupported claims and disagreement, and compiles a draft allocation.
4. User reviews and critiques the draft.
5. ChatGPT produces final allocation after review.
6. Meta-Agent tracks reasoning, candidates, decision rationale, user interventions and subsequent outcomes.

### Initial futures Master Universe

Underlying assets (not individual contract ticker symbols):
- Russian market: IMOEX, RTS, RGBI.
- FX: CNY/RUB, USD/RUB, EUR/RUB.
- Global indices: S&P 500, Nasdaq-100.
- Metals: gold, silver.
- Energy: Brent, natural gas.
- Agriculture: coffee, cocoa.
- Crypto: BTC, ETH, SOL.
- WTI excluded at user's request due to contract cost and liquidity/order-book concerns.

Current liquidity, contract expiry, spread/depth, margin, session, roll risk and costs must be checked before sizing. The Master Universe is not a guarantee of current tradability.

### Model configuration

- Initial LLM1: Claude.
- Initial LLM2: Gemini.
- DeepSeek and Qwen are challengers, not ranked permanently.
- This is a working experimental assignment, not a claim about model superiority. Track observed quality and compare where evidence supports comparison.

### Meta-Agent responsibilities and boundary

- Research Agent owns hypotheses, methods, calculations, experiments, model development and scientific conclusions.
- Meta-Agent monitors research process, provenance, validation, model evidence and handoff quality; observes discretionary reasoning patterns; adjudicates LLM analysis; proposes allocation and updates evidence records.
- Disagreement is retained rather than resolved by vote. LLM consensus is not confidence evidence.
- Cash/abstention is allowed. No automatic execution or real-position changes. User approval remains mandatory.

This is an approved architecture/process change. It does not claim any new analysis or trading action has already occurred.

---

## 2026-11-27 — Conversational trading-agent chain retired

The former Aggressive Trading, Signal and Sizing conversational roles were retired in favor of a single Meta-Agent oversight layer, prioritizing substantive research over slow orchestration. Research model signals remain subject to evidence and validation. This earlier decision is superseded in portfolio architecture by the 2026-11-29 discretionary-layer update, while the Research Agent governance boundary remains intact.
