# Research Agent Journal

This is the Research Agent's own chronological research log. It is separate from the user's daily_report.txt, which must remain user-owned and unmodified.

## 2026-12-01 | RC-001 Part 2 design approved and modular implementation published

### User decision
The user approved implementation of a bounded portfolio-application diagnostic. The key question is the dose-response relationship: how portfolio outcomes change as 20%, 40%, 60%, or 80% of the highest-RV securities are excluded. The user also agreed to compare two treatments of the released capital: leave it in cash or redistribute it among retained securities. Holding horizons are 5, 20, and 60 sessions.

### Frozen design
- Formation RV window: 60 sessions.
- PIT TOP50 cross-section at signal close.
- Remove the highest-RV 20/40/60/80%, using ceiling to convert fractions to security counts.
- Equal-weight unfiltered TOP50 baseline, separately for each horizon.
- Signal after close t; earn adjacent-session returns t+1 through t+H; weights remain fixed during each non-overlapping holding period.
- Recompute the cross-sectional ranks at each rebalance date.
- Cash variant: retained securities keep their proportional share of initial capital; excluded capital remains in zero-yield cash.
- Redistribution variant: retained securities are equal-weighted to 100% invested.
- Horizons/rebalance intervals: 5/20/60 sessions.
- Report CAGR, MDD, annualized volatility, Sharpe (zero risk-free rate), Calmar, average cash/invested weight, turnover and valid-day coverage.
- Gross historical diagnostic only: no cash yield, fees, or slippage; turnover is reported but not charged.
- No stop losses, ML, tuning, optimization, or live allocation rule.

### Implementation
Published modular package:
- `scripts/experiments/rc001/part2/config.py`
- `data.py`: panel loading, adjacent returns, rolling RV and PIT cross-sectional ranks.
- `portfolio.py`: fixed-weight, non-overlapping holding-period simulation and turnover.
- `metrics.py`: path metrics and completeness guard.
- `reporting.py`: predeclared experiment grid.
- `run.py`: CLI/orchestration only.
- `README.md`: run instructions and experiment contract.

Design: `docs/research/hypothesis_research/designs/RC001_PART2_DESIGN.md`.

### Methodological safeguards
- Log returns are used for realized-volatility estimation; portfolio aggregation converts them to simple returns before weighting.
- No forward fill, gap bridging, or ex-post renormalization.
- If any held security lacks a valid adjacent-session return, that portfolio day is marked invalid. Path-dependent metrics are withheld unless the full simulated path is available.
- Turnover includes the cash allocation; initial deployment is recorded as turnover.
- Cash return is zero and transaction costs are excluded, so results are gross diagnostics with an explicit opportunity-cost limitation.
- Cash and redistribution variants answer different questions and must be interpreted separately.
- The exclusion grid is a dose-response exploration, not a threshold-selection procedure.

### Execution status
Code and design are published. The agent has not executed the experiment against the user's local Parquet panel. User execution and result review are pending. No empirical Part 2 result or strategy conclusion is claimed.


## 2026-12-01 | RC-001 Part 2.1 diagnostic implementation

The Part 2 output showed incomplete return paths in every variant and fewer actual rebalances than scheduled. The user approved a bounded missingness diagnostic.

Source inspection of `scripts/dataset/05_build_top50_panel.py` found that `top50_panel.parquet` is built by joining PIT membership to daily bars. Rows for securities outside TOP50 are absent. Part 2 currently derives returns from this membership-limited panel, so a held security can disappear from the return matrix after exiting TOP50 despite continuing to trade. This is a plausible panel-boundary artifact, not yet a quantified explanation.

The new diagnostic compares missing held-security returns with the full `adjusted_daily_bars` SQLite source, using the same TQBR/EQBR filtering and adjusted-price selection priority as the panel builder. It also reconciles scheduled signal dates, panel member counts, available bars, valid RV names, and security-level causes.

- Design: `docs/research/hypothesis_research/designs/RC001_PART2_DIAGNOSTIC_DESIGN.md`
- Code: `scripts/experiments/rc001/part2/diagnostics.py`, `diagnose.py`
- User-run outputs: `data/interim/rc001_part2/diagnostics/`
- Human report: `docs/research/hypothesis_research/results/rc001/RC001_PART2_DIAGNOSTIC_REPORT.md`

The agent inspected source and implemented the diagnostic but did not run it against the user's local SQLite database. Empirical cause counts remain pending user execution.


## 2026-12-01 | RC-001 Part 2 source-contract correction

The pre-fix Part 2 used the PIT-membership-limited panel to calculate both formation RV and holding-period returns. This caused two forms of truncation: securities did not have their full pre-membership history available for the 60-session RV lookback, and held securities became unavailable after exiting TOP50 even when they continued trading.

Corrected implementation:
- `data.py` now reads PIT eligibility from `top50_panel.parquet`, but reads adjusted prices from the full `adjusted_daily_bars` SQLite table.
- Price selection mirrors the TOP50 builder: prefer a fully valid adjusted OHLC row, then TQBR, then EQBR.
- The 2004 warm-up history is used to calculate the 60-session RV before the first eligible 2005 signal.
- At each signal date, only PIT TOP50 members with a valid current price and full-history 60-session RV enter the cross-section.
- Holding-period returns use full adjusted history regardless of subsequent PIT membership.
- The portfolio simulation remains on the panel-period market calendar; no forward fill, gap bridging, or ex-post weight redistribution is introduced.
- `run.py` now requires the source SQLite database and records the source/eligibility policies in run metadata.
- `diagnose.py` is now a deprecated alias to the corrected Part 2 runner; the old Part 2.1 diagnostic report is explicitly historical/pre-fix.

The previous Part 2 portfolio metrics and missingness report are not current evidence and must not be interpreted as corrected results. The actual full-data run has not been executed in this environment because the local adjusted SQLite database is not available here. Next action is user execution of the corrected run, followed by review of pushed report, summary, daily returns, and metadata.


## 2026-12-02 | RC-001 Part 2 price marking and portfolio-path correction

The user directed that Part 2 be fixed before moving to forecast research. Source review identified that the strict missing-return rule discarded portfolio days for ordinary trading pauses. The prior simulator also treated target weights as constant every day, despite the design saying holdings were fixed inside each holding period.

Corrected implementation:
- No valid daily bar: carry the last valid adjusted close for valuation; marked return is zero.
- Resumed trading: calculate the full price change from the last observed close.
- Terminal disappearance proxy: if the final valid bar is followed by at least 60 market sessions with no later valid bar before sample end, mark the position to zero on the 60th missing session. This is not an authoritative MOEX delisting feed and can misclassify long unresolved suspensions.
- Missing rebalance signal: retain existing positions; remain in cash before the first valid signal.
- Portfolio simulation now tracks position market values/quantities. Weights drift with returns inside a holding period and reset only at scheduled rebalances.
- Turnover is calculated against actual pre-rebalance weights, including cash.
- Daily output records stale-price and inferred-delisting exposure.
- Added synthetic tests for pause/resumption, zero-recovery terminal disappearance, buy-and-hold weight drift, and missing-signal position retention.

The assistant inspected and changed repository code but did not run the experiment against the user's local SQLite/Parquet data. The user must run the updated Part 2 and push the generated report, summary, daily returns, and metadata before empirical interpretation.


## 2026-12-02 | RC-001 reviewed; DM-002 selected as next hypothesis

The user reviewed the corrected RC-001 Parts 1 and 2 results and decided that the first research cycle should proceed to DM-002, the third hypothesis in the initial priority sequence, before moving to model development. This is a scope decision; it does not imply that the remaining hypotheses are rejected or that any hypothesis is proven.

**RC-001 Part 1 — statistical regularity**
- Corrected calendar-preserving inference output: all nine combinations (past-RV windows 20/60/120; future horizons 5/20/60) have positive mean cross-sectional Spearman IC, approximately 0.337–0.496; all nine bootstrap intervals are above zero and BH-adjusted p-values are significant.
- For 60/60, the within-date frequency of entering the top future-RV quintile rises from 6.54% for past-RV Q1 to 47.57% for Q5.
- Interpretation: strong cross-sectional relative-volatility ranking regularity. It is not yet a calibrated absolute single-security forecast or a validated forecasting model.

**RC-001 Part 2 — historical application**
- The corrected user report shows complete paths and 100% valid-day coverage for all 27 variants.
- H=20: baseline CAGR 3.34%, volatility 25.85%, MDD -79.91%; exclude highest-RV 20%, hold released capital in zero-yield cash: CAGR 4.68%, volatility 18.81%, MDD -68.30%; exclude 40% into cash: CAGR 3.62%, volatility 13.02%, MDD -52.07%.
- H=60: baseline CAGR 2.02%, MDD -78.00%; exclude 20% into cash: CAGR 3.72%, MDD -66.50%.
- H=5 shows a risk reduction but lower CAGR for the 20%-exclusion cash variant. Redistribution variants do not show the same convincing drawdown improvement.
- Interpretation: historical rationale exists for using past realized volatility as a cross-sectional exposure-risk filter, especially at H=20/60 with released capital held in cash. This is not a statistical test of differences in portfolio metrics, not net of costs, and not a validated allocation rule. Experiment cash yield is zero.
- Report records 171 inferred terminal-disappearance events using the 60-session no-later-quote proxy. This is not an authoritative MOEX delisting feed. The user accepted the report as sufficient for the present-stage conclusion; no additional audit is currently requested.

**Next decision**
- DM-002 is selected as the next and final hypothesis in the first research cycle before the model transition.
- Prepare a formal design only; no implementation until explicit approval.
- Core question: whether activity unusual relative to an instrument's own history contains incremental information about future relative returns, conditional on past relative returns and relevant volatility/size-liquidity controls.
- Candidate design direction: Value as primary activity measure; raw Volume secondary diagnostic; robust within-instrument normalization; PIT TOP50; two-sided test; horizons 5/20/60; daily cross-sectional Rank IC and Q5-Q1 spread; incremental-control analysis; calendar-aware HAC/block bootstrap and predeclared BH family.
- Do not assume a directional effect: unusual activity could reflect either information incorporation or overextension/liquidation.
- No ML, portfolio simulation, optimization, or trading rule in DM-002.
- After DM-002 interpretation, transition to model research unless a concrete methodological gap emerges. Do not automatically continue to DM-004/RC-002/DM-003/RC-003.


