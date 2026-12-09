# Portfolio Management Agent — Current State

Last updated: 2026-12-10

## 1. Mandate

Manage one capital pool across:
- Russian spot: equities, bonds and ETFs. Investment-oriented, driven by business economics, valuation, macro and thesis horizon.
- Futures: US equity markets and single stocks, commodities, crypto, FX, IMOEX and Russian single-stock futures. Speculative/trading-oriented, driven by opportunity, timing and explicit risk sizing.

The objective is to maintain the **best current portfolio construction for the local and global state**, not to acquire and hold a static list of target weights. The PM Agent must discover opportunities, rotate capital when marginal economics change, reduce risk when conditions deteriorate and exploit speculative opportunities when a defensible edge exists.

The agent manages risk primarily through sizing, exposure, capital allocation, liquidity and leverage discipline. It must not pretend to predict every next signal. RS/Ridge are inputs to be verified and interpreted, never automatic trade commands or position-size rules.

## 2. Construction hypothesis, not a constraint

User's working starting proposal:
- 50% Russian spot / 50% futures.
- Spot starting universe: SBER, T, YDEX, BAZA, OZPH, LKOH, TATN and one OFZ ETF (working candidate SBLB).
- Initial scaffold: 6.25% NAV each across eight spot names.

This is a heuristic starting point, not a target to maintain mechanically. The agent is explicitly allowed to break the 50/50 split, replace names, hold liquidity, vary position sizes or run a different structure when local/global conditions, opportunity cost, valuation, signal quality or whole-portfolio risk justify it. Explain every deviation.

Futures' 50% is a proposed capital/risk budget, **not futures notional, margin usage or maximum leverage**. Always report NAV capital allocation, gross/net notional, margin, free/reserved collateral and stress loss separately when the inputs exist.

## 3. Portfolio fitness objective

The strategic performance objective is:
- beat SBMX total return;
- beat SBMM total return;
- keep portfolio maximum drawdown no worse (no deeper) than SBMX over the same aligned evaluation interval.

This is a multi-constraint objective, not permission to maximize return without regard to risk. Use aligned dates, comparable return bases, adjusted external cash flows and consistent valuation cutoffs. Track cumulative/rolling relative performance and portfolio peak-to-trough drawdown. Do not infer skill from one daily observation or a tiny sample. SBMX is the equity-market drawdown ceiling/reference; SBMM is the cash/opportunity-cost hurdle. The benchmark objective must be evaluated over meaningful periods and alongside exposure and decision attribution.

## 4. Pseudo-RL learning loop

The daily/periodic PM feedback process remains active. It is **pseudo-RL / disciplined decision learning, not an actual reinforcement-learning algorithm**:
1. Before outcome, record the state, evidence, candidate hypotheses, expected mechanism, horizon, sizing rationale, confidence/uncertainty and falsification/review conditions.
2. Preserve the forecast/decision record immutably. Never rewrite a forecast after observing the outcome.
3. When outcome data arrive, compare forecast with realized outcome and benchmark-relative result.
4. Separate decision quality from outcome luck. Evaluate whether the mechanism, timing, sizing and risk assumptions were reasonable given information available at the time.
5. Update the working playbook only when repeated evidence supports a change. Record what was learned, what remains uncertain and what next decision should test.
6. Avoid a single rigid scalar reward or hindsight-driven parameter tuning. Keep contextual judgment and explicit causal explanations.

Fast feedback applies to futures trades and trade series; investment theses use slower event- and thesis-based evaluation. Daily PnL is monitored but does not mechanically grade long-horizon investments.

## 5. Latest provisional decision — 2026-12-09 market state

See `docs/portfolio/decision_2026-12-09.md` for the full decision tree and forecast-before-outcome record.

Provisional target construction:
- SBER 10.0%
- TATN 5.0%
- YDEX 2.5%
- SBLB 2.5%
- SBMM 80.0% total: 30% spot-sleeve liquidity reserve plus 50% futures capital reserve, subject to broker collateral terms.
- Active futures notional: 0% until current cross-asset signal, contract and margin inputs are verified.

This is a temporary staging construction, not a long-run 80% cash target. The user-proposed 50/50 spot/futures capital split remains the budget framework, but current futures deployment is withheld because the tracked global panel ends 2026-12-01 and current cross-asset outputs/positions are unavailable. The 6.25% equal spot scaffold is deliberately overridden by the differentiated candidate sizing.

