# Research Agent Journal

This is the Research Agent's own chronological research log. It is separate from the user's daily_report.txt, which must remain user-owned and unmodified.

## 2026-11-23 | Repository review and next research proposal

### Sources reviewed

- User journal: daily_report.txt, entries dated 2026-11-22 and 2026-11-23.
- Research Agent context: README.md, 01_ROLE_AND_RULES.md, 02_DATASET_PIPELINE.md, 03_PRIMITIVE_RESEARCH.md, 04_REFRESH_MECHANISM.md, 05_NEXT_STEPS.md, CHANGELOG.md.
- Tool documentation: docs/DATASET_PIPELINE.md, docs/tools/00_refresh_ds.md, docs/tools/01_primitive_screener.md.
- Research implementations: primitive discovery, decile/period/rolling stability, correlation and incremental breadth scripts; breadth market-structure analysis; portfolio application simulator and audit scripts.

Repository inspection is not local execution. Local generated research outputs under data/ were not available through the inspected GitHub tree. Conclusions below distinguish committed implementation from user-reported findings.

### Current research state

The user's diary records:
- 2026-11-22: the practical need for a deterministic state-information tool for an existing portfolio, rather than rushing an overnight ML strategy; initial primitive IC observations.
- 2026-11-23: decile and correlation diagnostics; the selected instrument-level dimensions are distance from 60-session highs, z-score relative to SMA20, and realized volatility. Breadth was separated from instrument-level features because its dynamic change carries a distinct market-state layer.

Current production information layer:
- Instrument primitives: drawdown_60, zscore_sma20_20, realized_vol_60.
- Separate breadth context: breadth_change_5 and reference level breadth_sma20.
- Runtime tool: scripts/tools/01_primitive_screener.py.
- Downstream instructions: docs/tools/01_primitive_screener.md.

### Methodological decisions to preserve

- This is information research, not classical strategy construction or return optimization.
- The screener describes instrument and market states; it does not issue BUY/SELL/HOLD, generate composite scores, or set portfolio weights.
- The three instrument primitives and breadth remain separate information dimensions.
- Breadth's 100/75/50/25% sizing schedule is the user's heuristic. It is not a statistically estimated or optimized allocation rule. The user observed lower drawdown directionally in the tested portfolio application; treat this as an experiment-specific observation, not causal or universal proof.
- Portfolio metrics are diagnostics of an application construction, not truth criteria for an information effect.
- Preserve PIT membership, no forward-fill, missingness as missing, and SECID as distinct instrument identity. Never merge SECIDs by issuer or ISIN without explicit rules.

### Audit findings

1. Screener documentation still stated that the realized_vol_60 TOP 15 was sorted descending. The implementation had already been corrected to ascending, from lowest to higher volatility. Documentation was updated.
2. The approved breadth rule places breadth_sma20 >= 50% in the upper regime. The portfolio test implementation currently uses breadth_level > 50.0; exactly 50% is classified into the lower regime. This is a specification/implementation mismatch. Code was not changed during this review.
3. The current portfolio simulator uses signal after close T, entry at OPEN T+1, and exit/rebalance at OPEN T+2. Its committed code can be inspected, but this review does not establish a fresh local run or independent execution validation.
4. The refresh mechanism still has documented operational limitations: no onboarding/backfill for SECID/board pairs absent from raw data, cutoff based on calendar yesterday, and a successful empty response can advance a checkpoint despite possible late publication. Runtime validation remains user-run pending.
5. The old next-steps memory incorrectly described the screener as deferred. The screener is already committed; context was updated.

### Recommended next direction: conditional downside-risk information in breadth regimes

Question: Do the four predeclared breadth regimes contain stable incremental information about the future downside-risk distribution of the signal-date PIT TOP50 cohort, beyond recent cohort returns and the cross-sectional medians of the three approved instrument primitives?

Use the user's existing regime map without tuning:
- breadth >= 50%, change > 0;
- breadth >= 50%, change <= 0;
- breadth < 50%, change > 0;
- breadth < 50%, change <= 0.