## STAGE 06 — DM-002 Part 1 approved and implementation published (2026-12-02)

### User decision
The user approved the DM-002 concept in full, without changes, and authorized committing the design and implementing Part 1. The approved scope remains the primary VALUE-surprise statistical test; raw VOLUME and 120-session normalization are deferred.

### Frozen Part 1 design
- PIT TOP50 membership at formation date only; full adjusted price history for the union of PIT constituents, including after TOP50 exit.
- Daily VALUE is summed across TQBR/EQBR; adjusted close uses complete adjusted OHLC first, then TQBR, then EQBR.
- Primary activity signal: log(VALUE) standardized by median and 1.4826 × MAD of the preceding 60 market sessions. Require at least 40 valid positive historical observations; exclude current date from baseline. Non-positive current VALUE, insufficient history, or zero/non-finite MAD yields an unavailable signal.
- Future horizons 5/20/60; outcomes are full sums of adjacent log returns t+1 through t+H.
- Future relative return subtracts the median outcome among matched instruments in the same activity-signal PIT cohort.
- Controls: past relative returns 20/60/120/240, RV60, and log mean VALUE60 from the preceding 60 sessions.
- Conditional daily cross-sectional OLS uses a common complete-case feature cohort; predictors are standardized within date. The primary estimand is the mean daily activity coefficient.
- Calendar-aware HAC uses lag H−1 and retains missing calendar positions. HAC p-values require at least 30 valid daily estimates. BH correction is applied across the three horizons for the primary coefficient family.
- Supporting Rank IC and Q5−Q1 analyses use the activity-signal cohort and separate three-horizon BH families. Broad-period estimates are diagnostics only.
- No ML, portfolio simulation, threshold optimization, or trading/allocation rules.

### Implementation published
Design: `docs/research/hypothesis_research/designs/DM002_PART1_DESIGN.md`

Modular code:
- `scripts/experiments/dm002/part1/config.py`
- `data.py`: read-only SQLite source loading, PIT membership, board aggregation and adjacent returns.
- `features.py`: activity surprise, past-return controls, RV60 and trailing VALUE liquidity.
- `statistics.py`: cross-sectional quintiles, conditional OLS, calendar-aware HAC and BH.
- `reporting.py`: summary, period diagnostics and report generation.
- `run.py`: CLI/orchestration.
- `tests/test_part1.py`: synthetic tests for forward-return timing/gaps, activity baseline, zero MAD, quintile determinism, calendar HAC, signal-vs-regression cohorts, and conditional regression.
- `README.md`: execution contract and commands.

Expected outputs are directed to `data/interim/dm002_part1/` and `docs/research/hypothesis_research/results/dm002/`.

### Execution status and limitations
- Code and design have been published to main.
- The assistant did not execute the repository test suite or run the experiment against the user's local SQLite/Parquet data.
- The user must run the tests and experiment locally, then push generated reports and summaries.
- Do not treat code publication as test success or empirical evidence.
- Do not begin raw VOLUME / 120-session robustness, portfolio simulation, or modeling until Part 1 results are reviewed and scope is explicitly agreed.


## 2026-12-03 | DM-002 reviewed; model-research transition approved

### DM-002 Part 1 result
User-run outputs were pushed in commit `390510c80a95e1b4b90258aa7de31527c141810b`. The assistant inspected the human report, summary and period summary, and reviewed the implementation. It did not execute the experiment or repository test suite locally; detailed daily outputs, metadata and test-run evidence were not available in GitHub.

- Conditional activity coefficients were not significant after BH correction at H=5/20/60: -0.000362 (q=0.2427), +0.000132 (q=0.8395), -0.001785 (q=0.3233).
- Rank ICs were close to zero (0.0066, 0.0093, 0.0085) and insignificant.
- Q5-Q1 spreads were small (-2.56, +3.90, +4.02 bp) and insignificant.
- Descriptive period summaries show sign reversal after 2020, but these are not independent confirmatory tests. Conditional regression coverage in 2005–2012 was low (143 dates); raw per-date diagnostics were not committed, so the cause is unresolved.
- The primary DM-002 specification is unsupported. Do not include activity surprise in the initial model feature set. Raw VOLUME and 120-session normalization were in the broad approved concept but were omitted from Part 1; do not use them post hoc to rescue the null result.

### User decision
The user approved transition to model research after the first cycle's three hypotheses (DM-001, RC-001, DM-002). The user approved the assistant's independent model architecture proposal as version 1. This is not the final architecture and must not anchor Claude's or the user's independent versions.

### Three-version brainstorm protocol
1. Assistant version is preserved in `docs/research/models/MODEL_RESEARCH_ASSISTANT_PROPOSAL_V1.md`.
2. Claude must produce an independent proposal using a separate prompt that does not disclose the assistant's architecture.
3. User prepares an independent version.
4. Only then compare, criticize, decompose and either rebuild a consolidated architecture or retain the three with explicit priorities. No version gets priority by order of appearance or authorship.

### Assistant proposal summary
- Separate capabilities rather than one monolithic model: Relative Opportunity/Relative Strength (A) and Risk State (B) are first priority; Market Regime (C) and Cross-Market Transmission (D) are second; Capital Allocation (E) is deferred.
- Model ladder: simple baselines, linear/shrinkage (OLS/Ridge/Elastic Net), then Gradient Boosting and Random Forest as challengers.
- Sequence: Stage I baseline A/B; Stage II incremental C/D; Stage III combine surviving components and only then run controlled economic/portfolio validation.
- Validation: chronological walk-forward, purge/embargo for overlapping outcomes, training-only transformations, PIT integrity, calendar-preserving inference, baseline comparisons, coverage/stability, and separation of statistical, predictive, calibration and economic claims.
- First model-design boundary: define targets, timestamp, horizon, PIT universe, missingness, minimal feature set, baselines, split/embargo, metrics and multiplicity before code. No portfolio optimization or live allocation in this phase.

No model code has been authorized or implemented. The next immediate task is to give the user the Claude prompt for an independent proposal.


## 2026-12-03 | First-generation architecture agreed; RS falsification proposed

### Architecture decision
After comparing the independent assistant, Claude, and user proposals, the user-approved first-generation architecture is staged and selector-first. Canonical document: `docs/research/models/MODEL_RESEARCH_ARCHITECTURE_V1.md`.

1. RS selector: simple deterministic 240/60 rule; select TOP10. It is not expected to produce exceptional returns or prove alpha. The first question is whether selection is modestly but reproducibly better than matched random TOP10.
2. Realized-volatility sizing, only if RS survives: base ten positions at 10%; Q1 volatility retains 10%, Q5 receives 0%, intermediate quintiles follow a monotonic schedule; unused capital remains cash.
3. Volatility-direction forecast, only after the first two layers: linear vs nonlinear model, predicting only whether the instrument's own volatility rises or falls; shift the sizing quintile by one.
4. Nonlinear veto, last: Gradient Boosting with Decision Tree control; binary pass/veto only.

Do not add macro, cross-market, regime, GARCH, covariance optimization, drawdown forecasting, or portfolio optimization to the first pass by default. Each layer must demonstrate incremental usefulness before the next is built. If RS fails, do not build dependent layers; return to the remaining selector hypotheses.

### RS falsification proposal
Proposal document: `docs/research/models/RS_SELECTOR_FALSIFICATION_DESIGN_01.md`. It is proposed for user approval and does not authorize implementation.

- Reuse the DM-001 signal/target definitions: 240-session relative cumulative return, TOP10 selection, 60-session forward relative return.
- Primary benchmark: many random TOP10 selections from the exact same date-specific PIT eligible cohort, with equal weights and identical outcome rules.
- Compare date-level RS advantage with random selection; account for heavily overlapping 60-session outcomes using calendar-aware HAC/block bootstrap, with blocks at least 60 sessions.
- Diagnostics: equal-weight eligible cohort, bottom-10 reverse-ranking placebo, within-date shuffled-score placebo, chronological stability, name concentration, and coverage asymmetry.
- Success is a modest positive, dependence-aware, temporally non-fragile advantage over random. No minimum CAGR/Sharpe/absolute alpha is required. Positive but imprecise results are inconclusive; no credible positive advantage stops the RS branch.
- Explicit caveats: 240/60 was selected after historical inspection; historical walk-forward is not fully independent confirmation. Dividend/total-return coverage and terminal missing-outcome policy must be documented before implementation.

No RS implementation has been authorized or performed. Next action: user review/approval of the falsification design.


## 2026-12-03 | RS 240/60 selector implementation published

### User decision
The user explicitly approved the RS falsification construction and authorized implementation, with a direct performance requirement: make the run as fast as possible without reducing result quality.

### Implementation
- Script: scripts/experiments/rs_selector/01_rs_selector_falsification.py
- Synthetic tests: scripts/experiments/rs_selector/tests/test_rs_selector_falsification.py
- Run instructions: scripts/experiments/rs_selector/README.md
- Design status updated to user-approved/implemented: docs/research/models/RS_SELECTOR_FALSIFICATION_DESIGN_01.md
- Main implementation commit: 00032492121f6866c83786cca80e97b5e19d5c2b
- Subsequent fixes: f248cc5e411025e03fe71b038ff03d41fc5f86ff, 2a81ccd5887f57df4ab56eb4e919f0a4ecc8e0c6, 896136b8696146c1f198e760a89a057af23990ce, 96e4573498b9c87bc5cbe7ff322cc3b99ec16521, db889441e42d055ba8ad404bb98f05e176dbe293.

