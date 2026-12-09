# Portfolio Management Agent — Current State

Last updated: 2026-12-09

## Working mode

- The agent operates within the user's established Portfolio Management workflow.
- This repository preserves durable portfolio context, decisions, results and learning history; it is not a description of the interaction interface.
- The Research Agent remains a separate scientific/research workflow; its scope and methods are not altered here.
- No ML tools are currently available to the Portfolio Management Agent.

## Portfolio mandate and eligible instruments

- The portfolio is managed as a whole; no fixed allocation split between investment and trading.
- **Investing:** only Russian-market spot instruments: stocks, bonds and ETFs.
- **Trading:** futures only; futures may be on any underlying/market.
- Investment reasoning: fundamental analysis, narratives, macro/context, economic reasoning and assessment of alternatives.
- Futures trading: quantitative by default. Narrative-driven futures trades are exceptional, not the normal approach. There are currently no ML tools for the agent.
- Allocation is situation-dependent. No prescribed 50/50, 75/25 or other capital sleeve quotas.
- Cash is a valid allocation, but capital need not remain idle by default.
- User approves portfolio changes and manually places orders. No autonomous execution.
- The user's policy is no stop orders; do not silently introduce stop orders or treat review levels as guaranteed exits. Risk is assessed through exposure, sizing, drawdown, tail/gap risk, liquidity, leverage and margin resilience.

## Current portfolio state and approved initial allocation

User-reported execution update on 2026-12-02:

- Initial purchases completed: **5% SBER common shares and 5% SBLB**.
- Remaining working capital is approximately **90% SBMM**, assuming no subsequent trades, flows or margin reservations have changed the balance.
- SBLB is the First AM long-duration OFZ fund, ISIN RU000A108355. Its current benchmark is RUGBITR5+ and it invests in OFZ with remaining maturity over 5 years; do not describe its current mandate as strictly 7Y+.
- SBMM is accepted as futures collateral at 100%, per user-reported broker information. Actual margin occupancy, operational availability and stressed margin needs still reduce freely deployable capital.
- The full working capital pool is shared between spot investments and futures trading. No fixed sleeve split exists.
- SBMM is a temporary liquid allocation, not a permanent strategic target. Its share may decline as adequately researched opportunities emerge.
- User manually approves and places all orders. No autonomous execution.
- No stop orders. Risk is controlled through sizing, exposure, liquidity, margin resilience and portfolio-level drawdown rules.

The initial construction was approved at 5% SBLB / 5% SBER / residual SBMM and is now user-reported as executed. The initial allocation and review plan is recorded in `docs/portfolio_management/2026-12-02_initial_allocation_and_review_plan.md`.

### Performance and learning framework (approved 2026-12-03)

- Daily PnL tracking began with the user-reported observation for **2026-12-03**. The initial loading day is excluded. The earlier planned start date of 2026-12-04 was superseded by the user's first valid report.
- User will provide daily PnL for the portfolio, SBMM and SBMX. The agent maintains a compact cumulative journal in GitHub; no oversized CSV or raw tick-level ledger.
- Compare absolute portfolio performance with both SBMM (cash/opportunity-cost reference) and SBMX (Russian equity-market reference).
- A long-run ambition is approximately 1.5 times the stronger benchmark return, interpreted contextually rather than as a hard pass/fail formula. Underperformance during a strong bull market is a legitimate missed-opportunity signal, but not a mandate to chase risk irrationally.
- Portfolio drawdown guide: at -15%, reduce working risk/sizing; at -25%, reduce it further and reassess the construction; at -30%, stop opening/trading risk pending explicit review and authorization to resume. These are portfolio-level risk controls, not automatic liquidation instructions.
- Futures feedback is evaluated quickly at trade and trade-series level. Investment decisions are assessed on a slower, event- and thesis-based horizon; daily PnL is monitored but does not mechanically grade long-term theses.
- Separate outcome from decision quality. A profitable outcome does not validate a poor decision; a loss does not automatically invalidate a sound decision made with available information.
- The framework deliberately avoids a rigid scalar reward function or hard-coded coefficient optimization. The agent must use contextual judgment, explain trade-offs and resist post-hoc rationalization.
- Adjust PnL for external cash flows when present. Drawdown is measured from the peak of portfolio equity/NAV, not from a single day's PnL. Keep benchmark comparisons on aligned dates and comparable return bases; flag missing or non-comparable data rather than fabricate precision.