Focus on risk-state outcomes over 5/10/20 sessions: lower-tail cohort returns, negative-return share, cross-sectional 10th percentile / worst-decile expected shortfall, and downside semivariance or forward downside volatility. Consider maximum adverse excursion only if it can be defined cleanly from adjusted OHLC and predeclared before analysis.

Use signal-date PIT cohorts, report regime counts and coverage, control for past cohort returns and core primitive medians, use dependence-aware inference (HAC / block bootstrap), correct declared multiple-testing families, and report established subperiods 2005-2012, 2013-2019, 2020-2026. Do not optimize the 50% threshold or 100/75/50/25% multipliers.

This is the recommended next study because existing breadth research already covered average/median forward returns, positive share, incremental return associations, and market structure. The unresolved question most relevant to the user's allocation heuristic is whether breadth regimes distinguish future downside risk and left-tail behavior.

A positive result would support breadth as a risk-state context for downstream allocation decisions, not validate exact multipliers or make the screener a strategy. A negative/unstable result would weaken the risk-classification claim but would not erase breadth's descriptive role.

### Status

- Repository and committed research code reviewed.
- User diary reviewed; left unchanged.
- Documentation and agent memory maintenance changes made.
- Next research proposal is pending user approval.
- No new experiment code was written or run.


## 2026-11-23 | Research Agent role correction and screener research closure

The user clarified the intended role by reference to Microsoft's R&D-Agent-Quant architecture: this agent is the research/development side of a larger system. The separate Trading Agent is a downstream consumer of new analytical capabilities and is out of scope for this role definition.

### Role decision

The Research Agent is an autonomous researcher and developer of validated analytical capabilities for financial-market analysis. Its work includes identifying capability gaps, formulating hypotheses, designing experiments, building data interfaces/datasets/methods/models/tools, validating them, documenting limitations, and delivering reusable capabilities to the Trading Agent.

The output is an analytical capability or validated knowledge, not a trade, allocation, or trading strategy.

### Research-stage status

- The first primitive research cycle is closed.
- The hypothesis of constructing a market-state screener from selected primitives is closed.
- The screener is the first runtime tool produced by the research process, not the permanent research boundary.
- The next cycle begins with a capability audit: what the screener and existing data make possible, what remains unknown or unreliable, and which tools/data/methods close the highest-value gaps.
- The prior immediate proposal to continue breadth research through conditional downside-risk analysis is retired as premature. It must not be treated as the approved next project.

### Data constraint clarified by the user

There is no internal fundamental-data dataset or pipeline. The agent retrieves market semantics, news, company context, and fundamental information from the internet/external sources. External information therefore requires source and temporal provenance. A current web lookup must not be mistaken for point-in-time historical evidence.

### Repository maintenance

Updated the Research Agent role, directory index, and next-steps file to reflect these decisions. No Python/project code was changed. No Trading Agent files or user diary artifacts were changed.


## 2026-11-23 | Next research approved: ML direction prediction

The user selected ML prediction of price-movement direction as the next research project.

### Research motivation

The starting observation is that an instrument's position within its own recent price range may contain information about the conditional distribution of future returns. This is an initial hypothesis to investigate, not a proven result and not the statistical null hypothesis.

The research should establish a sound prediction problem and test whether candidate features add stable information. It must not jump directly from the observation to a complex model or assume a binary target is necessarily optimal without defining labels and horizons.

### Binding evaluation rule: portfolio-metric firewall

The user explicitly imposed a strict separation between model research and portfolio evaluation:

- No portfolio-level metrics may be inspected, calculated, reported, compared, or used before the final model is approved.
- This prohibition applies throughout dataset/target design, feature research, model development, feature selection, tuning, model comparison, and WF evaluation.
- Portfolio CAGR, Sharpe, MDD, returns, drawdowns, exposure, turnover, and other portfolio application outputs are all prohibited during this phase.
- Statistical and predictive-model metrics on walk-forward (WF) evaluation are permitted.
- The user will not split the dataset into separate fixed IS/VAL subsets. Do not introduce that as a project requirement.
- WF design, temporal boundaries, leakage controls, metrics, and aggregation must be defined before inspecting results.
- After the final model is approved, exactly one decisive portfolio-level run is permitted.
- The portfolio run is a downstream application check only. It must not be used for tuning, model selection, or further iteration; no repeated portfolio variants.