### Performance choices
- One SQLite read for the union of PIT tickers plus one calendar read; no data rebuild.
- Wide return matrix and vectorized rolling calculations for 240-session formation and 60-session forward outcomes.
- Pre-indexed PIT cohorts and one pass over formation dates.
- Exact finite-population expectation and standard error for random TOP10 whenever all future outcomes are observed. This equals the expectation of arbitrarily many uniform random TOP10 draws, eliminating Monte Carlo noise and almost all random computation.
- Vectorized Monte Carlo is used only on dates with missing future outcomes, where the observed-name denominator differs by random draw.
- Calendar-aware HAC and batched 60-session circular block bootstrap.
- Diagnostics include bottom-10, random/equal-weight cohort baseline, shuffled-score equivalence to random selection, chronological periods, coverage asymmetry, name contribution and leave-one-selected-name-out estimates.

### Important source clarification
The adjusted dataset builder applies specified corporate-action price-scale adjustments. It does not reinvest cash dividends. The experiment therefore uses corporate-action-adjusted price returns, not total returns. Missing terminal/future outcomes remain missing and are never imputed as zero; coverage is reported.

### Execution boundary
Code is committed to main. The assistant has not run the script or synthetic test suite against the user's environment or local SQLite/Parquet data. The user must run tests and the experiment locally and push outputs before empirical interpretation. No downstream risk-sizing layer is authorized by an RS code commit.


## 2026-12-04 | RS selector long-dependence inference correction

The first user-run RS result was positive (+135.74 bp mean 60-session relative-return advantage), but its inference used HAC lag 59 and 60-session bootstrap blocks. That only covered the forward-outcome overlap and ignored the shared 240-session rolling formation history. The first run is therefore descriptive evidence only; its p-value and confidence interval are not accepted as confirmatory inference.

The user approved implementing the correction. The RS signal and target, PIT cohort, TOP10 selection, random benchmark, and raw daily observations are unchanged. The runner now uses:
- Primary HAC/Newey–West lag 299, corresponding to the 240-session formation plus 60-session forward-outcome information span.
- HAC sensitivity lags 59/119/239/299.
- Primary circular moving-block bootstrap length 300; sensitivity blocks 60/120/240/300.
- Chronological-period HAC summaries at all four lags.
- Fixed-offset 60-session sampled-origin diagnostic with HAC lag 4, because its 240-session formation windows still overlap across four sampled lags.
- A positive primary verdict requires both HAC p<0.05 at lag 299 and a positive lower bound of the 300-session block-bootstrap 95% interval.

New machine output: inference_sensitivity.csv. The design, README, runner and synthetic tests were updated. The corrected full-data run has not yet been executed by the assistant or the user. User must pull, run tests and rerun the experiment, then push updated outputs. Do not start volatility sizing / Layer 2 before reviewing the corrected inference. No new selector, feature, horizon, or parameter search was introduced.


## 2026-12-04 | Second RS inference review: HAC missing-date normalization

After the user pushed the 299-lag / 300-block rerun, code review found a second issue in the HAC implementation. The lag-j term averaged products only over available lagged pairs, then divided the long-run variance by the number of valid observations. With missing calendar dates this does not use a consistent denominator. The corrected estimator uses the sum of valid centered lagged products divided by the valid sample size, so the final variance of the sample mean has the appropriate normalization. The circular block-bootstrap code is unchanged by this defect.

Committed correction: HAC pair-product sum / n_valid; added a synthetic unit test with an explicit hand-calculated expected standard error. Updated README and design. The pushed report is marked provisional: its HAC SE/p-values must be recalculated; its 300-session bootstrap interval is unaffected by this specific code correction but the joint pass gate remains open. Latest user action: pull main, run the RS tests and full experiment, then push regenerated report and CSVs. No Layer 2 until review. Assistant has not run the local test suite or user's full data.


## 2026-12-04 | RS selector frozen; Layer 2 RV sizing design proposed

### User decision
The user confirmed that the RS 240/60 TOP10 selector is accepted and frozen. No further RS tests or parameter exploration are requested. The Research Agent's persistent context belongs in `dstark713-oss/pipeline`; do not write Research Agent context into `biz` or modify other agents' instructions/memory.

### RS checkpoint
- Mean advantage over matched random: +135.7 bp per 60-session forward relative outcome.
- HAC lag 299: n=4,010, p=0.000501; 300-session block-bootstrap 95% CI +53.4 to +207.4 bp.
- Sensitivity settings remained positive. Coverage did not favor RS.
- 2020–2026 estimate was weaker and not significant; name-concentration diagnostics are preliminary.
- This is a historical selector result in PIT TOP50, not proof of tradable alpha. Adjusted returns do not reinvest cash dividends; costs/slippage/capacity/live execution are excluded. The 240/60 choice was selected after historical inspection.

### Next design
Created `docs/research/models/LAYER2_RV_SIZING_FALSIFICATION_DESIGN_01.md` as a proposal only. No code is authorized yet.

Core experiment: same frozen RS TOP10 and same dates; compare equal 10% weights against RV60-based sizing using full PIT TOP50 quintiles and fixed weights Q1–Q5 = 10%, 7.5%, 5%, 2.5%, 0%, with residual cash. Add a within-date random permutation control preserving the exact weight multiset/cash share to separate information in the volatility assignment from simply reducing exposure. Use non-overlapping 60-session rebalance periods and matched paths.

The proposal uses existing RV60 construction, no lookback/schedule search, and no ML. Report CAGR, realized volatility, MDD, Sharpe/Calmar, cash/invested exposure, turnover, coverage and terminal-event exposure. The remaining decision before approval is the exact pass criterion for the return/risk trade-off, plus confirmation of the proposed missing-RV treatment and fixed rebalance offset.

ML remains downstream: only after Layer 2 evaluation, Layer 3 forecasts direction of change in each instrument's own RV; Layer 4 is a later binary veto. Do not start ML now.

## 2026-12-04 | Layer 2 RV60 sizing approved and implemented

### User decision
The user approved implementation of the Layer 2 experiment with two explicit changes to the proposal:
- Do not predefine a numeric compromise between risk reduction and return sacrifice. Inspect the realized risk-profile changes and decide from the evidence after the run. This is exploratory decision-making, not confirmatory testing against a predeclared numeric success threshold.
- If a selected RS name has missing RV60, retain its baseline 10% weight and flag it. Missing volatility data is not a sell signal.

Rebalance timing is mechanically anchored at the first valid RS TOP10 date, then every 60 source-calendar sessions. The signal is formed after close t; positions earn returns from t+1.

### Frozen implementation
Published modular package: `scripts/experiments/rs_rv_sizing/`
- `config.py`: 240-session RS, RV60, 60-session rebalance, TOP10, weights 10/7.5/5/2.5/0, 250 randomized assignments, fixed seed.
- `data.py`: read-only SQLite adjusted-price loading, PIT membership, strict adjacent log returns, established RC-001 pause/terminal marking.
- `signals.py`: frozen RS TOP10 selection and balanced RV60 rank quintiles across the full signal-valid PIT TOP50 cohort; SECID resolves ties.
- `portfolio.py`: equal-weight A, RV-sized B, randomized weight-assignment C; fixed quantities between rebalances, cash accounting, turnover and path metrics.
- `inference.py`: calendar-preserving HAC and circular block bootstrap (60 primary / 120 sensitivity).
- `run.py`: experiment orchestration and report generation.
- `tests/test_layer2.py`: six synthetic tests.
- `README.md`: run instructions and experiment contract.

A/B use the same frozen RS TOP10 names and dates. C permutes the exact date-specific B weight multiset across those same ten names, preserving invested capital and cash share. The random control uses 250 fixed-seed full-path permutations.

The 240-session warm-up history is retained when calculating the first RS signal; portfolio return paths begin at PIT membership start. Signal RV uses strict adjacent adjusted-close log returns. Portfolio marking follows RC-001: carry the last valid close through pauses, recognize the cumulative move on resumption, and infer zero recovery after 60 source sessions without a later valid quote. The latter remains a proxy, not an official delisting feed.

### Validation and execution boundary
Six synthetic tests passed in the assistant's scratch environment. Syntax compilation also passed. These checks do not use the user's local SQLite/Parquet history. The assistant has not run the full experiment against the user's data. Next action is user-side pull, test execution and full experiment run, then push outputs for review.

No Layer 3 volatility-direction model is authorized before Layer 2 results are reviewed.


## 2026-12-04 | Layer 2 report-writer crash: boolean quantile aggregation

User executed the full Layer 2 run through stage 7/7. The simulation completed; report generation crashed while summarizing the 250 randomized-control metric rows. calculate_metrics() includes the boolean field path_complete. Generic DataFrame aggregation with quantile interpolation attempted arithmetic on booleans and raised NumPy TypeError: boolean subtract.

Fix committed to scripts/experiments/rs_rv_sizing/run.py:
- Restrict mean/median/p05/p95 aggregation to numeric non-boolean columns.
- Write boolean diagnostics separately as true count, n, and true share to random_control_boolean_summary.csv.
- Do not silently cast boolean status to 0/1 and interpolate it as a metric distribution.

The crash occurred after A/B/C simulation, at report aggregation. The traceback does not prove that every prior output was fully written or internally complete; rerun the corrected command to regenerate a consistent artifact set.

Commit: 9c8a3b2693d02800e3b1abf9ff06200d7f403b68.

Assistant inspected the runner and metric schema from GitHub and patched the exact failing stage. It did not execute the full local dataset run or the user's test suite. User should pull, run synthetic tests, then rerun the full Layer 2 experiment and push outputs for review.


## 2026-12-04 | Layer 2 RV60 sizing results reviewed

User pushed the successful full-history run and compact artifacts under `docs/research/models/results/rs_rv_sizing/`. Reviewed report, portfolio metrics, paired inference, period table, random-control distribution and runner logic. No independent local DB rerun.

### Observed A/B trade-off
- A equal-weight frozen RS TOP10: CAGR 3.7618%, annualized vol 27.4298%, MDD -74.5632%, Sharpe 0.2749, Calmar 0.05045, ending wealth 2.1599.
- B RV60 sizing: CAGR 1.3921%, vol 10.7042%, MDD -46.5700%, Sharpe 0.1830, Calmar 0.02989, ending wealth 1.3341; mean invested 40.884%, mean cash 59.116%.
- B reduced realized volatility by 16.73 pp (~60.9%) and made full-period MDD 27.99 pp less deep, but surrendered 2.37 pp CAGR and lowered Sharpe/Calmar. This is substantial de-risking/exposure reduction, not better return per unit risk.
- Both A/B have 5255/5255 marked valid days; 70 recorded rebalances and 18 missed-signal rebalance dates. Complete marked path should not be mistaken for every scheduled rebalance having executed.