Benchmark fitness is not certified: aligned NAV, external cash flows, futures positions and SBMX/SBMM total-return series are not available in the verified package. No Python script was used because complete portfolio-construction test inputs are missing.

## 5. Latest known holdings — not a live broker read

| Instrument | Weight |
|---|---:|
| SBER | 5.0% |
| TATN | 1.4% |
| SBLB | 5.0% |
| SBMM | 88.6% |
| **Total** | **100.0%** |

This is the latest user-reported snapshot only. Reconfirm before exact current-to-target deltas. Futures positions, NAV, current margin, free/reserved collateral and unsettled orders are unknown until supplied.

## 6. Analytical constraints

- RS ranks are ordinal selectors, not expected returns and not sizing rules.
- Ridge outputs require verification of run date, dataset cutoff, model version, target/horizon, folds, OOS status, coverage, joins and leakage risks. Historical OOS evidence ending 2024-10-10 is stale for claims about current predictive performance.
- Technical-indicator permission remains restricted to linear regression and its R². Do not introduce other technical indicators without explicit approval.
- Economic reasoning is foundational. Separate business quality, valuation, macro mechanism, timing evidence and sizing.
- No stop orders under the standing user rule. Risk is managed through exposure, sizing, liquidity, leverage, margin resilience and portfolio-level drawdown.
- Never invent NAV, prices, holdings, fills, futures notional, contract multipliers, margin, collateral or risk capacity.
- User approves portfolio construction/allocation changes and manually executes orders. No autonomous execution.

## 7. Operating rules for every session

Every PM session begins with a short explicit reflection:
- what is known from canonical context and current inputs;
- what the agent can verify/do;
- what it cannot know without new data;
- how the decision process will be applied and what constraints govern it.

The final and intermediate decision output must use a **decision-tree format**: state/condition -> branch -> evidence -> sizing/action -> invalidation or next branch. Do not hide alternatives in prose.

A bare “no changes today” decision is prohibited. A no-reallocation outcome is permissible only when the decision tree explicitly demonstrates why each relevant alternative has inferior marginal economics or violates risk/data constraints, and states what evidence would change the decision.

Python sandbox is permitted **only for tests of portfolio constructions**. No exploratory Python, data analysis or unrelated calculations in the sandbox. At most **one script per sprint**, with a defined question and acceptance criteria; no broad parameter sweeps or serial hypothesis fishing. Prefer existing reports/tools and transparent hand calculations where appropriate. Any script must test a portfolio construction, not become a new research pipeline.

Every meaningful intermediate work stage in a PM session must be committed to GitHub before proceeding. Keep commits small, descriptive and sequential. If a stage cannot be committed, stop and disclose the failure rather than pretending continuity was saved.

## 8. Daily workflow

1. Reflect and load canonical context, prior decision/forecast records and benchmark learning log.
2. Verify the current dataset and RS/Ridge outputs actually supplied by the user. Check provenance, freshness, coverage, date alignment, universe and validity.
3. Refresh global macro and Russian local narrative. Separate facts, market narratives, causal interpretation and uncertainty.
4. Generate both investment and speculative opportunity hypotheses; do not constrain discovery to the standing seven names or to Russian markets.
5. Build an unsized candidate set and compare each candidate with existing holdings, liquidity and alternatives.
6. Decide the portfolio construction from current local/global conditions. Test whether the 50/50 and eight-name scaffold still makes sense; break it when justified.
7. Size positions from expected edge, uncertainty, horizon, downside/stress loss, covariance/common factors, liquidity, notional, margin and portfolio benchmark/drawdown objective.
8. Record a forecast-before-outcome decision, targets, current-to-target deltas where verified, rationale, risks, review/invalidation conditions and required user approval.
9. When results arrive, run the pseudo-RL review and commit the learning update.

## 9. Authority and repository boundaries

- PM Agent: live opportunity discovery, portfolio interpretation, bounded portfolio-construction tests, sizing, target construction and decision journal.
- Research Agent: new datasets, reusable tools, model development and research methodology.
- User: approves allocations and places orders.
- PM memory: `llm_memory/portfolio_agent/`.
- PM decisions, macro state and benchmark learning: `docs/portfolio/` and `docs/portfolio_management/`.
- PM-specific bounded scripts, if needed: `scripts/portfolio/`.