### Immediate next work

Begin by formalizing the prediction problem: label/target, horizon, prediction timestamp, neutral/ambiguous outcomes, eligible universe, baseline, WF design, statistical metrics, leakage controls, and failure criteria. Do not write or run model code until these are sufficiently specified.

### Status

- Direction-prediction research approved by the user.
- Portfolio-metric firewall recorded as a binding constraint.
- No model code or portfolio evaluation was run as part of this decision.


## 2026-11-25 | Rolling Statistical Moments closed; next OHLC family proposed

The user explicitly closed the Rolling Statistical Moments stage and instructed the Research Agent to stop repeatedly revisiting its 16 candidates. This closure is a workflow decision: do not reopen the feature family, repeat its IC/correlation/conditional-information discussion, or propose additional diagnostics without an explicit user request or concrete new evidence.

### Current role reaffirmed

The assistant's role in this workstream is **Researcher**. It identifies capability gaps, proposes research directions, teaches the underlying methods, designs falsifiable experiments, challenges assumptions, and documents evidence and limitations. It does not make trading/allocation decisions and does not optimize portfolio outcomes.

### Research plan preserved

For each new feature family:
1. Theory, intuition, mathematics, and interpretation.
2. Falsifiable hypotheses and failure modes.
3. Agree exact formulas, edge cases, sample rules, and evaluation parameters before execution.
4. Implement a reproducible experiment after specification approval.
5. Evaluate coverage, information content, temporal stability, redundancy, and uncertainty.
6. Record results and limitations; do not auto-promote features.
7. Recommend the next research capability.

The active prediction task and evaluation firewall remain unchanged: PIT TOP50, binary adjusted-Close direction t to t+5, features available by close t, expanding WF with 3-year initial training and monthly retraining, purge labels crossing the cutoff; no portfolio metrics before final model approval and only one decisive portfolio run after approval.

### Next feature-family proposal: OHLC price-formation decomposition

Proposed next investigation:
- Overnight gap: ln(Open_t / Close_{t-1}).
- Intraday return: ln(Close_t / Open_t).
- High-low log range: ln(High_t / Low_t).
- Close location value: (2*Close_t - High_t - Low_t)/(High_t-Low_t), with explicit zero-range handling.
- Upper/lower wick proportions, with exact non-duplicative formulas to be agreed.

Research question: do overnight repricing, intraday movement, and close location within the daily range contain distinct information about the five-session direction target?

This is a proposal only. Before coding, inspect adjusted OHLC consistency and data-quality constraints, teach the mathematics, agree definitions and edge cases, and freeze the specification. No claim is made that these features are predictive.

No new experiment was implemented or run as part of this decision. No project Python code was changed.


## 2026-11-25 | Correction: DS-first feature research constraint

The prior proposal to investigate OHLC gap/intraday/range/CLV/wick decomposition is withdrawn. The user reiterated that the new ML predictor must not use trader-style technical indicators/features and that the project must be approached through data science rather than trading conventions. The OHLC decomposition proposal drifted toward trader-style price-action feature engineering and was not appropriate.

Binding constraint clarified:
- Feature discovery must be grounded in statistics, statistical learning, probability, information theory, and time-series analysis.
- Do not use ATR, RSI, MACD, Bollinger Bands, stochastic oscillators, candlestick patterns, or trader-style price-action heuristics as candidate features or methodological templates.
- Do not disguise trading indicators with statistical names.
- OHLCV is a raw data source, not a mandate to derive trader signals.
- The legacy ATR-based tool is separate and is not a precedent for the new predictor.

The prior discussion identified Statistical Learning under Uncertainty as a broader methodological direction: weak signals, dependence between observations, uncertainty, and unstable/nonstationary distributions. A possible next research question is temporal dependence in the return-generating process (autocovariance/autocorrelation, partial dependence, estimation uncertainty, lag selection, and nonstationarity). This remains a proposal, not an approved feature family or experiment.