### Paired inference
- A−B mean daily return difference 0.00022146; HAC lag59 p=.2013; block-bootstrap mean-difference intervals include zero at both block60 and block120. The observed CAGR gap is descriptive, not a statistically established return penalty.
- Annualized volatility difference B−A bootstrap 95% CI is [-20.06,-13.45] pp at block60 and [-20.66,-13.15] pp at block120; large risk reduction is stable across reported sensitivities.

### Randomized assignment control C
C randomly permutes B's exact per-date weight multiset across the same RS TOP10 names, retaining each rebalance's total invested/cash share. Across 250 fixed-seed full-path permutations:
- B CAGR percentile 50.0%; C mean CAGR 1.374% vs B 1.392%.
- B volatility percentile 0.0%, below all 250 randomized assignments; C mean vol 11.573% vs B 10.704%.
- B raw MDD percentile 34.8%; C mean MDD -44.84% vs B -46.57%, so B does not show a drawdown advantage over the random assignment distribution.
- B Sharpe percentile 52.8%; C mean 0.1757 vs B 0.1830, essentially typical.
- B−mean-C daily return HAC p=.934.
Percentiles are finite 250-draw diagnostics, not a predeclared confirmatory p-value. Interpretation: assigning lower weights to higher-RV names specifically suppresses realized variance beyond the matched weight/cash multiset; it does not demonstrate improved CAGR, Sharpe or drawdown versus random assignment.

### Period summaries
B reduces volatility and MDD magnitude in each broad period. CAGR B/A: 2005–12 +0.93%/-2.85%; 2013–19 +6.37%/+17.99%; 2020–26 -2.96%/-2.63%. The risk-control effect is directionally persistent; return advantage is not. Periods are descriptive, not independent OOS tests.

### Decision / handoff
Layer 2 is retained as a **static realized-volatility suppression baseline**, not accepted as a generally superior allocation rule or validated strategy. Proceed to Layer 3 **design proposal only**: predict direction of change in each selected instrument's own RV and shift sizing one quintile up/down, with static B and random/no-skill direction controls. The design must test risk/return efficiency and not count simply increased cash or lower volatility as sufficient success. No code before design approval. Layer 4 remains deferred.

Canonical review: `docs/research/models/results/rs_rv_sizing/LAYER2_REVIEW_01.md`.


## 2026-12-04 | Layer 3 implementation authorized and committed

User clarified benchmark: pure frozen RS TOP10 equal-weight (10% per name). Layer 2 B is rejected as a primary comparator because its apparent drawdown/volatility improvement is predominantly lower exposure and its CAGR/Sharpe/Calmar did not demonstrate capital efficiency. Static Layer 2 weights remain the action-map baseline/context only.

Implemented modular package `scripts/experiments/rs_rv_direction/`: configuration, data adapter reusing Layer 2 read-only loaders, forward RV60 targets, PIT cohort features (EDA2-derived core/tail/cross-sectional/liquidity/rank state), expanding walk-forward logistic and shallow GB models, one-quintile action mapping with 0.55/0.45 abstention, pure RS benchmark, dynamic portfolios, exact date-wise randomized weight-multiset controls, block bootstrap/Holm utilities, runner, README and synthetic tests.

Code is committed in small file/module commits, not a monolithic patch. **No local tests or SQLite/Parquet run performed**; inspect and run locally before interpreting outputs. The run reports forecast score and portfolio utility separately.

## 2026-12-04 — Research context boundary correction and Level 1 Stage 3 approval

Research Agent persistent memory, experiment checkpoints, technical findings, and active research plan belong exclusively in pipeline/llm_memory/research_agent/. Do not write research notes or checkpoints into biz; business repo may retain strategic monetization intent only. Previous practice of committing research checkpoints in biz was wrong and is being removed.

Current approved workflow is Level 1 Stock Picking:
- Stage 1 targets implemented and user-run: 611,109 target rows across horizons 5/20/60; explicit missing/out-of-range states.
- Stage 2 ten-feature contract implemented; user reports script passed.
- Stage 3 temporal splits and baselines approved for implementation. Expanding chronological folds; four 10% OOS blocks after initial 50%; final 10% locked; horizon-specific label maturity/purge; no redundant universal embargo. Baselines: frozen RS TOP10, 250 matched random TOP10 draws, equal-weight PIT TOP50 reference.
- Refine portfolio-vs-ranking metric boundaries and verify canonical RS cadence before coding.


## 2026-12-04 — Level 1 Stage 3 implementation

Implemented and committed temporal session manifest, fold windows with horizon-specific label maturity, frozen RS TOP10 and equal-weight PIT cohort outcomes, 250 reproducible matched random TOP10 draws, standalone CLIs and synthetic tests. Commit ca2a04aad521d0209a636fcb029d3c1400dd152c. Implementation does not calculate portfolio CAGR/Sharpe/MDD or infer significance from overlapping outcomes. Awaiting user-local tests and artifact generation. Next design stage is deliberately not assumed; agree the model evaluation protocol after inspecting these artifacts.


## 2026-12-04 | Stage 3 baseline runtime optimization

After the first full-data baseline run remained silent for 20–30 minutes, source review found repeated date/draw RNG initialization inside the horizon loop and accumulation of millions of Python dictionaries before any output was written.

Corrected implementation:
- Generate each date's deterministic random TOP10 draws once and reuse the exact same selections across horizons 5/20/60. The seed, candidate cohort, draw count, and sampling-without-replacement definition are unchanged.
- Process bounded batches of 100 formation dates.
- Stream Parquet row groups incrementally instead of holding the full random-draw output in memory.
- Print processed-date and row-count progress after each batch.
- Added a synthetic parity test confirming batched output equals the in-memory API output.

Commits: edb1cfef06b5c4e033e286f6079d05971a142825, 1cab94cf19b8d7d00e6dea0acab8f8100a793754, d6fad6c6f99c550fe099fed31bb90a8934f4177d. Assistant has not run the local test suite or full-data baseline; user must pull, run tests, then rerun.


## 2026-12-04 | Level 1 Stage 3 local artifact generation completed

The user reported successful local execution of both Stage 3 builders.

Temporal split manifest:
- 5,496 sessions total.
- 2,748 initial-history sessions (50%).
- 2,198 OOS sessions across four sequential folds (40%).
- 550 final lockbox sessions (10%).
- Horizons 5/20/60.

Baseline artifacts:
- 32,976 selector rows.
- 4,122,000 matched random-draw rows.
- 250 date-wise draws, seed 20261204.
- Random selections are generated once per date and reused across horizons.

These console outputs establish successful artifact generation and row counts only. They do not expose empirical performance comparisons. The Parquet files remain local and ignored by Git; do not ask the user to upload them.

Added `baseline_review.py` and `cli/review_baselines.py` to generate a compact human-readable fold/horizon report from the local Parquets and temporal manifest. The report compares frozen RS, equal-weight PIT TOP50, and matched random draws; includes outcome coverage and date-paired RS-minus-random descriptive differences; keeps the final lockbox separate; and explicitly avoids significance claims. It writes to `docs/research/models/results/stock_picking/LEVEL1_STAGE3_BASELINE_REVIEW.md`.

Synthetic tests were authored but have not been executed in the user's local environment. Next action: user pulls latest main, runs the test suite and review CLI, then commits/pushes the generated Markdown report. Review empirical baseline behavior before designing Stage 4 model evaluation. Do not start model training yet.


## 2026-12-04 | Stage 3 baseline review unit correction

User ran the Stage 3 split/baseline builders successfully and executed the review test suite. Seven tests passed; `test_fold_summary_and_random_reference` exposed a units bug: paired RS-minus-random differences were stored in columns named `_bp` while still in decimal-return units. Corrected both relative and raw paired differences by multiplying the date-paired mean difference by 10,000. Added an explicit synthetic assertion for both fields. Commits: 3070aac09dcb5793af883de70c11c3df521dfbca and eca9ed90c2f54c2ad541bf78a5dd68773b9b39bc. User-side rerun remains pending; do not claim tests pass yet. Once tests pass, run `python -m scripts.experiments.stock_picking.cli.review_baselines` and inspect the generated Markdown report. No Stage 4 model design until empirical Stage 3 baselines have been reviewed; keep final lockbox separate.


## 2026-12-04 | Level 1 Stage 4 model training implemented

User authorized implementation after reconciling the current approved Three-Level Model Research specification with the earlier Stage 4 suggestion. The agreed question is model-level incremental information, not standalone feature IC or a requirement that each feature beat frozen RS.

Added:
- docs/research/models/LEVEL1_STAGE4_MODEL_TRAINING_DESIGN_01.md
- scripts/experiments/stock_picking/model_training.py
- scripts/experiments/stock_picking/model_review.py
- scripts/experiments/stock_picking/cli/train_models.py
- scripts/experiments/stock_picking/cli/review_models.py
- scripts/experiments/stock_picking/tests/test_model_training.py

Stage 4 evaluates all A/B/C targets at horizons 5/20/60 separately. Current Stage 2 features are grouped into past returns (5), cross-security (3), risk control (1), and PIT liquidity (1). Frozen RS reference rank is excluded from model inputs. Activity remains excluded after DM-002's primary null result; other candidate families absent from the ten-feature Stage 2 artifact are explicitly deferred rather than silently engineered.

Model ladder: Ridge / regularized logistic and shallow histogram gradient boosting. Experiment order: family-only models, combined pool, leave-one-family-out ablations, and six two-family nonlinear interaction checks. All specifications use the same complete-case PIT cohort; no imputation. Existing expanding temporal folds and horizon-specific label maturity are retained. Date-level metrics are stored for all specifications; security-level predictions are stored for combined models only.

