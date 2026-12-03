# Stage 05 — Hypothesis Research Plan

Last updated: 2026-12-02  
Status: first research cycle reviewed; DM-001 paused; RC-001 reviewed; DM-002 Part 1 reviewed and unsupported under its primary specification; transition to model-research brainstorming approved

## 1. Purpose
Build and maintain a falsifiable research program for two kinds of economic value:
1. **Risk Control:** preserve capital and improve the efficiency of capital use.
2. **Direct Monetization:** identify reproducible sources of additional net return.

Stage 05 forms and prioritizes hypotheses. Formal experiment methodology belongs to Stage 06 — Research Design & Method Selection. Approval of this plan does not authorize implementation of experiments.

## DM-001 — paused Stage 06 record

- User-approved initial design: `designs/DM001_RESEARCH_DESIGN_01.md`.
- Implementation: `scripts/experiments/dm001/01_relative_return_persistence.py`.
- User-run compact results: `results/dm001/`, pushed in commit `c7939c73927591a7184b9ced2b0a3310daf80a67`.
- Interpretation/falsification review: `results/dm001/DM001_FALSIFICATION_REVIEW_01.md`.
- First-run conclusion: preliminary in-sample statistical support, concentrated in 240-session formation. Seven of twelve predeclared combinations pass the full-sample joint gate. No OOS predictive or economic validation.
- Current status: `paused` by explicit user decision after review of the committed human-readable F1/F2/F5 report. This is an operational pause, not statistical acceptance or rejection.
- Residual limitations remain (informative missingness, terminal returns, incomplete F2 coverage across all combinations, and unavailable detailed F5 intervals), but the user has chosen not to pursue them further at this time.
- F1 report: modest Q1/Q5 coverage differences; 240/60 Q5 coverage is 0.617 percentage points below Q1.
- F2 report: only 240/60 is shown; results are positive and BH-significant in VALUE ranks 1–10 and 11–25, weaker/non-significant in ranks 26–50.
- F5 report: 16/24 tests remain significant by count across HAC bandwidths, but test identity and bootstrap interval stability cannot be verified from the human report.
- Detailed machine outputs were not found in the GitHub tree. No local execution was performed by the Research Agent.
- User instructed no further DM-001 checks for now. Do not reopen F1/F2/F5 or start F3/F4 without explicit user request or materially new evidence.
- F3 sector/size/common-factor analysis is deferred: no reliable historical PIT source is specified, and manual ticker classification is explicitly excluded.
- F4 rolling temporal analysis is deferred: broad-period comparisons are already recorded; revisit only if F1/F2/F5 raises a concrete question.
- No predictive ML, portfolio backtest, transaction-cost simulation, or trading rule is authorized by the initial DM-001 result.

## 2. Inputs
- EDA2 consolidated results: `../eda2/results/compilation/EDA2_RESULTS_COMPILATION.md`.
- Seven approved hypothesis passports: `../research_hypothesis/`.
- Current PIT TOP50 dataset contract and source documentation.
- External economic/academic literature where useful, with source and publication-date provenance.

EDA2 is descriptive. It may motivate a hypothesis, identify confounders, and constrain data design, but it does not establish predictive effects.

## 3. Approved hypothesis pool

Risk Control:
- RC-001 — volatility-state forecasting for exposure adaptation.
- RC-002 — changing asset dependence and systemic portfolio risk.
- RC-003 — unusual trading activity as a possible risk warning.

Direct Monetization:
- DM-001 — relative-return persistence.
- DM-002 — trading activity and future relative returns.
- DM-003 — heterogeneity and asset-selection opportunity.
- DM-004 — compensation for bearing risk.

## 4. Research workflow

### A. Select one hypothesis
Use `../research_hypothesis/RESEARCH_PRIORITY.md` as the starting order. Any departure must be justified. Do not start several loosely specified experiments at once.

### B. Refine the economic thesis
State the mechanism and competing explanations; distinguish predicted market behavior from economic value; specify why information may be available before the effect; define assets, universe and decision timestamp; register expected sign or competing alternatives.

### C. Formalize the research question before code
Define estimand and outcome; formation and evaluation horizons; PIT eligibility and exit/entry handling; missing-data rules; candidate variables and timestamps; confounders and controls; baselines; statistical tests and uncertainty; multiplicity families; temporal validation; robustness; confirmation, rejection and inconclusive outcomes.

### D. Economic implementation gate
For **Risk Control**, define the risk outcome and decision use; compare with a meaningful baseline at comparable exposure/return or account for reduced exposure and opportunity cost; include cash yield assumptions, turnover, commissions, slippage, liquidity and tail behavior where relevant.

For **Direct Monetization**, define the source of incremental expected return; evaluate relative-return prediction separately from portfolio implementation; define realistic costs, slippage, liquidity, capacity, turnover and benchmark; require positive net economic value, not only statistical significance or gross historical returns.

### E. Approval and execution
1. Publish a hypothesis-specific research design under Stage 06 documentation.
2. Obtain explicit user approval.
3. Implement only the approved scope.
4. Preserve reproducibility, PIT integrity, provenance, and code/data versions.
5. Report actual execution provenance. GitHub inspection is not local runtime execution.