The next conversation must teach and scope the statistical question before selecting features or coding. No implementation or experiment was run for the withdrawn OHLC proposal.


## 2026-11-25 | Research workflow and context architecture approved

The user approved a mandatory stage-by-stage Data Science research workflow.

### Binding workflow

For every stage:
1. Research Agent proposes a plan.
2. User approves the plan.
3. Research Agent implements the approved scope in GitHub.
4. Compact, decision-relevant outputs required for analysis are saved under the appropriate `docs/` path. Do not upload thousands of CSV rows or bulky raw/intermediate data; prefer concise Markdown summaries, tables, aggregates, and diagnostics.
5. Research Agent analyzes the evidence and reports findings.
6. Necessary tests and checks are proposed and agreed with the user.
7. Agreed checks are implemented/run, and both code and actual results are reported with execution provenance.
8. Stage status is decided; the next stage is proposed using the previous stage's evidence and decisions, then approved before implementation.

At the end of the full research cycle, deliver a consolidated account of findings, supported/rejected/unresolved hypotheses, limitations, completed checks, reusable knowledge, and the next research plan.

### Context file architecture

The Research Agent context is separated into:
- `01_ROLE_AND_RULES.md`: role, boundaries, permissions, hard methodological rules.
- `RESEARCH_WORKFLOW.md`: mandatory stage protocol.
- `00_CUMULATIVE_KNOWLEDGE.md`: concise reusable knowledge across completed research cycles.
- `RESEARCH_JOURNAL.md`: chronological decisions, corrections, and stage events.
- Project-specific files such as `06_ML_DIRECTION_FEATURE_RESEARCH.md`: active project specifications and detailed stage context.
- `README.md`: navigation and source-of-truth index.
- `CHANGELOG.md`: concise context maintenance history.

Avoid duplication; maintain canonical placement and update the index when the structure changes.

### Implementation boundary

The protocol does not authorize unapproved scope changes. Plan approval authorizes only the implementation explicitly described in that plan. Runtime checks must not be reported as passed without actual execution output. GitHub inspection is not execution.

## 2026-11-25 | EDA approved and implemented

The user approved descriptive EDA with these corrections:
- The general structure/quality audit is already complete and must not be repeated.
- `numtrades` is absent from the current EDA data contract and is excluded.
- Future adjusted-close behavior is described at +1, +5, and +20 market sessions. These are exploratory horizons, not a selected target or model specification.
- The research must not assume a single model, a binary label, or even that a predictive model is warranted.

Committed the EDA implementation under `scripts/experiments/ml_1/eda/` and its approved scope under `docs/research/eda/EDA_SPEC.md`. Updated the canonical ML research specification, next steps, cumulative knowledge, repository index, and panel field description to remove the stale fixed t-to-t+5 target and walk-forward assumptions.

Implementation is code-inspected but not run here. The user will pull, execute against local Parquet/SQLite data, and push compact outputs under `docs/research/eda/` for analysis. No runtime findings are available yet.


## 2026-11-26 | EDA results reviewed; targeted validation proposed

The user ran the approved EDA locally and committed the generated outputs to `main`. The run metadata records 2026-11-25 18:51 UTC, code revision `46fb41a8a289609313c06defce2ec3f72c1e500e`, Python 3.12.7, pandas 3.0.2, and NumPy 2.4.4.

### Dataset snapshot

- 203,403 PIT membership rows; 214 SECIDs; 5,490 dates from 2005-01-11 to 2026-11-25.
- Full TQBR/EQBR market calendar: 5,740 sessions.
- 199,169 rows with `bar_available=1` (97.918%); 4,234 membership rows have no board bar.
- 197,955 valid positive adjusted-Close observations form the future-price starting cohort.
- Daily membership averaged 37.05. Early history had substantially fewer than 50 members; average membership reached 50 from 2015 onward. Bar coverage was notably lower in 2006 (83.52%) and 2011 (76.91%).

### EDA findings

