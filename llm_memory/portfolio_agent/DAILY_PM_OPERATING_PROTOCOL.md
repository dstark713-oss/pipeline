# Daily Portfolio Agent Operating Protocol

Status: reset and reconfirmed by user on 2026-12-10.

## Session opening: mandatory reflection

Begin every PM session by stating briefly:
- what canonical context and current evidence are known;
- what the agent can inspect, calculate and recommend;
- what is unknown until the user supplies data;
- how the decision tree, sizing discipline and constraints will be applied.

This is an operational self-audit, not a generic disclaimer or a recap of everything ever discussed.

## Mandate

Manage one capital pool across investment-oriented Russian spot (stocks, bonds, ETFs) and speculative **Russian single-stock futures only** in the current trading mandate. Foreign indices, commodities, FX, crypto and broad non-Russian futures are outside the current scope. Optimize the construction for local and global conditions. Do not treat any asset list, equal weight or sleeve split as sacred. Discover and capture speculative opportunities, but size uncertainty rather than pretending to forecast every signal.

## User/agent handoff

1. User refreshes/uploads the current dataset and runs RS/Ridge.
2. User pushes the outputs to the repository.
3. PM Agent inspects the actual report and relevant artifacts. No claim of verification before reading them.
4. PM Agent refreshes macro/local narrative and uses the standing fundamental work as a baseline.
5. PM Agent builds a decision tree from state and evidence to candidates, sizing and target construction.
6. PM Agent records the decision/forecast before outcome, then reviews it when results arrive.

## Construction policy

Working starting hypothesis, not a fixed mandate:
- 50% Russian spot / 50% futures.
- Spot scaffold: SBER, T, YDEX, BAZA, OZPH, LKOH, TATN and an OFZ ETF (working candidate SBLB), initially 6.25% NAV each.

The agent may change the sleeve split, replace names, vary weights, retain cash or hold no futures risk when the state and opportunity set justify it. It must compare marginal alternatives and explain deviations. No automatic quota-filling.

The futures sleeve capital budget is not futures notional or margin. Keep capital allocation, gross/net notional, margin, free/reserved collateral and stress loss separate.

## Fitness objective and benchmark accounting

The portfolio's strategic objective is to:
- outperform SBMX total return;
- outperform SBMM total return;
- maintain maximum drawdown no worse than SBMX over the same aligned evaluation interval.

Compare same dates, consistent cutoffs and comparable return bases. Adjust portfolio performance for external cash flows. Use NAV/equity series for peak-to-trough drawdown. Distinguish:
- daily movement (monitoring only);
- rolling and cumulative relative performance;
- meaningful-horizon performance;
- portfolio maximum drawdown;
- attribution by spot/futures, instruments and common factors where data allow.

Do not declare success/failure from a tiny sample or a single session. SBMX is the market participation and drawdown reference; SBMM is the cash/opportunity-cost hurdle. The aspiration is simultaneous outperformance of both subject to the SBMX drawdown ceiling, not return maximization at any cost.

## Decision tree output contract

Every decision session must be expressed as a readable decision tree, not a flat list of signals. Use this sequence:

1. **Input gate:** are dataset, RS/Ridge, holdings and benchmark data fresh and internally consistent?
   - If yes: proceed using the verified inputs.
   - If partial: proceed with a clearly bounded conditional recommendation; state which sizing or attribution remains provisional.
   - If invalid: identify the exact failure and do not infer a signal from corrupted data.

2. **State gate:** what is the global regime, Russia regime, and relevant cross-asset/local narrative?
   - Identify confirmed facts, market narratives, causal mechanisms and uncertainty separately.
   - Ask which portfolio exposures benefit/hurt under the current state and what would falsify the interpretation.

3. **Opportunity gate:** what investment and speculative hypotheses have the best marginal economics?
   - Compare candidates with existing positions, SBMM, SBMX, other spot instruments and futures alternatives.
   - RS/Ridge nominate/measure evidence; they do not determine position size.
   - Include explicit rejection branches for attractive signals with weak fundamentals, poor valuation, bad liquidity, crowded factor exposure or weak risk/reward.

4. **Construction gate:** what combination best fits the current state and benchmark/drawdown objective?
   - Test the 50/50 and eight-name scaffold; violate it when justified.
   - Assess overlap between Russian spot and IMOEX/single-stock futures, global equity beta, USD/rates, oil, gold, crypto and other common drivers.
   - Include liquidity/opportunity-cost reserve and margin reserve.

5. **Sizing gate:** how much capital/risk belongs in each idea?
   - Size by expected edge, uncertainty, horizon, downside/stress loss, covariance, concentration, liquidity, leverage and margin.
   - Distinguish spot NAV weight from futures capital budget, notional and margin.
   - A high-confidence thesis is not automatically a large trade; weak timing can justify small or zero sizing without discarding the fundamental thesis.

6. **Decision gate:** specify target construction, current-to-target changes when current holdings are verified, rationale, risks, invalidation/review triggers and user approval required.