### F. Evidence review and registry update
Classify results as supported within a stated scope, rejected under predeclared criteria, or inconclusive. Update passport, registry and priority only after reviewing evidence. Preserve failed hypotheses and reasons; do not silently rewrite them.

## 5. Scientific safeguards
- No random shuffling of time-dependent observations.
- Prevent lookahead, leakage, survivorship and PIT selection bias.
- Handle overlapping outcomes and dependent observations with appropriate inference.
- Declare multiple-testing families and apply correction where appropriate.
- Report effect sizes, uncertainty, coverage, and stability, not p-values alone.
- Separate descriptive, inferential, predictive, causal, and economic claims.
- Both EDA-driven and mechanism-driven hypotheses are allowed.
- No hypothesis is accepted solely because it has high historical profitability.
- Post-hoc window, threshold, universe, or metric selection must be labeled exploratory and independently validated.

## 6. Initial research sequence
1. DM-001 — relative-return persistence.
2. RC-001 — volatility-state forecasting.
3. DM-002 — activity and future relative returns.
4. DM-004 — compensation for bearing risk.
5. RC-002 — systemic dependence.
6. DM-003 — heterogeneity and selection.
7. RC-003 — activity as a risk warning.

This is a research-priority order, not a claim about profitability. DM-001 is paused by user decision. RC-001 Parts 1 and 2 have been reviewed. DM-002 Part 1 has now been reviewed. Its primary activity-surprise specification is unsupported: conditional coefficients, Rank IC and Q5-Q1 spreads are insignificant across H=5/20/60 after the predeclared analysis. Do not include activity surprise in the initial model feature set. Raw VOLUME and 120-session normalization were omitted from Part 1 and must not be used post hoc to rescue the null result.

## 7. Current handoff

DM-002 Part 1 design is approved and implementation is published:
- Design: `designs/DM002_PART1_DESIGN.md`.
- Code: `scripts/experiments/dm002/part1/`.
- Run synthetic tests: `python -m unittest discover -s scripts/experiments/dm002/part1/tests -v`.
- Run experiment: `python -m scripts.experiments.dm002.part1.run`.

DM-002 has been reviewed from the user-pushed report and summary outputs (commit `390510c80a95e1b4b90258aa7de31527c141810b`). The assistant did not independently execute the experiment or test suite. The user decision is to transition to model research after this first three-hypothesis cycle; do not automatically begin DM-004, RC-002, DM-003, or RC-003.

The next activity is a three-version model architecture brainstorm: assistant proposal (preserved in `docs/research/models/MODEL_RESEARCH_ASSISTANT_PROPOSAL_V1.md`), independent Claude proposal, and independent user proposal. Compare only after all three exist. No model design is final and no implementation is authorized until a consolidated research design is explicitly approved.

## 8. Out of scope
Trading strategies, BUY/SELL recommendations, portfolio allocation, live execution, assuming hypotheses are true, implementing models before Stage 06 design approval, treating minute OHLCV as complete order-flow data, or reopening closed EDA2 blocks without material reason.

## 9. Expected outputs
Versioned hypothesis passports; central registry; research-priority record; approved Stage 06 research designs; compact experiment reports under `results/`; updated evidence status and limitations.


## 10. Model research handoff — 2026-12-03

The three independent architecture proposals have been compared. The user-approved first-generation architecture is preserved in ../models/MODEL_RESEARCH_ARCHITECTURE_V1.md.

The architecture is selector-first and staged:
1. RS 240/60 selects TOP10; first test is modest superiority to matched random TOP10, not alpha maximization.
2. Conditional on RS surviving, realized-volatility quintiles regulate sizing from 10% at Q1 to 0% at Q5, with residual capital in cash.
3. Conditional on the first two layers, linear and nonlinear models forecast only the direction of change in an instrument's own realized volatility and shift its sizing quintile by one.
4. Last, Gradient Boosting with Decision Tree control supplies a binary pass/veto.

### RS design and implementation status
The user explicitly approved the RS falsification construction and authorized implementation. Design: ../models/RS_SELECTOR_FALSIFICATION_DESIGN_01.md.

Implementation:
- Runner: ../../../../scripts/experiments/rs_selector/01_rs_selector_falsification.py
- Synthetic tests: ../../../../scripts/experiments/rs_selector/tests/test_rs_selector_falsification.py
- README: ../../../../scripts/experiments/rs_selector/README.md

The implementation uses vectorized 240/60 rolling calculations, pre-indexed PIT cohorts, exact finite-population random-TOP10 expectation/standard error when outcomes are complete, and vectorized Monte Carlo only for incomplete-outcome dates. HAC and 60-session circular block bootstrap preserve calendar gaps. It includes bottom-10, random/equal-weight cohort baseline, shuffled-score equivalence to random selection, chronological periods, coverage asymmetry, name contribution and leave-one-name-out diagnostics.

Source clarification: the adjusted dataset applies specified corporate-action price-scale adjustments but does not reinvest cash dividends. Returns are not total returns. Missing terminal/future outcomes remain missing and are not zero-imputed.

**Current status:** code committed; local tests and full-data execution are pending. The assistant has not executed either against the user's local SQLite/Parquet data. User-side run outputs must be pushed and reviewed before any empirical conclusion or downstream risk layer.