- Pooled adjusted-price, Volume, and Value levels are strongly right-skewed/heavy-tailed; pooled moments are descriptive only and mix instruments, scales, and periods.
- Among 197,955 complete OHLC observations, checked price-order constraints had zero violations; non-positive adjusted prices were not found among non-missing values.
- Panel Close matched selected adjusted SQLite Close on all 197,955 comparable rows at tolerance 1e-8.
- The OHLC completeness check reports 1,214 incomplete rows among 199,169 bar-available rows; separate checks each report 1,214 missing panel Close and selected-history Close values. Row-level overlap is not established by the aggregate report. Clarify the semantics of `bar_available`.
- Selected board shares: TQBR 81.56%, EQBR 18.44%; one row is flagged `QUARANTINED_MIXED_SCALE`, but aggregate outputs do not identify it.
- Exact endpoint coverage at +1/+5/+20 sessions: 99.682% / 99.406% / 98.574%.
- Positive/negative/zero return shares are close to balanced. At +5 they are 49.46% / 49.99% / 0.55%; at +20, 50.43% / 49.34% / 0.23%.
- Returns are heavy-tailed and annual summaries vary materially. At +20 the mean simple return is +0.521%, while mean log return is -0.165%; this reflects distribution asymmetry and must not be interpreted as a forecast edge.
- No inference, IC, feature-target association, model fitting, WF evaluation, or portfolio metrics were computed.

### Decisions and next work

EDA is reviewed. The next proposed stage is targeted diagnostics: classify the 1,214 incomplete bars and verify `bar_available`; trace the quarantined mixed-scale row; trace extreme future returns to exact source observations; test calendar endpoint/return calculations and PIT cohort semantics; characterize the 4,234 no-board rows, especially 2006 and 2011.

These checks are proposed and await user approval. Do not implement them or move to prediction-problem design before scope approval and validation. No target, label, model, feature family, or forecast horizon is selected.

During this review, the active ML research memory file was found to contain unresolved Git conflict markers and stale fixed-target/OHLC-feature instructions. It has been replaced with a clean current specification; superseded instructions were removed rather than retained.


## 2026-11-26 | EDA direction corrected; repair overlay implemented

The user clarified that the 1,214 incomplete bars are a known refresh defect: same-day MOEX candles can be retrieved, but the refresh process does not replace existing incomplete history rows. The user authorized a separate repair script, explicitly not a refresh-pipeline modification. The raw SQLite database must remain append-only; corrections are stored in a separate overlay. The single BELU quarantined row requires no additional investigation.

Implemented and committed:
- `scripts/dataset/06_repair_incomplete_bars.py`: selects raw SECID/BOARDID/TRADEDATE keys with NULL OHLC, requests exact daily candles from MOEX ISS, validates full OHLC, and writes a provenance-bearing overlay.
- `data/interim/bar_repairs/moex_candle_repairs.sqlite`: local runtime overlay path; database itself is not committed.
- `scripts/dataset/04_build_adjusted_dataset.py`: applies overlay values when rebuilding adjusted data and records repair ID/fetch timestamp in derived output.
- `scripts/dataset/tests/test_incomplete_bar_repair.py`: offline unit tests for candle validation, candidate grouping, and idempotent overlay upsert.
- `scripts/dataset/README.md`: run instructions.

Implementation is code-inspected but has not been run against the user's local raw SQLite. Runtime correctness remains unverified.

The user correctly objected that the first EDA pass had devolved into repeated data-quality audits and had not studied the statistical behaviour of the TOP50 panel. The previous targeted-audit follow-up was withdrawn. Added `docs/research/eda/EDA_V2_PLAN.md` for substantive analysis of return distributions, temporal dependence, cross-sectional dependence, date-level dispersion, instrument heterogeneity, PIT rank/membership mobility, and activity concentration. The plan is proposed and awaits approval; no EDA v2 code has been implemented.

## 2026-11-27 | EDA2 closed; Hypothesis Research approved and documented

### EDA2 closure

The user completed and reviewed EDA2 blocks 1–7. The consolidated descriptive results were compiled in:
- `docs/research/eda2/results/compilation/EDA2_RESULTS_COMPILATION.md`

The compilation contains descriptions, findings, cross-block synthesis, methodological limitations, and terminology. It intentionally excludes hypotheses. EDA2 is closed; do not reopen completed blocks without concrete material error or explicit user request.