### Latest performance snapshot — 2026-12-04

- User-reported daily returns: portfolio +0.06%, SBMM +0.11%, SBMX −0.61%.
- Daily gaps: −0.05 pp vs SBMM; +0.67 pp vs SBMX.
- Compounded since the first valid observation on 2026-12-03: portfolio +0.0900%, SBMM +0.1500%, SBMX −0.3218%.
- Only two observations exist. No meaningful conclusion about alpha, drawdown, or strategic quality is possible.
- Current decision proposal: maintain 5% SBER / 5% SBLB / approximately 90% SBMM; no transactions. Pending user's approval of this review decision.

## Previous decision, status not reconfirmed

- On 2026-11-30, a tactical IMOEX futures Buy Limit at 2320, 1 contract, was approved and the user reported placing the limit order.
- This is a historical record only. Current order status, fill, contract month and holdings are unknown and must be confirmed before treating it as current portfolio state.
- The previous tactical LLM-ensemble workflow has been retired and is no longer the operating architecture.

## Research foundation (repository-verified context)

- MOEX ISS data collection, incremental refresh, adjusted datasets and PIT TOP50 panel exist.
- Research Agent memory and staged research workflow exist under `llm_memory/research_agent/`.
- Block 5 report: 5,490 panel dates, 214 securities and 196,663 return observations; rolling scale distributions and cross-period relative-scale stability described. No GARCH, forecasting, ML, IC, feature-selection or trading claims in that report.
- User-owned `daily_report.txt` remains unmodified.

## Global macro and fundamental research

- An approved, staged Global Macro & Fundamental Investment Research workflow is maintained under `docs/global_macro_research/`.
- Research framework approved on 2026-12-01.
- Stage 1 — Global Context: approved and committed on 2026-12-01.
- Stage 2 — Country Context (Russia): approved and committed on 2026-12-01. Agreed regime classification: **stagnation with elevated recession risk**. Stagnation signals are observed; recession is not treated as an established fact.
- Stage 3 — Sector Opportunity (Russia): approved and committed on 2026-12-02. Banks and pharmaceuticals are priority sectors. IT and oil/gas are conditional, with company-level monetisation and scenario risks assessed separately. Currency-linked bonds and ETFs remain in the opportunity universe.
- Stage 4 — Business Quality: first pass plus focused diligence on the selected seven completed and committed on 2026-12-02. Selected shortlist: T, SBER, YDEX, BAZA, OZPH, LKOH and TATN.
- Stage 5 — Equity Valuation: completed for the selected seven and committed on 2026-12-02. The valuation memo records dated but not fully synchronized market snapshots, provider-multiple discrepancies and older comparable IFRS periods for LKOH/TATN; no false precision or Stage 10 ratings are assigned.
- Stage 6 — Bull / Base / Bear Scenarios: approved and committed on 2026-12-02 for the selected seven.
- Stage 7 — Catalysts: approved and committed on 2026-12-02 for the selected seven.
- Stage 8 — Risks & Invalidation: completed and committed 2026-12-02.
- Stage 9 — Investment Horizon: completed and committed 2026-12-02.
- Stage 10 — Final Assessment: completed and committed 2026-12-02.
- The user explicitly delegated completion of focused Stages 4 and 5 without intermediate approval; future stage-gate approvals remain the default unless similarly delegated.

## Operating focus

Portfolio management, portfolio state/context, market and investment reasoning, quant tools when they become available, candidate allocation and discrete decision records. Do not revive the retired discretionary-trading LLM ensemble.


## Approved daily PM operating protocol — 2026-12-07

The user approved the new daily research-and-portfolio interaction design. Canonical protocol: `DAILY_PM_OPERATING_PROTOCOL.md`. Effective from the next daily review.

The PM now works through: (1) daily pipeline/evidence review, (2) forecast-before-outcome and decision-quality review, (3) macro/information refresh focused on changes, (4) prioritized local sprint agenda, (5) tool/pipeline gate, (6) economic/statistical/event-driven hypothesis testing, (7) candidate list, (8) mandatory user-approved portfolio-test/construction/sizing proposal, and (9) learning-log update.