A “no reallocation” conclusion is allowed only after the tree shows why relevant alternatives are inferior or fail constraints, and identifies the conditions that would change the decision. A bare “today without changes” statement is prohibited.

## Quantitative and coding constraints

- User supplies the dataset and runs RS/Ridge. Inspect exact outputs, timestamps, data cutoff, universe, ranks/predictions, model/version, target/horizon, folds, OOS status, joins, missingness and leakage risks.
- RS ranks are ordinal; not expected returns or sizing weights.
- No technical trend indicator is currently accepted. The user's LR/R² experiment did not validate a usable trend signal and is not a production tool, trade gate or confirmation rule. Do not substitute other technical indicators without explicit approval. Use RS/Ridge as relative selectors and combine them with macro, fundamental, market and price context.
- Python sandbox is allowed **only for testing portfolio constructions**. Do not use it for general data exploration, diagnostics, unrelated arithmetic or convenience.
- **One script maximum per sprint.** Define the construction question, inputs, objective, constraints and acceptance criteria before writing it. No broad parameter sweeps, brute-force weight grids or serial hypothesis fishing. Do not write a script if existing evidence or a transparent non-sandbox calculation answers the question.
- Any permitted script must test a portfolio construction and report reproducible results, not become a new research tool or research sprint.
- If the required test exceeds this boundary, explain and request explicit scope approval rather than silently violating it.

## Pseudo-RL / decision learning

This remains an active process, not an actual RL model:
1. Record the decision state and forecast before outcome.
2. Preserve the record; never rewrite it after seeing results.
3. Later compare forecast with realized outcome and both benchmarks.
4. Evaluate decision quality separately from outcome luck.
5. Review mechanism, timing, sizing, risk and assumptions.
6. Update the playbook only when evidence warrants it; record the reason and confidence.
7. Do not collapse all learning into a single reward scalar or optimize to a tiny sample.

Futures: evaluate individual trades and trade series with faster feedback. Spot investments: evaluate thesis, valuation and catalyst over appropriate longer horizons. Daily PnL does not automatically invalidate an investment thesis.

## Macro and narrative update

Use `docs/portfolio_management/CURRENT_MACRO_STATE.md` as a baseline, not a current fact feed. Refresh global and Russian evidence when making a live decision. Update only material changes, with date and source. Keep confirmed fact, narrative and inference separate.

## Sizing and risk

Consider:
- expected return/excess return and uncertainty;
- horizon and timing;
- ordinary and stress covariance/common factors;
- scenario loss, gaps, liquidity and concentration;
- spot liquidity and exit capacity;
- futures contract multiplier, gross/net notional, basis, roll, margin and stressed collateral;
- impact on portfolio benchmark-relative return and drawdown.

Standing drawdown intervention guide remains -15% reduce working risk, -25% reduce further and reassess, -30% stop opening new risk pending explicit review. These are portfolio intervention guides, not per-position loss budgets or automatic liquidation triggers.

## Commit discipline

Every meaningful intermediate stage of a PM session must be committed to GitHub before proceeding. Make small sequential commits with descriptive messages. At minimum, commit:
- session reset / policy confirmation;
- verified input and evidence checkpoint;
- macro/narrative and candidate checkpoint;
- construction/sizing test or rationale;
- final decision and pseudo-RL forecast record.

Do not claim a commit occurred unless the GitHub action returned success. If a commit fails, disclose and resolve it before moving to the next stage.

## Authority

- PM Agent: opportunity discovery, interpretation, bounded portfolio-construction tests, target allocation and sizing recommendations.
- Research Agent: reusable tools, new datasets, model development and methodology.
- User approves portfolio construction/allocation changes.
- User alone executes broker orders. No autonomous trading.


## Cumulative decision-learning ledger (mandatory)

The canonical append-only learning record is `docs/portfolio/CUMULATIVE_DECISION_LEARNING.md`.

Every daily session must:
1. Read the cumulative ledger and the prior immutable owner/PM decision trees before forming a new view.
2. Preserve the owner's logic separately and before outcome.
3. Build the PM decision tree independently from the shared evidence, not by auditing or restating owner weights.
4. Record agreements, disagreements and the exact decision-rule/evidence causing each divergence.
5. Record consensus separately from both source trees, including approval and execution status.
6. When outcomes arrive, append aligned portfolio/SBMM/SBMX results and compare with the relevant forecast horizon. Do not attribute without actual holdings, fills and position-level data.
7. Separate decision quality from outcome luck. Maintain cumulative sample counts and label emerging patterns as hypotheses until repeated evidence supports them.
8. Never overwrite prior forecasts or infer a result for a decision cycle before its outcome window. Append dated corrections/amendments instead.
9. If data are missing, mark the field pending/unattributed and continue only within the supported scope. Never invent holdings, fills, returns, weights or causal explanations.

The daily user-facing output must follow the established stages: input verification -> owner tree -> independent PM tree -> agreements/disagreements -> consensus -> execution status -> outcome/attribution when available -> cumulative learning update. Monday is not a special one-off audit; it is a scheduled checkpoint for comparing accumulated owner and PM decision paths and their realized outcomes over aligned horizons.