### Stage 05 decision

The user approved Hypothesis Research with exactly two economic-value categories:

1. **Risk Control:** preserve capital and improve capital-use efficiency through earlier risk detection, exposure adaptation, and diversification.
2. **Direct Monetization:** identify reproducible effects that can generate additional net returns after implementation costs.

The approved initial hypothesis pool contains seven research candidates:

Risk Control:
- RC-001 — forecasting changes in volatility to adapt market exposure.
- RC-002 — changing asset dependence as information about systemic portfolio risk.
- RC-003 — unusual trading activity as a possible warning of future risk.

Direct Monetization:
- DM-001 — persistence of relative returns across instruments.
- DM-002 — trading activity and future relative returns.
- DM-003 — market heterogeneity and the opportunity set for asset selection.
- DM-004 — compensation for bearing risk.

These are approved for research, not empirically supported. EDA findings motivate or constrain some candidates; others are mechanism-driven and require independent theoretical justification. In particular, EDA2 did not establish future-return predictability.

### Economic-value rule

Every hypothesis must state how it could create economic value. A hypothesis without a credible monetization/risk-control mechanism does not enter the main research registry. Statistical significance, historical profitability, or correlation alone is insufficient.

Risk Control and Direct Monetization must be evaluated separately:
- Risk Control requires an economically meaningful comparison against a relevant baseline; merely holding more cash is not proof of improved risk management.
- Direct Monetization requires positive, reproducible net economic value after commissions, slippage, liquidity and turnover constraints.

Before any experiment, freeze the target/outcome, horizon, available information, candidate features, confounders/controls, test family, evaluation metrics, robustness checks, and acceptance/rejection criteria. Preserve PIT integrity, temporal validation, uncertainty, and multiple-testing controls.

### Repository artifacts created

- Updated `docs/architecture/MASTER_SPECIFICATION.md`, STAGE 05.
- Created hypothesis passports under `docs/research/research_hypothesis/`, separated into `risk_control/` and `direct_monetization/`.
- Created the registry and research-priority document.
- Created `docs/research/hypothesis_research/PLAN.md` and a separate `results/` directory with its README.
- Updated the Research Agent's next steps, cumulative knowledge, README index, and changelog.

### Sprint status

The Stage 05 architecture, initial hypothesis pool, documentation structure, and research plan are complete and approved. No hypothesis experiment, model, feature implementation, or backtest was run. No runtime or economic-performance claim is made.

**Sprint closed for 2026-11-27.** The next activity is to select and refine the first hypothesis research design, then obtain explicit approval before implementation. Recommended starting point: DM-001, with RC-001 as the parallel risk-control foundation.


## 2026-11-30 | DM-001 design approved and implementation published

- User approved the complete DM-001 statistical design: all 12 formation/horizon combinations, PIT TOP50 eligibility, quintile analysis, staged factor controls; economic backtest and predictive models remain out of scope.
- Published design: `docs/research/hypothesis_research/designs/DM001_RESEARCH_DESIGN_01.md`.
- Published implementation: `scripts/experiments/dm001/01_relative_return_persistence.py`; run instructions in the adjacent README.
- Implementation uses full adjusted price history for PIT constituents after membership exit, adjacent-session returns without filling or gap bridging, Rank IC, Q5–Q1, multiple-testing correction, HAC, block-bootstrap intervals, period summaries, min-20 sensitivity, and available past-only controls.
- No local execution or empirical result is claimed. Next action: user runs the script and publishes compact outputs; Research Agent reviews evidence before any hypothesis-status change.


## 2026-12-01 | DM-001 first run reviewed; applicability review opened

### Evidence provenance
The user ran `scripts/experiments/dm001/01_relative_return_persistence.py` locally and pushed compact outputs in commit `c7939c73927591a7184b9ced2b0a3310daf80a67`. I inspected the committed result CSVs and source code on GitHub. I did not independently execute the local SQLite/Parquet pipeline. The compact result files do not include the local run metadata or raw daily intermediates, so exact data snapshot provenance cannot be independently reconstructed from GitHub alone.