No code tests or user-local model run have been executed yet. Do not claim Stage 4 passed. Next action: user pulls, runs the test suite, executes train_models, then review_models; inspect the generated Markdown before deciding on inference and economic evaluation. Stage 3's final 10% was already inspected in the baseline report and is not an untouched independent confirmation sample.


Stage 4 implementation refinement: added a constant no-skill baseline and the frozen RS 240/60 rank as an external score reference on the identical complete-case cohort. RS remains outside the ML input pool. The review now writes paired date-level deltas for combined ML vs RS, full vs family ablation, and pair vs best single-family model. These are descriptive comparisons, not significance tests.


## 2026-12-04 | Level 1 Stage 4 empirical review completed

The user generated and pushed the human-readable Stage 4 report:
`docs/research/models/results/stock_picking/LEVEL1_STAGE4_MODEL_REVIEW.md`
Report commit: `9cff40b86761844ac481c7f1ef9cd6af4ddfc917`.

Stage 4 ran the approved model-level incremental-information experiment. The evaluation unit is the formation date; securities inside a date are not treated as independent observations. Four sequential OOS folds are the primary evaluation period. The final 10% lockbox was already inspected in Stage 3 and is not an untouched confirmation sample.

Main empirical observations from the report (descriptive; no dependence-aware inference or multiplicity correction yet):

- The clearest candidate is Target B + Ridge + combined ten-feature model at H=20 and H=60.
- Against the frozen RS 240/60 external rank, paired mean Top-10-lift deltas for Target B / Ridge were:
  - H=20: +0.01737; fold means were positive in all four OOS folds (+0.01407, +0.00860, +0.01108, +0.03572).
  - H=60: +0.01685; fold means were positive in all four OOS folds (+0.02301, +0.00704, +0.01419, +0.02317).
  - Because Target B is a percentile/rank target on a 0–1 scale, these correspond descriptively to about +1.74 and +1.69 percentile points in Top-10 lift relative to RS. They are not percentage returns.
- The paired-date share favoring Ridge over RS was approximately 58.8% at H=20 and 57.1% at H=60 (unweighted average of fold shares). This is a modest edge, not a decisive separation.
- Spearman improvement was less stable: the average paired deltas were only +0.00717 at H=20 and +0.00380 at H=60, with positive fold means in only two of four folds at each horizon. The apparent benefit is more concentrated in the top of the ranking than across the entire cross-section.
- H=5 did not show the same fold consistency in Top-10 lift.
- Ridge is the more promising model family. HistGradientBoosting did not show a stable advantage over RS or the simpler linear model.
- In Ridge full-vs-ablation comparisons for Target B, removing PIT liquidity reduced Top-10 lift in all four fold means at both H=20 and H=60. Mean full-minus-ablation deltas were +0.00825 (H=20) and +0.01185 (H=60). This is a candidate conditional contribution, not yet statistically established.
- Cross-security family contribution was mixed at H=20 and negative on average at H=60. Risk-control contribution was small. Past-return family contribution was near zero at H=20 and negative on average at H=60. These observations are descriptive and must not be used as post-hoc feature-selection rules without adjusted inference.
- Pairwise nonlinear family models did not establish stable complementarity. Do not expand the nonlinear model tournament on this evidence.

Interpretation:
Target B is the future cross-sectional percentile/rank of a security within the same formation-date PIT cohort. It asks which securities outperform their peers, not whether a security earns a positive absolute return. A 90th-percentile outcome means the security outperformed roughly 90% of its contemporaneous eligible cohort; it is not a 90% return or a 90% probability of profit.

No significance, profitability, tradability, or causal feature claim is established by Stage 4. The Stage 4 results are a promising predictive-ranking signal that now needs dependence-aware inference and correction for the broad model/target/horizon search.

A proposed Stage 5 design is documented separately at `docs/research/models/LEVEL1_STAGE5_INFERENCE_DESIGN_01.md`. It is a proposal only; no Stage 5 code or execution is authorized by this journal entry.


## 2026-12-04 | Level 1 Stage 5 inference results reviewed

Source report: `docs/research/models/results/stock_picking/LEVEL1_STAGE5_INFERENCE_REVIEW.md`, committed by the user in `4a121206d0890e9d4dc0afd7d55901445e3a59d3`. The report contains the complete 18-test primary family, 72 ablation comparisons, fold/leave-one-fold-out diagnostics and block-bootstrap sensitivity.

