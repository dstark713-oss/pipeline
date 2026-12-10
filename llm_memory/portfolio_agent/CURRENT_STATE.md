# Portfolio Management Agent — Current State

Last updated: 2026-12-10 (risk sizing and accepted trade decisions)

## 1. Mandate

Manage one capital pool across:
- Russian spot: equities, bonds and ETFs. Investment-oriented, driven by business economics, valuation, macro and thesis horizon.
- Futures in the current speculative mandate: **Russian single-stock futures only**. Foreign indices, commodities, FX, crypto and broad non-Russian futures are outside the current trading scope. Speculative positions are driven by opportunity, timing and explicit risk sizing.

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

## 5. Latest portfolio and speculative decision — 2026-12-10

The accepted investment sleeve target following the user's latest approvals is:
- **SBER 7.5%**
- TATN 5.0% (hold, no add; reduction only if thesis/operational deterioration is confirmed)
- YDEX 2.5% (add accepted, target remains 2.5% until updated valuation and broker holdings reconcile)
- SBLB 2.5% (reduction accepted from previous 5.0% target)
- SBMM residual 82.5%

Latest reported broker snapshot remains historical/unconfirmed: SBER 5.0%, TATN 1.4%, SBLB 5.0%, SBMM 88.6%; YDEX not recorded in that snapshot. Reconcile actual holdings and NAV before exact quantities. Target changes are decisions, not confirmation of fills.

See `docs/portfolio/final_construction_2026-12-10.md` for the final target construction and complete decision tree. Latest user-approved speculative decisions and sizing proposal:
- SIBN speculative LONG: close/realize profit; target 0% after manual execution.
- ROSN LONG: 1.0% NAV gross notional starter, max 1.5% absent fresh evidence.
- POSI LONG: 0.75% NAV gross notional starter, max 1.0% absent fresh evidence.
- Aggregate speculative long futures overlay: 1.75% starter, 2.5% ceiling, gross notional not margin cash.
- DOMRF: 0%, no trade.
- User manually executes. Fresh quote, contract multiplier, NAV, broker GO, liquidity and margin buffer must be checked; no contract counts inferred without them.
- The December 2026 contracts are not preferred for a multi-session position because they approach expiry; March 2027 series are the intended candidates.

The 50% futures capital budget remains a budget, not a notional quota. Risk-sizing scenario ceilings and historical Russian crash corrections are documented in `docs/portfolio/risk_sizing_russian_crashes_2026-12-10.md`. Benchmark fitness is not certified: aligned NAV, external cash flows, futures positions and SBMX/SBMM total-return series are not available in the verified package.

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
- No technical trend indicator is currently accepted. The user's LR/R² experiment did not validate a usable trend signal; it is not a production tool, trade gate or confirmation rule. Do not substitute other technical indicators without explicit approval. Current PM decisions rely on RS/Ridge as relative selectors plus macro, fundamental, market and price context.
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