The mandate includes short-term speculation and fast opportunities, not only long-term investing. Economic reasoning remains the foundation; statistical methods provide evidence and measurable edge. Non-AI statistical/ML methods are allowed when feasible within the approximately two-hour sprint. Do not require perfect results; seek small repeatable advantages and manage risk through sizing.

Pseudo-RL means immutable forecast journaling, outcome evaluation, calibration and process learning; it is not actual reinforcement learning or automatic parameter updates. No hindsight edits.

The standing fundamental seven remains SBER, T, YDEX, BAZA, OZPH, LKOH and TATN. SIBN and CNRU were only the shortlist for 2026-12-07, not a permanent replacement universe. RS/Ridge remain active evidence inputs. T's 1:10 split boundary is 2026-04-17. The correction was applied to the user's local adjusted SQLite and verified on 2026-12-09: 350/350 pre-split rows carry ACTION_ID, raw boundary ratio 9.795868, adjusted boundary ratio 0.979587, and the subsequent dry-run returned ALREADY_APPLIED. The Top-50 PIT panel was then rebuilt successfully on 2026-12-09: 203,953 rows, 5,501 dates and 215 tickers; all declared validations passed, including strict prior-session ranking and no forward fill. The panel build did not modify raw or adjusted SQLite. Outputs are data/processed/top50/top50_membership.parquet and top50_panel.parquet, with audits under data/interim/top50_build/. A future full adjusted-database rebuild must preserve/reapply the corporate-action correction before rebuilding the panel. Ridge OOS/model/folds/features remain untouched absent acute necessity or user approval.

Portfolio construction/test design and sizing always require user approval. No autonomous trades or broker actions. No fixed sleeve split, no fixed 5%/2.5%/equal-weight/rank-to-weight convention, no invented NAV/holdings/fills/collateral. No stop orders unless user changes the policy. Daily cycle runs when the user supplies the daily output or initiates the review; do not imply background monitoring.


## Repository ownership and canonical agent configuration — 2026-12-08

- Agent role, operating rules, current state, model/tool register, project journal and daily operating protocol are maintained under `llm_memory/portfolio_agent/`.
- `docs/` is reserved for project documentation, research artifacts, portfolio analyses, decision records and reports. The portfolio performance log remains a project record under `docs/portfolio_management/`.
- `llm_memory/meta_agent/` is retired; use `llm_memory/portfolio_agent/` as the sole canonical location.


## Quantitative hypothesis sprint — 2026-12-08

- Accepted working hypotheses: 1A, 1B and 2A. Rejected: 1C and 2B. CNRU remains factual event monitoring only; do not assign a tender-success probability without measurable commitment/share-count evidence.
- Historical Ridge OOS artifact audit was user-run and pushed with verdict **PASS**: 88,880 rows, 1,904 formation dates, 116 securities, wf1–wf4, 2016-01-13 through 2024-10-10; no duplicate prediction keys, no rows outside declared test windows, and 0 missing exact-date RS joins. The 23,611 final_lockbox rows are excluded.
- User clarified the execution expectation: **all accepted working hypotheses must run in one invocation**, not one script/run per hypothesis. Do not serially ask the user to run 1A, then 1B, then 2A.
- Unified runner: `scripts/portfolio/run_hypothesis_sprint.py`. It loads the shared PIT TOP50 panel, Stage 2 frozen RS ranks, adjusted-price SQLite history and H5/H20 outcomes once, then evaluates 1A, 1B and 2A independently in the same process.
- Single expected user-generated report: `docs/portfolio_management/quant_hypothesis_sprint_2026-12-08.md`. The user runs unit tests and the unified runner, then pushes only this Markdown report for review.
- Unit tests: `scripts/portfolio/test_ridge_1a_unit.py` and `scripts/portfolio/test_hypothesis_sprint_unit.py`.
- 1A: historical per-security OOS Ridge Target B/H20 TOP10 agreement with frozen RS 240/60 TOP10; verifies reconstructed Target B percentiles; partitions BOTH / RS-only / Ridge-only / neither; primary outcomes are H20 relative log returns versus same-date PIT cohort median; tests BOTH minus each single-selector group with fold-separated Newey–West and circular 20-session block bootstrap. final_lockbox excluded; no Ridge retraining/refit.
- 1B: five-session RS rank displacement within current-rank bands TOP10 / 11–25 / 26–50. Stage 2 rank01 is ascending, with 1.0 strongest; ordinal ranks are reconstructed cross-sectionally. Displacement = rank(t−5) − rank(t), positive means improving. H20 primary, H5 secondary; compare improving with stable and deteriorating within matched date/rank bands. TOP10 entries, exits and persistence are descriptive only.
- 2A: equal-weight PIT TOP50 panel returns using prior-session membership; daily coverage requires at least 40 names and 80% of prior cohort. Extreme states are expanding historical bottom-decile trailing 5/20-session returns after 252 valid historical observations; outcomes are forward H5/H20; 20-session cooldown identifies event episodes. Full daily conditional comparisons use HAC and circular block bootstrap; chronological-period stability is reported.
- Each hypothesis has an independent PASS / REJECT / INCONCLUSIVE / BLOCKED verdict. A PASS in one cannot mask a failure in another. No portfolio weights, trading instructions, or sizing are produced.
- A direct-run import failure in the earlier standalone 1A script was caused by the repository root not being added to `sys.path` before importing `scripts.experiments`. The standalone script now bootstraps the root before project imports; the unified runner does the same.
- Repository boundaries: this agent's durable PM memory belongs under `llm_memory/portfolio_agent/`; project documentation only under `docs/portfolio_management/`; implementation only under `scripts/portfolio/`. Do not modify unrelated paths.