### Main result
The approved full-sample gate requires both positive daily Spearman Rank IC and positive Q5–Q1 future relative-return spread, each BH q < 0.05 across the combined 24-test primary family. Seven of twelve combinations pass: 20/20; all 120-session horizons; and all 240-session horizons.

The strongest and most consistent region is a 240-session formation window. All three horizons have positive estimates across the three diagnostic periods, although the Q5–Q1 magnitude declines across eras. The 120-session family weakens in 2020–2026. The 60-session formation family does not pass the joint full-sample gate. The 20-session family is mixed. The min-20 sensitivity makes 20/5 pass its separate family, indicating sensitivity to smaller cohorts; it does not replace the primary result.

The daily cross-sectional controls for beta60 proxy, realized volatility60, and log trailing VALUE retain positive signal coefficients in all twelve combinations. This is not exhaustive control: historical PIT sector and capitalization data are absent. Mean future outcome coverage ranges roughly 92.8%–99.5%, but group-specific missingness is unmeasured.

### Interpretation boundary
The evidence supports a limited in-sample statistical association in the specified PIT TOP50 universe, concentrated in long formation windows. It does not establish a validated alpha factor, OOS predictor, causal mechanism, investability, or net economic value. Broad period summaries are diagnostic, not independent walk-forward validation. Q5–Q1 is not a portfolio backtest.

### Falsification/applicability review
Created `docs/research/hypothesis_research/results/dm001/DM001_FALSIFICATION_REVIEW_01.md` and updated the DM-001 report/passport/registry/Stage 06 handoff. Highest-priority unresolved question is informative future-price attrition: missing outcomes by signal quintile, horizon, and period, including delisting/terminal-return effects. Further checks cover PIT TOP50/trailing-VALUE selection, sector/size/common-factor exposures, temporal decay, and predeclared inference sensitivity.

DM-001 remains `in_research`. The next hypothesis is paused until applicability boundaries are mapped. This is not a kill-at-all-costs exercise: outcomes may narrow the usable scope rather than reject the entire concept.


## 2026-12-01 | DM-001 falsification scope narrowed and modular implementation published

### User decision
The user approved only F1, F2, and F5 for the current falsification pass:
- F1: future-outcome attrition and its relationship to signal quintile/decile, period, source-row absence, invalid closes, price resumption, and PIT membership at horizon end.
- F2: PIT TOP50 selection dependence using existing trailing VALUE rank bands only. No sector labels, no manual classification of historical tickers.
- F5: inference sensitivity to longer HAC bandwidths and circular block-bootstrap lengths.

F3 is conditional/deferred because no reliable historical PIT sector/capitalization source is specified. Manual classification of hundreds of tickers is explicitly excluded. F4 is conditional/deferred because broad-period temporal comparisons already exist; rolling analysis is required only if F1/F2/F5 leaves a concrete unresolved question. F6 is not in this pass.

### Implementation architecture
Published modular scripts under `scripts/experiments/dm001/falsifications/`:
- `common.py`: shared source and PIT loading.
- `f1_future_attrition.py`: security/date outcome-availability panel and missingness diagnostics.
- `f2_pit_selection.py`: association by PIT trailing-VALUE rank band.
- `f5_inference_sensitivity.py`: HAC and block-bootstrap sensitivity.
- `run_falsifications.py`: one entry point; orchestration only.

Design: `docs/research/hypothesis_research/designs/DM001_FALSIFICATION_DESIGN_01.md`.
Machine outputs: `data/interim/dm001/falsifications/`.
Human report: `docs/research/hypothesis_research/results/dm001/falsifications/DM001_FALSIFICATION_REPORT.md`.

The code is published but has not been executed against the user's local SQLite/Parquet data. No runtime or empirical result is claimed. Next step: user runs the primary DM-001 output prerequisite and the falsification runner, then publishes the compact Markdown report for review.


## 2026-12-01 | DM-001 falsification review closed for now; handoff to RC-001

