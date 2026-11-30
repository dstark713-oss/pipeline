# Meta-Agent Project Journal

Chronological record of project-level architecture, governance, model and portfolio process decisions. Scientific research chronology belongs to the Research Agent journal.

---

## 2026-11-30 — Four-model tactical review; IMOEXF limit order approved

### Process

- Completed the first four-model comparison using Claude, Gemini, DeepSeek and Qwen as independent inputs. ChatGPT adjudicated; model majority was not treated as evidence.
- Candidate set: IMOEX/MIX, Gold, Brent, Natural Gas and BTC.
- The working tactical horizon is 1–5 trading days, with reassessment rather than mandatory liquidation at day five.

### Model synthesis

- Claude: strongest conditional scenario and invalidation framing; relatively conservative on immediate entries.
- Gemini: concrete directional proposals and sizing, but sizing was not supported by transparent contract-level risk calculations.
- DeepSeek: valuable tactical challenger that broadened the opportunity set; several causal links and event claims required verification.
- Qwen: strongest portfolio/opportunity-cost framing in this round and introduced MIX Long as the leading candidate; relied heavily on an uncertain geopolitical catalyst and mixed the short tactical horizon with longer holding language.
- These are first-round qualitative observations, not a model leaderboard or performance evidence.

### Adjudication

- MIX Long became the preferred candidate due to local-market repricing optionality and a potentially distinct domestic catalyst, but the thesis remained conditional and not a confirmed trend reversal.
- Gold Short remained second-ranked but was not approved for entry in this decision.
- Brent, NG and BTC remained neutral; no positions were approved in those instruments.
- Qwen's proposed 30% MIX notional plus 15% Gold Short was rejected as too aggressive and insufficiently supported by transparent risk/contract calculations.

### User-approved discrete decision

- Instrument: IMOEX futures, referred to in the discussion as IMOEXF.
- Order: Buy Limit at 2320.
- Quantity: 1 contract.
- Approximate notional: 23,200 RUB at an index level near 2320, using the contract multiplier assumed in the discussion; approximate 15.5% of NAV based on the previously used but not independently reverified account-size assumption.
- User confirmed: limit order(s) are in the trading system. This is user-reported; neither live order status nor execution/fill has been independently checked.
- No stop orders are used. The previously discussed 2290 level is a thesis reassessment reference only, not an automatic stop or mandatory exit.
- No automatic averaging down, no second lower limit order and no chasing price if the limit does not fill.
- No automatic second contract / add-on approved.
- Further sizing requires verified current NAV, exact contract specification, current broker margin and explicit review.

### Governance correction: no-stop framework

- The user's portfolio process does not use stop orders.
- Do not silently introduce hard stops, stop-market/stop-limit orders, or calculate position sizing as if a stop guarantees maximum loss.
- Price levels may be used as thesis-review triggers, scenario boundaries or prompts for discretionary reassessment. They are not automatic execution instructions unless the user explicitly changes the policy.
- Risk must instead be discussed through position size, notional exposure, leverage, liquidity, gap/tail scenarios, portfolio drawdown limits and margin-call resilience.
- No-stop does not mean no risk management: thesis monitoring and discretionary portfolio-level risk review remain mandatory.
- Never describe a futures position's loss as capped by margin or by a thesis-review level.

### Important data caveats

- The exact current NAV and account holdings were not independently verified during this conversation.
- The approximate 15.5% NAV notional figure depends on a previously used account-size assumption and must not be treated as a verified ratio until recalculated from actual NAV.
- Contract multiplier, broker margin, current quote and order state must be verified before further changes.
- The user, not Meta-Agent, controls order entry and confirms actual placement.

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
- Meta-Agent monitors research process, provenance, validation, model evidence, discretionary reasoning patterns, adjudicates LLM analysis and proposes allocation.
- Disagreement is retained rather than resolved by vote. LLM consensus is not confidence evidence.
- Cash/abstention is allowed. No automatic execution or real-position changes. User approval remains mandatory.

This is an approved architecture/process change. It does not claim any new analysis or trading action has already occurred.

---

## 2026-11-27 — Conversational trading-agent chain retired

The former Aggressive Trading, Signal and Sizing conversational roles were retired in favor of a single Meta-Agent oversight layer, prioritizing substantive research over slow orchestration. Research model signals remain subject to evidence and validation. This earlier decision is superseded in portfolio architecture by the 2026-11-29 discretionary-layer update, while the Research Agent governance boundary remains intact.