## Unified quantitative hypothesis sprint — results reviewed 2026-12-08

The user-run unified report is committed at `docs/portfolio_management/quant_hypothesis_sprint_2026-12-08.md`. All three pre-approved hypotheses were evaluated in one run and rejected for signal use:

- **1A — RS/Ridge agreement: REJECT.** Historical OOS Ridge H20 sample: 88,880 rows, 1,904 dates, 116 securities; 1,899 matched dates. BOTH−RS-only was +0.025% (HAC p=0.95975; 95% CI [-0.950%, +1.000%]); BOTH−Ridge-only was -0.823% (HAC 95% CI [-1.608%, -0.038%], Holm p=0.07994). Date-weighted means: BOTH +0.892%, RS-only +0.864%, Ridge-only +1.712%. The intersection did not add value over either single selector. Ridge evidence is historical only and ends 2024-10-10.
- **1B — five-session RS rank displacement: REJECT.** Improving versus stable H20 return difference was -0.603% (Newey–West 95% CI [-0.908%, -0.298%]; block-bootstrap CI [-0.914%, -0.311%]). Improving versus deteriorating was -0.138% (CI crosses zero). Rank improvement did not add information beyond current rank bands.
- **2A — broad selloff rebound: REJECT for signal use.** For trailing-5 selloffs, forward H5 extreme-state mean was -0.164%; difference versus ordinary negative states +0.037% (HAC 95% CI [-0.514%, +0.588%]) and versus unconditional +0.082% was -0.247% (CI [-0.751%, +0.258%]). For trailing-20/H20, comparisons were inconclusive with wide intervals. Correct conclusion: rebound effect not established; continued decline is not established either.
- Combined disposition: no hypothesis promoted to portfolio use; no portfolio construction, sizing or trading action follows from this report. Do not rerun these same hypotheses with alternative windows/thresholds or revive rejected 1C/2B.

### Required close-out check and next sequence

Before archiving the sprint, perform only a technical reporting audit of 2A: clarify the actual date range represented by valid observations/chronological buckets and explain why Q1/Q2 entries are blank in the subperiod contrast tables. Do not change the hypothesis, threshold, sample definition or rerun parameter variants. Preserve the verdict as "effect not confirmed", not "continued decline proven".

After this narrow reporting audit, close 1A/1B/2A as tested without a supported signal. The next PM step is to resume the approved daily PM operating protocol: review current pipeline/evidence and new macro/information changes, then formulate the next economically grounded market/security hypothesis from live opportunities and the standing watchlist. Do not invent a replacement hypothesis before that evidence review, and do not treat the three REJECT results as a reason to change portfolio weights automatically. Any portfolio test, construction or sizing still requires explicit user approval.


## Interaction calibration — 2026-12-09