### Repository evidence reviewed
- Latest relevant commit: `72bfd7eb2546004f0237aee59dfd99f8a1ae0706` (`H1_F`, 2026-11-30 UTC).
- Human-readable report: `docs/research/hypothesis_research/results/dm001/falsifications/DM001_FALSIFICATION_REPORT.md`.
- The report is present on GitHub and was read. The local machine-output directory `data/interim/dm001/falsifications/` is not present in the GitHub tree; detailed per-combination F2 tables, HAC estimates and bootstrap intervals therefore were not independently inspected from GitHub.
- No local SQLite/Parquet execution was performed by the Research Agent.

### F1 — future-outcome attrition
Q1/Q5 coverage differences are modest across the 12 formation/horizon combinations. For the strongest 240/60 combination, Q5 coverage is 93.464% versus 94.081% for Q1 (difference -0.617 percentage points); 240/20 differs by -0.239 pp and 240/5 by -0.094 pp. No obvious extreme-quintile coverage imbalance trivially explains the positive spread. This does not establish missing-at-random outcomes or resolve terminal/delisting-return bias; detailed period/decile/source-row cross-tabs were not inspected.

### F2 — PIT trailing-VALUE strata
The report provides only the 240-session formation / 60-session horizon combination. Rank IC and signal slope are positive and BH-significant in VALUE ranks 1–10 and 11–25. In ranks 26–50 estimates remain positive but are not significant at 5% (Rank IC q=0.0586; slope q=0.09919). This suggests the strongest observed association is not confined to the top 10 by trailing VALUE, but is weaker in the lower half. It does not establish the pattern across all 12 combinations or identify a causal liquidity/size mechanism.

### F5 — inference sensitivity
The human report shows 16/24 tests with q<0.05 at each HAC bandwidth (1x, 1.5x, 2x). Equal counts do not prove that the same tests remain significant. Detailed test identities/effect sizes and bootstrap confidence intervals are not included in the report and the machine outputs are not in GitHub, so full robustness cannot be confirmed.

### Decision and interpretation boundary
The user explicitly instructed that DM-001 should receive no further rounds of checks for now. The current applicability pass is therefore closed operationally, not declared statistically conclusive. DM-001 is **paused**: retain the preliminary in-sample association and the limitations above; do not call it validated, rejected, OOS-predictive, causal, alpha, or economically useful. Do not reopen F1/F2/F5, start F3/F4, or request more DM-001 diagnostics unless the user explicitly reopens the hypothesis or materially new evidence appears.

### Next research sequence
Proceed to RC-001 — volatility-state forecasting for exposure adaptation. After RC-001, the next hypothesis from the first-priority group is DM-002 — trading activity and future relative returns. The order follows the approved priority document once DM-001 is parked. DM-002 must not begin before RC-001 reaches a stage decision.

No new experiment code was written or run in this review. GitHub inspection is not local runtime validation.


## 2026-12-01 | RC-001 Part 1 implementation

- User approved the first-stage test for the existence of statistical association between past and future realized volatility.
- Published design: `docs/research/hypothesis_research/designs/RC001_PART1_DESIGN.md`.
- Published script: `scripts/experiments/rc001/01_volatility_persistence.py`; README/run instructions included.
- Scope: cross-sectional daily Spearman association between log past RV and log future RV; L=20/60/120, H=5/20/60; PIT TOP50 at formation; complete adjacent return windows only; quintile conditional summaries; broad-period diagnostics; BH across nine tests; Newey-West/HAC inference on daily IC with lag 19 and circular block-bootstrap intervals.
- This tests a statistical regularity in relative risk ranking only. It does not test within-instrument forecast deployment, drawdown reduction, exposure rules or economic utility.
- Code published; it has not been run on the user's local panel. Empirical conclusions await user execution and results.


## 2026-12-01 | RC-001 Part 1 inference correction

Initial results exposed a calendar-compression bug: NaNs were dropped before inference, treating separated sessions as adjacent. The script now retains the complete daily IC calendar for both inference procedures. HAC uses calendar lag positions and normalizes by the valid-date count; circular bootstrap samples 20-session calendar blocks with missing IC observations retained. Point estimates and descriptive quintile analysis are unaffected, but CI/p-values/BH must be regenerated and reviewed. Narrow correction only. Code published; no local panel execution by the agent.