### Primary result
**Target B + Ridge, H=20 clears the predeclared Stage 5 selector gate against frozen RS 240/60.**
- 1,904 paired OOS formation dates across wf1–wf4.
- Mean paired Top-10-lift advantage: +0.016532 (about +1.65 percentile points on Target B's 0–1 rank scale; not a return percentage).
- HAC(299) 95% CI: [+0.007933, +0.025130]; raw p=0.000167706.
- Holm-adjusted p=0.00301871 across all 18 combined-vs-RS comparisons.
- Positive mean delta in all four folds; all four leave-one-fold-out pooled means remain positive.
- Moving-block bootstrap 300-session interval: [+0.011413, +0.021428], with no non-positive bootstrap means among 1,000 replicates. The 120/240/300 block-length sensitivity results are all reported.

### H=60
Target B + Ridge H=60 is **inconclusive**, not a pass:
- N=1,864; mean delta +0.016653.
- HAC(299) 95% CI [+0.001666, +0.031640], raw p=0.0294362.
- Positive means in all four folds and all leave-one-fold-out estimates; 300-session bootstrap interval [+0.004400, +0.022717].
- However Holm-adjusted p=0.500416 across the full 18-test family. The predeclared multiplicity gate is not cleared. Do not claim H=60 confirmed.

### Feature-family inference
None of the 72 full-vs-family-ablation comparisons clears the separate Holm correction and robustness gate. For Target B + Ridge H=20, the raw full-minus-ablation mean deltas are positive for cross-security (+0.005548), PIT liquidity (+0.008036), and risk control (+0.001351), while past returns is slightly negative (-0.000755); none survives Holm (adjusted p-values 1, 0.901, 1, and 1 respectively). These are not established feature-family contributions. Do not claim PIT liquidity or another family is independently proven important. The combined model's selector edge is supported; attribution remains unresolved. Do not infer synergy from the failed ablation tests.

### Scope and interpretation
- This validates one rank-based selector configuration for one horizon against the frozen RS reference, not an absolute-return forecast, profitable trading strategy, or portfolio.
- Stage 5 excludes the final lockbox for the stated prior-inspection reason.
- The report confirms a full-data inference run was performed. The repository report does not include captured unittest output, so test-suite success remains unverified unless separately supplied.
- No portfolio test is authorized. User's sequence remains: Level 1 selector → Level 2 market regime → Level 3 sizing → portfolio evaluation only after Levels 1–3 are researched and frozen.
- Immediate research status: Level 1 has one supported candidate (Target B + Ridge, H=20). Next work is to design Level 2 regime research using this selector; do not jump to sizing or portfolio evaluation.


## 2026-12-04 | Level 2 Breadth × Dispersion approved and implemented

### User decision
The user approved the Level 2 statistical-inference and engineering proposal in full. The scope remains quantitative panel research only. Macroeconomics, fundamentals, trader technical indicators, selector changes, sizing and portfolio testing are excluded.

### Frozen classifier
- Breadth: trailing 20-session mean of daily PIT TOP50 positive-return share minus negative-return share.
- Dispersion: trailing 20-session median of daily cross-sectional MAD.
- High/low dispersion threshold: median of the previous 240 smoothed-dispersion observations, strictly excluding the current date.
- Four deterministic states; no regime label during warm-up.
- No threshold tuning against selector outcomes.

### Frozen outcome and inference
- Paired date-level delta: Target B + Ridge H20 Top-10 lift minus frozen RS 240/60 Top-10 lift.
- Same OOS dates and Stage 4 complete-case cohort; fail closed if selector date sets differ.
- Confirmatory folds: wf1-wf4 only. Exclude final_lockbox.
- Primary omnibus: factorial regression of delta on binary breadth, binary dispersion and their interaction; joint HAC/Newey–West Wald test, lag 299.
- Three predeclared contrasts (breadth effect, dispersion effect, difference-in-differences interaction), Holm correction across three.
- Four conditional regime mean estimates with HAC uncertainty and Holm correction across four.
- Minimum cell count: 100 dates overall and 20 dates per OOS fold. Otherwise descriptive only.
- Moving-block bootstrap within folds, lengths 120/240/300, 1,000 replications.

### Implementation
- Design: docs/research/models/LEVEL2_REGIME_DESIGN_01.md
- Code: scripts/experiments/stock_picking/level2_regime.py
- Runner: scripts/experiments/stock_picking/cli/run_level2_regime.py
- Tests: scripts/experiments/stock_picking/tests/test_level2_regime.py
- Execution context and reasoning standard: llm_memory/research_agent/06_LEVEL2_REGIME_IMPLEMENTATION.md

The runner reuses the existing PIT TOP50 panel, adjusted-price SQLite loader in read-only mode, and Stage 4 daily_model_metrics.parquet. It does not rebuild EDA2, earlier stages, panel data or SQLite. Machine outputs remain local/ignored; the human report is committed only after the user runs and reviews it.

### Verification status
- Synthetic tests passed in the assistant's isolated working environment: warm-up and strictly historical threshold, paired selector date matching, lockbox exclusion, fail-closed unmatched dates, and inference/bootstrap output.
- The full-data experiment has not been run by the assistant because the user's local Parquet and adjusted SQLite files are unavailable in this runtime.
- Do not record empirical Level 2 findings until the user runs the CLI and the generated report is reviewed.

### Reasoning quality standard
The user explicitly asked that the quality of the 2026-12-04 Level 2 design discussion be treated as an example for future research work. Preserve its method: define the question and decision relevance; freeze scope and exclusions; reuse existing evidence; reject elegant but economically/statistically weak constructions; freeze estimand, definitions, thresholds and sample before outcomes; respect time dependence and the actual observational unit; keep engineering proportional; fail closed on data mismatches; separate descriptive, confirmatory and economic claims; do not skip the selector → regime → sizing → portfolio sequence; state execution limitations honestly; and after null/inconclusive results move to the next meaningful hypothesis rather than endless diagnostics.


## 2026-12-04 | EDA2 review: market scale persistence and regime hypothesis

### Source and review scope
Claude performed a read-only review of existing repository artifacts: EDA2_RESULTS_COMPILATION, block 3 and 4 reports, block 4 period/year summaries, Level 2 design/review, RC-001 Part 1, RC-002 systemic dependence, and DM-001 falsification review. Blocks 1, 2, 5–7 were known only through the compilation. No code, calculations, or new data were run. Claude explicitly noted that Level2 report figures were accepted as written because run metadata was absent and the research journal's local-run/review requirement could not be verified from the report.

### Evidence extracted
- Cross-sectional MAD ACF: 0.55 lag 1, 0.47 lag 5, 0.32 lag 20; cross-sectional std ACF: 0.49 / 0.32 / 0.23. This supports persistent, slowly decaying variation in panel dispersion.
- Per-security absolute-return ACF median 0.253 at lag 1; BH significance reported for 97% of securities. Supports volatility clustering at instrument level.
- Annual MAD summaries show elevated scale in selected historically stressful years (including 2008, 2015, 2022), but the historical event mapping is Claude's retrospective interpretation, not metadata in the artifacts.
- Daily positive/negative breadth shares have near-zero ACF over lags 1–20 (-0.012 to +0.019); average negative share 50.21%, positive 48.24%.
- Median pairwise correlation around 0.24–0.25, 7.9% of measured pairs negative; only 5,390 of 22,791 pairs estimated. These are pooled historical summaries, not time-varying dependence evidence; spectral output absent.
- Level 2 Breadth × Dispersion forward-mean-return omnibus Holm p=0.92 across horizons; no pairwise contrast passes Holm. The 60-session negative-breadth/high-dispersion vs negative-breadth/low-dispersion contrast is -4.4 pp, raw p=0.069, Holm p=0.412. Exploratory, not confirmation.
- The Level 2 outcome is future mean return of the PIT TOP50 cohort. It does not test future volatility, downside tails, correlation/dependence, or selector quality.

### Research interpretation
The strongest existing EDA lead is persistence in the *scale* of cross-sectional and instrument-level movements. This is a credible research object, but does not establish two discrete states or a predictive Stress/Normal classifier. Continuous volatility clustering may explain the evidence without discrete regime switching.

Risk-On/Risk-Off defined by breadth sign is not supported as a validated regime: daily breadth is not persistent and the existing Level 2 forward-mean-return test does not distinguish its four Breadth × Dispersion states. This is not proof of no effect; the test's estimand and power limit the conclusion.

Do not conflate:
- cross-sectional dispersion (MAD) with systemic market risk;
- per-security volatility persistence with predictability of future panel-wide stress;
- pooled pairwise correlations with time-varying systemic dependence;
- RC-001 Part 1 cross-sectional ranking of securities by volatility with a panel-level market-state forecast.

### Working hypothesis and next research question
Working lead: characterize a **Market Risk State** first as a continuous measure of movement scale, with systemic dependence as a separate possible dimension. Do not pre-commit to binary Stress/Normal or Risk-On/Risk-Off labels.

Next meaningful question, subject to a separate design: does the currently observed panel scale contain information about *future panel scale*? A distinct follow-up can examine whether scale expansion co-occurs with increased cross-sectional dependence. Only after establishing these properties should we ask whether discrete states add explanatory or economic value.

Potential sequence:
1. Test persistence/forecastability of future panel scale against simple baselines.
2. Examine time-varying cross-sectional dependence and its relationship to scale.
3. Compare continuous representation against discrete states only if data justify it.
4. Evaluate relevance to downside risk and the frozen selector only after the risk-state object is validated.

No implementation or new calculation is approved by this review. Do not alter the active selector/sizing sequence or start portfolio testing. The next step is research design discussion, not coding.

### Source caveats
- Claude notes `06_LEVEL2_REGIME_IMPLEMENTATION.md` is stale relative to design 01 and should not be used to reinterpret current Level 2.
- `RC001_PART2_DIAGNOSTIC_REPORT.md` is superseded due to PIT-limited price-source issue; do not rely on its CAGR/MDD exclusion figures absent corrected run.
- Annual crisis-year labels are retrospective interpretation, not sourced event annotations.


## 2026-12-04 | Level 2 redesign proposal: binary panel-direction ML

### User decision
The user accepted the proposed research direction for the next work session: replace the current regime-filter framing with a direct binary prediction task. The user asked to commit the proposal now and build tomorrow. This is approval to preserve the design direction, not authorization to implement code or run experiments today.

### Proposed target and decision rule
- Predict whether the equal-weight PIT TOP50 panel return over a fixed future horizon is positive or non-positive.
- Define the binary label from the forward equal-weight panel return: 1 if return > 0, otherwise 0.
- Treat horizons 5, 20 and 60 sessions as separate tasks, not one pooled target.
- Inputs must be available as of formation date; preserve PIT membership and strict temporal ordering.
- If predictive skill is demonstrated out of sample, test a deliberately binary exposure rule: predicted up -> 100%; predicted non-up -> 0%.
- If no robust predictive signal is demonstrated, close this Level 2 direction and record that the current supported research result is the Level 1 RS Ridge selector. Proceed to the already-agreed portfolio evaluation of that selector rather than inventing another regime construct.

### Validation principles to freeze before implementation
- Compare against constant-prevalence/no-skill and simple statistical baselines before more complex ML.
- Use chronological walk-forward validation, horizon-specific label maturity and purge/embargo for overlapping forward outcomes; no random row split.
- Keep all transformations and model fitting within each training fold.
- Evaluate probability quality (Brier score, log loss, calibration) and directional discrimination/accuracy against baselines; do not rely on accuracy alone.
- Freeze the probability-to-action threshold before OOS evaluation; initial candidate is P(up) > 0.5 for 100%, otherwise 0%.
- Any economic test must compare with constant 100% exposure and account for cash yield/opportunity cost, trading costs and execution timing.
- The 100%/0% rule is a research test, not a live allocation instruction.
- Do not use the target's future return, future volatility or future panel composition as features.
- Define equal-weight panel return construction, PIT cohort, missingness, delisting/terminal-price treatment and rebalance timing explicitly before coding.

### Scope boundary
- No Market Risk State / MAD regime classifier implementation for now.
- No multi-state labels, continuous allocation, threshold tuning, or portfolio optimization.
- No coding, calculations, or experiment execution was performed as part of this design discussion.
- After tomorrow's design freeze, implementation requires explicit user go-ahead.



## 2026-12-05 | Panel-direction design revision and feature-pool governance

User approved a revised design direction and requested it be committed. Key corrections to the prior proposal:
- Feature pool is not restricted to EDA-discovered effects. EDA describes observed data properties but is not assumed to exhaust the hypothesis space; structurally/methodologically motivated features may be proposed too.
- No feature family receives privileged status. Momentum is allowed only as one explicitly justified candidate family among others; it is not an assumed baseline truth and must not enter merely through trading folklore.
- Features must have a documented rationale/source class: EDA-derived, mathematical/statistical structure, or explicit economic/mechanistic hypothesis. Avoid ad hoc folklore and uncontrolled feature fishing. Freeze the pool and analysis plan before outcome evaluation; account for model/feature selection multiplicity.
- Linear and nonlinear models are equal-status candidates (regularized logistic and a bounded gradient-boosting implementation), evaluated under identical splits, features, baselines, and inference gates. Boosting is not merely a challenger.
- Economic test is not run on the panel predictor in isolation. First establish statistical predictive skill with dependence-aware OOS inference. Only after passing does the full pipeline receive economic evaluation: frozen Level-1 RS Ridge selector produces candidate allocation; panel-direction signal gates exposure to 100% or 0%. Compare the whole orchestrated pipeline with relevant baselines and account for execution, turnover, cash yield and costs. No separate economic gate-search for panel classifier.
- If panel-direction models fail the statistical gate, close this branch and evaluate the supported RS Ridge selector portfolio as previously agreed; do not rescue the null with new regimes/features.
- This commit records design governance only. No feature list is frozen, no Claude review is completed, and no implementation or execution is authorized by this entry.


## 2026-12-06 | Panel-direction implementation authorization

User approved implementation and clarified operating boundaries:
- Remove the broad engineering/data inventory stage. The dataset has already been inventoried. If concrete dataset defects surface during implementation or user execution, diagnose and fix those specific defects; do not repeat the audit.
- Remove shadow-prospective validation. This is an inference tool for the portfolio agent, not a standalone trading model.
- The complete tool must include runtime monitoring, designed near the end and before the final output contract. It must report degradation when invoked by the portfolio agent.
- Assistant writes and commits code directly to this repository. User pulls, runs locally, pushes generated human-readable results/reports, and Research Agent reviews those docs.
- Raw Parquet/SQLite outputs remain local and ignored.
- Approved design: adjusted prices only, dividend/total-return limitation documented; B20 retained as challenger; compact feature pool accepted; historical walk-forward followed by dependence-aware inference; other technical decisions delegated.
- Statistical gate precedes economic evaluation. If passed, economics are tested only on the complete frozen RS Ridge TOP10 × panel-direction gate × exposure orchestrator. No standalone classifier economic test.
- The tool provides a forecast to the portfolio agent; it does not execute trades or independently allocate capital.

Implementation progress:
- Added Stage 1/2 target and feature dataset construction under `scripts/experiments/panel_direction/`.
- Code is published but has not been run against the user's local SQLite/Parquet data. No empirical result is claimed.
- User execution is the next checkpoint. Review the pushed Markdown report before implementing walk-forward/model stages.


## 2026-12-06 | Panel-direction Stage 3 validation infrastructure implemented

### User correction and frozen order
The user corrected the sequence: Stage 3 is validation infrastructure, not model training. The order is now:
1. Build/test expanding walk-forward infrastructure, horizon-specific label maturity and purge, train-only preprocessing, baseline definitions, exact OOS schedule and pre-specified comparison family.
2. Only after Stage 3 review, train Logistic Regression and Gradient Boosting across the frozen specs.
3. Only after OOS predictions, perform dependence-aware inference and multiplicity correction.
4. Only after the statistical gate, consider the complete RS Ridge TOP10 × panel-direction × exposure orchestrator economic test.

### Implemented on main
- `scripts/experiments/panel_direction/validation.py`: horizon-specific expanding folds, strict label maturity (`target_date < test_start`), at least H sessions purged, fold manifest, prevalence and sign-last-block OOS baselines, train-only imputation/scaling helper, frozen-spec validation.
- `scripts/experiments/panel_direction/run_validation.py`: reads Stage 1/2 local Parquets; writes fold manifest, OOS baseline predictions and a human-readable report. No model fitting.
- `scripts/experiments/panel_direction/tests/test_validation.py`: synthetic tests for chronology, non-overlap, horizon-specific maturity, purge, identical baseline rows, missing-baseline fallback, train-only preprocessing and frozen specs.
- `config.py`: frozen comparison family of Core, Core + DD240, Core + B20, Core + DownShare60, Core + QS20 and Core + rho60; both primary algorithms run on every spec for all three horizons.
- Updated README, implementation plan and next steps to reflect the corrected sequence.

### Stage 3 defaults and interpretation
- Initial train fraction 50%; sequential OOS blocks 10% of formation dates. These are explicit runner parameters.
- Training labels are eligible only when their forward target date is strictly before the first OOS formation date. This is horizon-specific and removes at least H immediately preceding formation sessions.
- Prevalence baseline is the matured training-fold positive-label share.
- Sign-last-block baseline is the sign of R(0,5); missing values fall back to training prevalence.
- Both baselines share exactly the same OOS observations.
- Six frozen feature specifications × two co-equal algorithms × three horizons. No ad hoc search/tuning.
- Preprocessing helper fits imputation and scaling on training rows only.

### Verification status and next action
Code and synthetic tests are published. The Research Agent has not executed the tests or the full local runner in the user's data environment; no test pass or empirical predictive result is claimed. User should pull main, run the focused validation test module and `run_validation`, then push `PANEL_DIRECTION_STAGE3_VALIDATION_REPORT.md`. Review that report before implementing Stage 4 model training.

### Research-wide multiplicity
The Stage 4/5 interpretation must correct across the complete pre-specified model/feature/horizon family and separately account for already viewed EDA2 and Level 2 evidence. Do not present previously inspected evidence as fresh independent discovery.


Stage 3 reproducibility refinement: the runner also persists `fold_assignments.csv`, with exact per-fold train, purged and OOS date membership. The fold manifest now includes train, purge and test date boundaries. This makes the eligible observations auditable rather than relying only on reconstructing the split rule later.


## 2026-12-06 | Stage 3 baseline fold-sequence interface bug fixed

User execution exposed an API mismatch: `build_baseline_oos_predictions()` iterated `.items()` on its `folds_by_horizon` argument, while the H=5 fallback test correctly passed the list of folds directly. The function now accepts either a mapping of horizon to folds or a single-horizon fold sequence, inferring the horizon from each fold and rejecting empty or mixed-horizon sequences. Added a synthetic regression test for mixed-horizon rejection. Fix commits: `0c380347247c5c71eedf38e4de1ad33e9d80ecb1` and `6a25bfcfc494625cfa678c7eb8a121ea85e1b1f6`. User rerun is pending; do not claim the suite passes until confirmed.


## 2026-12-06 | Panel-direction Stage 4 model training implemented

### Scope and implementation
Implemented the frozen Stage 4 training and OOS prediction layer:
- 2 co-equal algorithms × 6 frozen feature specifications × 3 horizons × 5 folds = 180 independent fits.
- Logistic Regression: L2, C=1, lbfgs, max_iter=2000, tol=1e-4, no class weighting; median imputation and standard scaling fit within each training fold.
- HistGradientBoostingClassifier: log_loss, learning_rate=.05, max_iter=100, max_leaf_nodes=7, min_samples_leaf=50, l2_regularization=1, early_stopping=False, fixed project seed; median imputation fit within each training fold, no scaling.
- Before fitting, reconstruct Stage 3 and compare the persisted fold manifest, exact date-level train/purge/OOS assignments and baseline OOS predictions. Any mismatch fails closed.
- Fit only on matured Stage 3 training indices; predict only on the exact OOS indices. Invalid labels, one-class training folds, missing/all-missing features, non-convergence, invalid probabilities, duplicate/missing keys and baseline identity mismatches fail closed.
- Join Stage 3 prevalence and sign-last-block baselines unchanged.
- Persist local prediction Parquet, fit manifest CSV and run metadata JSON with input hashes and a frozen-configuration fingerprint.
- Added a CLI runner, synthetic tests and README instructions.

### Files
- `scripts/experiments/panel_direction/modeling.py`
- `scripts/experiments/panel_direction/run_stage4.py`
- `scripts/experiments/panel_direction/tests/test_modeling.py`
- Updated `scripts/experiments/panel_direction/README.md`

### Boundaries and verification
No tuning, calibration, model selection, p-values, uncertainty estimates, statistical gate or economics are performed in Stage 4. Stage 5 owns inference. Raw machine outputs remain local/ignored; user pushes the Markdown report.

The Research Agent has not executed the test suite or the full-data runner. Implementation and synthetic test definitions are published, but test success and empirical output remain unverified. Next action is user execution and review of `PANEL_DIRECTION_STAGE4_MODEL_REPORT.md`.


## 2026-12-06 | Panel-direction Stage 5 result — branch closed

User executed Stage 5 on the frozen Stage 4 predictions and pushed:
`docs/research/models/results/panel_direction/PANEL_DIRECTION_STAGE5_INFERENCE_REPORT.md`
Report commit: `f0fc31a14d838ed70b3dcd27baedd7fcf842171e`.

### Result
- 98,124 OOS prediction rows validated across the full frozen family: 2 algorithms × 6 feature specifications × 3 horizons = 36 comparisons.
- No candidate cleared the predeclared statistical gate.
- All 36 Holm-adjusted primary p-values are 1.0; raw one-sided HAC p-values range from 0.46535 to 0.98282.
- The least-bad candidate is Logistic Regression / Core + B20 / H=5: Brier Skill +0.00075, paired Brier improvement +0.00018, HAC(59) 95% lower bound -0.00397, raw p=0.46535, only 2/5 positive folds. It fails the gate decisively.
- Every other candidate has negative Brier Skill. Gradient boosting is consistently weaker than the prevalence baseline in this run.
- Diagnostic BSS versus sign-last-block is positive in the displayed top rows, but this is not the primary comparator and does not override the null result against the stronger fold-specific prevalence baseline.
- No economic evaluation, portfolio simulation or trading rule was run.

### Decision
Close the panel-direction predictive-model branch. Do not tune, add features, change thresholds, invent another regime proxy, or rescue a near-zero candidate. This is a genuine negative result for the frozen target/features/models/splits, not proof that all possible market-state information is useless.

Proceed to the supported Level 1 selector as the fallback research line: Target B + Ridge, H=20. The next work is to define the portfolio evaluation of that selector, with a separate frozen design and explicit execution, turnover, costs, cash yield and benchmark treatment before any full-data run. Do not start a portfolio simulation ad hoc.

### Implementation/reporting note
Review of the report found a harmless but incorrect metadata duplication: `HAC_SENSITIVITY_LAGS` included the primary lag 59, so the report listed sensitivity lags as 59/119/239 even though the frozen design specifies only 119/239 as sensitivities. The primary HAC(59), p-values and gate are unaffected. Corrected the implementation to `(119, 239)` and added a regression test in commits `ff642ab247994d0f8743147b1cde7dbc519c7e25` and `158564a550b928674b8fb423cd45f803d7df613b`. User should pull, run the focused tests and rerun Stage 5 from the existing prediction Parquet to regenerate the report with accurate sensitivity metadata. The Research Agent has not run the local tests or rerun Stage 5.


## 2026-12-06 | Trend × Volatility Gate implementation

### User decision
The user approved a single pre-registered conditional-return test before any portfolio management or trading-rule discussion. The purpose is to establish statistical evidence of a panel state without portfolio simulation.

### Frozen hypothesis
Risk-on is defined by positive trailing 20-session compounded daily PIT panel return and a current Stage 1/2 V20/V60 ratio no higher than its prior 756-session 80th percentile. The current date is excluded from the threshold; the complete 756-session history is required. Risk-off is the complement when inputs are available; missing signal inputs remain unavailable.

The outcome is the existing H=20 forward equal-weight adjusted-price return of the formation-date PIT TOP50 cohort fixed at signal date, retained at >=80% endpoint coverage. This differs intentionally from the daily reconstituted PIT panel return series used for the trailing trend.

Primary estimand: mean H20 forward return in Risk-on minus Risk-off. One-sided H0 <= 0 vs H1 > 0. No other horizons, thresholds or state definitions are tested.

Inference: HAC/Newey-West lag 59; circular moving-block bootstrap 1,000 replicates at 60/120/240 sessions; four chronological periods and leave-one-period-out stability. Gate requires positive effect, positive HAC 95% lower bound, one-sided p < .05, positive bootstrap lower bounds, at least 3/4 positive estimable periods, all LOO estimates positive and at least 100 observations per state. One primary hypothesis means no Holm family correction is required.

### Implementation
Published on main:
- `docs/research/models/TREND_VOLATILITY_GATE_DESIGN_01.md`
- `scripts/experiments/panel_direction/regime_gate.py`
- `scripts/experiments/panel_direction/run_trend_volatility_gate.py`
- `scripts/experiments/panel_direction/tests/test_regime_gate.py`
- Updated panel-direction README with exact run instructions.

No portfolio simulation, Ridge conditioning, exposure or trading rule is included. Same broad market history has been examined previously; a pass is not independent replication or investable net alpha.

### Next checkpoint
User pulls main, runs the focused synthetic test module and the real-data runner, then pushes only `docs/research/models/results/panel_direction/TREND_VOLATILITY_GATE_STATISTICAL_REPORT.md`. Raw machine outputs remain local/ignored. Research Agent has not run tests or the empirical analysis and must not claim success until the user supplies the report.


## 2026-12-06 | Trend × Volatility Gate result — hypothesis closed

User ran the frozen real-data experiment and pushed `docs/research/models/results/panel_direction/TREND_VOLATILITY_GATE_STATISTICAL_REPORT.md`. The report has been reviewed against the frozen design and implementation.

### Empirical result
- Valid state/outcome observations: 2,126; signal-available dates: 2,154.
- Risk-on: 1,007 observations; Risk-off: 1,119.
- Mean H20 forward-return difference (Risk-on minus Risk-off): +0.00616950 (about +0.617 percentage points).
- HAC(59) SE 0.00753641; 95% CI [-0.00860159, +0.02094060]; one-sided p=0.20649981.
- Circular block-bootstrap 95% intervals all cross zero: L=60 [-0.00848936, +0.02144031], L=120 [-0.00875802, +0.02248317], L=240 [-0.00799421, +0.02087086].
- Chronological periods: period 1 has 0/0 usable observations; period 2 has 34 Risk-on / 19 Risk-off and is not estimable; period 3 delta=-0.00102227; period 4 delta=+0.01493556. Only periods 3 and 4 are estimable, so the all-four-period gate fails.
- Leave-one-period-out delta is negative when period 4 is excluded (-0.00140664), so the aggregate positive effect depends materially on the latest period.
- Overall gate: FAIL. It fails independently on HAC uncertainty/p-value, all bootstrap lower bounds, chronological estimability/stability, and LOO stability. The minimum overall state sample-size gate passes.

### Interpretation and decision
The positive unconditional Risk-on minus Risk-off mean is not statistically established. The effect is imprecise and unstable across time; it is not enough to justify an exposure gate. Close this exact Trend × Volatility hypothesis. No HMM/PCA, alternative thresholds, replacement if/else rules, or post-hoc window selection to rescue the result. The failed test does not prove that all market-state information is useless; it rejects this frozen rule as validated evidence.

The report's early chronological periods are unestimable/underpopulated under the predeclared full-timeline split. Do not redefine the periods after seeing the result. The same historical dataset has already been examined in earlier research, and adjusted-price returns are not guaranteed total returns; these caveats remain.

### Code/report review boundary
The report's key numbers and gate decision are consistent with the frozen implementation: state counts, HAC lag, bootstrap lengths and period/LOO conditions match. The Research Agent reviewed source and report but did not independently execute local tests or reproduce the empirical run. No code change is required to alter the gate decision.

### Next research line
Keep Level 1 Target B + Ridge H20 as an analytical selector, not yet a validated portfolio strategy. The next legitimate step is a separate, frozen design for a Ridge-only portfolio evaluation (no regime overlay), with execution timing, rebalance/holding protocol, turnover, costs, cash yield, benchmarks and risk metrics specified before any full-data run. Do not run an ad hoc simulation.


## 2026-12-06 | Ridge H20 direct portfolio risk test implemented

### User decision
After the Trend × Volatility Gate failed, the user directed the Research Agent to proceed directly with a portfolio test of Target B + Ridge H20. The question is how dangerous the supported selector is under direct trading, not whether its cross-sectional ranking is statistically significant again. User explicitly restricted current scope to this portfolio test only.

### Frozen implementation
- Use Stage 4 combined security-level predictions, Target B / Ridge / H20, OOS folds wf1-wf4 only. Exclude final_lockbox due prior inspection.
- Select TOP10 by predicted future percentile; target_value is never used for selection.
- Compare against matched frozen RS 240/60 TOP10 and equal-weight full PIT cohort (up to 50 names), with cash at zero as a floor reference.
- Signal close t, execute adjusted open t+1. Build up to 20 overlapping buy-and-hold vintages, each up to 1/20 current NAV and held 20 open-to-open intervals. No intra-vintage rebalance; missing signal vintages and unexecutable entry slices remain cash.
- Net overlapping exit/entry quantities by SECID before charging transaction costs. Costs are charged on actual net notional at 0/5/10/25/50 bps per side.
- Retry locked exits when executable prices return; terminal marking uses the existing 60-session-after-last-valid-open policy. No leverage.
- Report drawdown, tail loss, turnover, costs, concentration, stale/locked exposure and matched benchmark comparisons. Adjusted prices omit cash dividend reinvestment; no market impact, taxes, cash yield or capacity model.

### Files
- Design: `docs/research/models/RIDGE_H20_PORTFOLIO_TEST_DESIGN_01.md`
- Engine: `scripts/experiments/stock_picking/portfolio_test.py`
- Runner: `scripts/experiments/stock_picking/cli/evaluate_ridge_portfolio.py`
- Tests: `scripts/experiments/stock_picking/tests/test_portfolio_test.py`
- Report path: `docs/research/models/results/stock_picking/RIDGE_H20_PORTFOLIO_TEST_REPORT.md`
- Local machine outputs: `data/interim/stock_picking/portfolio_test/`

### Verification boundary and next checkpoint
Implementation and synthetic tests are published, but the Research Agent has not executed them or run the real-data portfolio test. GitHub Actions has zero workflow runs. User must pull, run the focused unittest module, run the portfolio runner, and push only the Markdown report. Review the report before proceeding.

After the report is reviewed, regardless of outcome, the next sequence is: implement portfolio-agent tool and README; conduct information audit and encode verified findings/limitations in portfolio-agent context; then design the next research line. No tool/README or new research work is in scope before this portfolio result.


## 2026-12-06 | Ridge portfolio report reviewed — concentration diagnostic bug

The user pushed `RIDGE_H20_PORTFOLIO_TEST_REPORT.md` (report commit `e68ce5a04121e78e14b958f503e5e689b4cdbf00`). Headline results: 1,904 signal dates from 2016-01-13 to 2024-10-10; Ridge TOP10 CAGR 18.43% gross, 17.59% at 10 bps/side, 14.31% at 50 bps/side; max drawdown -31.46% gross and -32.20% at 50 bps; worst session -8.3%; worst 20/60-session returns -27.7%/-28.8% at 10 bps. At 10 bps, matched RS TOP10 CAGR 15.76%, vol 19.68%, max DD -35.31%; PIT TOP50 CAGR 7.12%, vol 14.88%, max DD -31.83%. Ridge therefore outperforms both reported comparators on return and has lower vol/max DD than matched RS, while remaining materially drawdown-prone.

Review identified a bug only in the effective number of holdings diagnostic: it used `1 / sum(raw_NAV_weights^2)`, not normalized invested weights. This made the statistic explode during partial cash deployment; report had impossible mean effective-name counts (e.g. PIT TOP50 2,026 vs mean positions 45.9). Correct formula is `sum(weights)^2 / sum(weights^2)`. Fixed in `28c1518f6a0c05c3d611d37a3020b8a62015d418`, with synthetic regression test in `3c0a2c6d55e0c8a75697342d60bc9f2db167a619`. This does not affect NAV or any return/risk/turnover/cost metric, only effective holdings.

Next checkpoint: user pulls, runs focused tests and repeats the portfolio runner, then pushes the corrected Markdown report. Do not rely on old effective holdings figures. The Research Agent has not independently run the tests or real-data rerun. No portfolio-agent tool/README, information audit or next research design until corrected report review.


## 2026-12-06 | One-click RS/Ridge current-signal tool implemented

### User decision
The user approved the orchestrator architecture and clarified that both current signal generators and degradation monitoring had to be implemented as new components. The required UX is a single run.py that can be launched with the IDE Run button, without console arguments, and writes a fresh report under docs/tools/rs_ru_stocks/.

### Implementation
Committed on main:
- scripts/tools/01_rs_ru_stocks/run.py
- scripts/tools/01_rs_ru_stocks/orchestrator.py
- scripts/tools/01_rs_ru_stocks/signals.py
- scripts/tools/01_rs_ru_stocks/degradation.py
- scripts/tools/01_rs_ru_stocks/tests/test_core.py
- docs/tools/rs_ru_stocks/README.md

The current signal builder reuses the approved Stage 4 feature builder and Ridge factory. It rebuilds H20 Target B labels from adjusted prices and fits the Stage 4 StandardScaler + Ridge(alpha=1000) estimator on complete-case training rows with label endpoints strictly before the current signal date. It computes the frozen RS 240/60 reference and Ridge prediction on the latest complete-case PIT cohort, then emits separate TOP10 lists.

The monitor checks data freshness (PIT panel vs adjusted DB), current feature coverage, Ridge training sample size, score dispersion, and paired Stage 4 OOS Ridge-vs-RS Top-10 lift across trailing 63/126/252-date windows using wf1–wf4. The monitor never blends scores or sets portfolio weights. A stale or missing historical OOS artifact warns/degrades the Ridge monitor but does not silently suppress an otherwise generated list.

Outputs:
- Human report: docs/tools/rs_ru_stocks/latest.md
- Machine latest/history: data/output/rs_ru_stocks/ (ignored local outputs)

### Validation boundary
The code is committed and inspected, but no local unit tests or full-data run have been executed by the assistant. Runtime validation remains pending the user's local IDE run. Do not claim successful signal generation until the generated report and run output are reviewed.

## 2026-12-06 | Fix: stale OOS artifact incorrectly degraded current Ridge

The first real run showed current Ridge status DEGRADED solely because the Stage 4 OOS metrics artifact ended on 2024-10-10 (786 days old), despite the current Ridge having 150,121 training rows and a matured label endpoint of 2026-12-04. The OOS monitor reads a separate daily_model_metrics.parquet; it does not read the adjusted SQLite database. The date-age calculation was correct, but coupling that stale historical evidence to current model health was wrong.

Committed fix 38ec436f83547d3852fed666cf7173e3967becbc:
- Added separate historical evidence status STALE.
- Stale (>365 days) or unavailable historical OOS metrics no longer degrade the current Ridge signal status.
- Recent OOS underperformance on both 63- and 126-date windows still degrades Ridge.
- Report renders historical OOS status separately.
- Added regression tests for both stale and recent-underperformance cases.

Runtime validation remains pending user execution.