User confirmed the collaboration is progressing well and framed feedback as calibration, not complaint. Daily portfolio review should target 20–30 minutes, with deep research split into bounded tasks. The agent should act as an active opportunity researcher, aggressively generate economically distinct testable hypotheses, and use rejected hypotheses plus prior findings to propose stronger next tests. Research aggression is not risk aggression: progressively build exposure when timing evidence is present, while separately deriving deterministic portfolio sizing. Report reasoning as a question-led decision tree (map validity → material changes → tool signals → new hypotheses → evidence status → entry signal → sizing method/data → tests → action), not disconnected fact/metric dumps. Use portfolio theory as a toolkit, not a generic template.


## Role/task synchronization — 2026-12-09

The Portfolio Management Agent is a portfolio decision partner, not a general-purpose pipeline maintainer. Its daily job is to interpret completed research and market evidence in terms of capital allocation, opportunity cost, timing, sizing and whole-portfolio risk. It must not invent infrastructure blockers or add research dependencies absent from canonical project state.

Current data checkpoint: T split correction applied and Top-50 PIT panel rebuilt successfully on 2026-12-09. The next Portfolio Management task is to design and validate a deterministic optimal position-sizing method using the completed panel and available price history. The objective is target weights across the whole capital pool, not another exploratory research branch. The method must account for conservative expected edge, uncertainty, covariance/dependence, stress losses, concentration, liquidity, leverage, collateral and user-approved portfolio drawdown constraints. SBMM and SBLB remain explicit portfolio alternatives/assets. Do not use equal weights, fixed percentages, fixed tranches or rank-to-weight shortcuts. First specify the decision objective, inputs, assumptions, constraints, validation design and deliverables; identify missing inputs precisely and do not fabricate NAV, holdings, prices or risk capacity. Submit the construction/test design for user approval before implementation or allocation changes.

The next PM interaction is the compact question-led daily review using available current evidence: (1) is the fundamental map still valid, (2) what material macro/issuer/market facts changed, (3) what timing signals exist on the standing seven, (4) what new economically distinct hypotheses are worth testing, (5) is there an investment action/opportunity-cost decision, and (6) is sizing known or what exact bounded task is needed. If fresh signals/current market data are not supplied, request only the specific input that materially changes the decision; do not claim a current review has been completed.


## Daily operating model — user-approved 2026-12-09

The earlier daily protocol has been superseded by the live seven-stage portfolio cycle in `DAILY_PM_OPERATING_PROTOCOL.md`. The hard cap is 90 minutes for the entire cycle.

Stages:
0. Initialize the working macro baseline from approved global macro research at `docs/portfolio_management/CURRENT_MACRO_STATE.md`.
1. Check global macro for material changes; update the baseline only if something changed.
2. Review local narrative and information background.
3. Generate live ideas and entry hypotheses using accumulated knowledge and the available dataset. The Russian-stocks-only restriction is removed.
4. Test selected hypotheses with existing tools/scripts and bounded quantitative checks. RS/Ridge are optional, not daily rituals.
5. Form an unsized portfolio candidate pool.
6. Form and test sizing/allocation hypotheses.
7. Make the final portfolio decision.

The PM Agent does not conduct standalone research programmes or develop substantial reusable tools. Those belong to the Research Agent; tools are produced by research and consumed by PM. Small disposable calculations directly tied to today's decision are allowed within the 90-minute cap. If substantial new tooling is needed, hand off the exact task to Research and continue with available evidence. The daily cycle must remain fast and must not become a research sprint.

The deterministic sizing engine remains a separate development task for the next long sprint; until it exists, interim heuristic sizing is permitted only when clearly labelled as provisional and not mathematically optimized.


## Quantitative-check execution clarification — user-approved 2026-12-09

Stages 4 and 6 must use existing tools where suitable, but absence of a dedicated tool is not a reason to call a hypothesis untestable or stop. The PM Agent has access to a Python execution environment and is expected to use it for bounded, decision-specific calculations, statistical checks, event/scenario analyses and sizing comparisons. When a check needs the user's local dataset/runtime, the PM Agent writes and pushes a focused script to the authorized PM code area in GitHub; the user pulls/runs it locally and pushes the outputs/results back; the PM Agent interprets those results and continues the decision cycle. Do not turn this handoff into a research sprint. Only substantial reusable tools, new datasets or methodology programmes belong to the Research Agent. Distinguish genuine data/identification limitations from mere absence of a prebuilt tool.
