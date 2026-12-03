# Research Agent — Next Steps

## Current stage: RS 240/60 selector falsification — final HAC correction rerun pending

The user approved the DM-002 concept without revisions. The formal Part 1 design and modular implementation are now published in the pipeline repository. The next action is for the user to run the synthetic tests and the experiment locally, then push the generated report and summaries for review.

### Completed research context

**DM-001**
- Primary cross-sectional association test and the bounded F1/F2/F5 applicability review are complete.
- DM-001 is paused by user decision, not accepted or rejected.
- Preliminary in-sample association was concentrated in long formation windows. No OOS predictive validity, causal mechanism, alpha, or economic value has been established.
- Do not reopen DM-001 checks without a concrete new reason or explicit user request.

**RC-001 Part 1**
- All nine predeclared past-RV/future-RV combinations have positive mean daily cross-sectional Spearman ICs (~0.337–0.496), bootstrap intervals above zero, and significant BH-adjusted p-values after the calendar-preserving fix.
- This is a strong cross-sectional volatility-ranking regularity, not a calibrated absolute forecast or validated model.

**RC-001 Part 2**
- Corrected user report shows complete paths and 100% valid-day coverage for all 27 variants.
- H=20: baseline CAGR 3.34%, volatility 25.85%, MDD -79.91%; exclude top-RV 20% into zero-yield cash: CAGR 4.68%, volatility 18.81%, MDD -68.30%; exclude 40% into cash: CAGR 3.62%, volatility 13.02%, MDD -52.07%.
- H=60: baseline CAGR 2.02%, MDD -78.00%; exclude 20% into cash: CAGR 3.72%, MDD -66.50%.
- H=5: 20% exclusion into cash reduces risk but also lowers CAGR. Redistribution does not show comparable drawdown improvement.
- These are gross historical comparisons, not statistical tests of metric differences and not a validated allocation rule. Cash earns zero; costs/slippage are excluded.
- Report records 171 inferred terminal-disappearance events using a 60-session proxy, not an official delisting feed. User considers the report sufficient for the current stage.

### DM-002 Part 1 — approved design and implementation

Design: `docs/research/hypothesis_research/designs/DM002_PART1_DESIGN.md`

Code package: `scripts/experiments/dm002/part1/`

Run:
```bash
python -m unittest discover -s scripts/experiments/dm002/part1/tests -v
python -m scripts.experiments.dm002.part1.run
```

Frozen primary scope:
- PIT TOP50 membership at formation date; full adjusted history for the union of PIT names, including prices after TOP50 exit.
- VALUE summed across TQBR/EQBR; price selection follows complete adjusted OHLC, then TQBR, then EQBR.
- Primary activity surprise: log(VALUE) relative to prior 60-session median and 1.4826 × MAD; at least 40 valid positive historical observations; current date excluded; zero/non-finite MAD or non-positive current VALUE means unavailable.
- Horizons 5/20/60; forward adjacent log returns t+1 through t+H; full horizon required.
- Conditional daily cross-sectional OLS: activity surprise plus past relative returns 20/60/120/240, RV60, and log mean VALUE60 from the prior 60 sessions. Predictors standardized within date.
- Primary estimand: mean daily activity coefficient; calendar-aware HAC lag H−1; at least 30 valid daily estimates for HAC p-values; BH across three horizons.
- Supporting daily Rank IC and Q5−Q1, with separate three-horizon BH families; broad periods are descriptive diagnostics.
- Raw VOLUME, 120-session activity normalization, portfolio simulation, ML, thresholds, and trading rules are deferred/out of scope for Part 1.

Expected user-run outputs:
- `data/interim/dm002_part1/daily_statistics.csv`
- `data/interim/dm002_part1/controlled_regressions.csv`
- `data/interim/dm002_part1/run_metadata.json`
- `docs/research/hypothesis_research/results/dm002/DM002_PART1_REPORT.md`
- `docs/research/hypothesis_research/results/dm002/summary.csv`
- `docs/research/hypothesis_research/results/dm002/period_summary.csv`

Implementation is published, but neither the synthetic test suite nor the experiment has been executed in this environment. Do not claim test or empirical success until the user's run outputs are available.

### After the user run

1. Inspect the pushed report, summary, period summary, daily coverage, and run metadata.
2. Check that conditional regression dates, sample sizes, and outcome coverage are adequate.
3. Interpret primary conditional coefficients separately from supporting Rank IC and Q5−Q1.
4. Do not start Part 2 robustness (120-session normalization / raw VOLUME) unless the Part 1 review shows a concrete reason and the user approves the extension.
5. After DM-002 is reviewed, transition to model research as previously agreed. Do not automatically start DM-004, RC-002, DM-003, or RC-003.

## Operating gate

The design is approved. The code is published. Next is user-side execution and result review; no local-data run is claimed.


## Current stage: three-version model architecture brainstorm

DM-002 Part 1 has been reviewed. Its primary activity-surprise specification is unsupported: conditional coefficients, Rank IC and Q5-Q1 spreads are insignificant across H=5/20/60 after the predeclared analysis. Do not include DM-002 activity surprise in the initial core feature set. Period sign reversal is descriptive only. Raw VOLUME and 120-session normalization were omitted from Part 1 and must not be used as post-hoc rescue tests.

The user approved the assistant's independent model architecture proposal, preserved at:
`docs/research/models/MODEL_RESEARCH_ASSISTANT_PROPOSAL_V1.md`

This is only version 1 of a three-version brainstorm. It is not the default architecture and must not be shown to Claude before Claude produces its independent version.

### Immediate sequence
1. Provide Claude with the standalone research journal/context and an independence prompt. Do not reveal or summarize the assistant's architecture in that prompt.
2. User develops their own independent version.
3. Compare all three versions only after they exist. Challenge assumptions, decompose ideas, identify omissions and contradictions, and either rebuild a consolidated architecture or retain the versions with explicit priorities.
4. After the architecture is agreed, prepare a formal model research design for approval. Do not code before that approval.

### Evidence available
- DM-001: preliminary in-sample relative-return association, concentrated in long formation windows; paused, not validated OOS.
- RC-001 Part 1: strong and significant cross-sectional past/future relative-volatility ranking association; not yet calibrated absolute forecast.
- RC-001 Part 2: historical risk-filtering rationale in selected cash variants; gross, zero-yield cash, no costs, no statistical test of metric differences, not a live allocation rule.
- DM-002: primary activity surprise specification unsupported; exclude from initial core features.

### Guardrails
- No automatic continuation into DM-004, RC-002, DM-003 or RC-003. The user chose to transition after the first three hypotheses.
- No monolithic model by default, no model choice based on fashion, no random time-series splits, no leakage across overlapping horizons.
- No portfolio optimization, live position sizing or trading rules in the first model-research phase.
- Preserve the distinction between candidate information, predictive validity, calibration and economic value.


## Current stage: RS 240/60 selector falsification implementation

Architecture: docs/research/models/MODEL_RESEARCH_ARCHITECTURE_V1.md

Approved design: docs/research/models/RS_SELECTOR_FALSIFICATION_DESIGN_01.md

Implementation:
- Script: scripts/experiments/rs_selector/01_rs_selector_falsification.py
- Tests: scripts/experiments/rs_selector/tests/test_rs_selector_falsification.py
- README: scripts/experiments/rs_selector/README.md

### User-approved sequence
1. RS 240/60 selects TOP10; first test is modest superiority to matched random TOP10, not alpha maximization.
2. Only if RS survives, develop realized-volatility quintile sizing from 10% at Q1 to 0% at Q5, with a predeclared monotonic intermediate schedule and residual cash.
3. Only after the first two layers, compare linear and nonlinear forecasts of the direction of change in each instrument's own realized volatility; shift sizing quintile by one.
4. Last, Gradient Boosting with Decision Tree control supplies binary pass/veto.

### Execution now required
1. Run synthetic tests:
   python -m unittest discover -s scripts/experiments/rs_selector/tests -v
2. Run the experiment:
   python scripts/experiments/rs_selector/01_rs_selector_falsification.py
3. Push generated outputs under data/interim/rs_selector/ and docs/research/models/results/rs_selector/.
4. Review the report, daily coverage, period stability, name contribution and leave-one-name-out diagnostics.

The code is published, but neither tests nor the full-data experiment have been executed by the assistant. Do not claim a result until user-run outputs are pushed and inspected.

### Interpretation rules
- The target is a small, credible advantage over random, not standalone alpha.
- Positive point estimate with uncertain inference is inconclusive.
- 240/60 was selected after historical DM-001 inspection; this is not untouched confirmation.
- Adjusted returns do not include cash-dividend reinvestment.
- Missing forward outcomes remain missing, not zero-imputed.
- If RS does not show credible positive advantage, stop this branch and do not implement dependent risk layers.


## Current authoritative stage: RS 240/60 dependence correction (2026-12-04)

The initial user-run RS result had a positive point estimate (+135.74 bp per 60-session relative outcome), but inference first used HAC lag 59 and 60-session bootstrap blocks. The subsequent long-dependence rerun used lag 299/block 300 and retained a positive bootstrap interval. However, a second code review found that HAC lag covariances with missing calendar observations were normalized by the number of available lagged pairs instead of the valid sample size. The latest HAC standard error and p-values are provisional; do not accept RS yet.

The approved correction is implemented in the existing RS runner:
- Primary HAC lag 299; sensitivity 59/119/239/299.
- Primary circular block bootstrap 300; sensitivity 60/120/240/300.
- Period estimates use the same HAC sensitivity set.
- Fixed-offset 60-session sampled-origin diagnostic uses HAC lag 4 because formation histories still overlap.
- Pass requires both primary HAC p<0.05 and positive lower bound of the 300-session bootstrap interval.

Next action: pull latest main, run the RS synthetic tests, rerun the experiment, then push updated report/CSVs/metadata. A new synthetic test explicitly checks HAC normalization with missing calendar dates. Bootstrap code is unchanged by this second correction, but all summary files should be regenerated from one consistent run. No Layer 2 volatility sizing until the corrected HAC and bootstrap outputs are reviewed. The assistant has not executed the tests or full-data rerun.


---

## Current stage (updated 2026-12-04): Layer 2 RV sizing design review

**RS 240/60 TOP10 is accepted and frozen.** Do not run further RS diagnostics, parameter searches, or code changes unless a concrete material defect is discovered.

Current design proposal:
`docs/research/models/LAYER2_RV_SIZING_FALSIFICATION_DESIGN_01.md`

### Proposed experiment
- Same frozen RS TOP10, same dates and same 60-session holding periods.
- Baseline A: equal 10% per selected name.
- RV-sized B: assign weights from each selected name's current RV60 quintile in the full PIT TOP50 cohort: Q1 10%, Q2 7.5%, Q3 5%, Q4 2.5%, Q5 0%; residual capital stays in zero-yield cash.
- Control C: randomly permute the same date-specific weight multiset across the same ten names, preserving invested capital and cash share. This tests whether the *assignment* of smaller weights to higher-volatility names matters.
- Fixed non-overlapping 60-session rebalance schedule; weights drift between rebalances.
- Compare return/risk, drawdown, cash, turnover, coverage and temporal stability. Gross of costs.

### Immediate action
Review the design with the user and resolve only the explicit approval gates: (1) rebalance offset, (2) treatment of missing RV60 for a selected name, and (3) pass criterion for risk reduction versus return sacrifice. **Do not code until the user approves the design.**

ML is not the next step. Layer 3 own-volatility direction forecast (linear vs nonlinear) is deferred until Layer 2 has been tested. Layer 4 Gradient Boosting veto with Decision Tree control is later still. If Layer 2 fails, do not build dependent ML layers.

## Current authoritative stage (updated 2026-12-04): Layer 2 RV60 sizing implementation published

**Layer 1 RS 240/60 TOP10 is frozen.** No further RS tests or parameter mining.

Layer 2 design is approved and implementation is published:
- Design: `docs/research/models/LAYER2_RV_SIZING_FALSIFICATION_DESIGN_01.md`
- Package: `scripts/experiments/rs_rv_sizing/`
- Run tests: `python -m unittest discover -s scripts/experiments/rs_rv_sizing/tests -v`
- Run experiment: `python -m scripts.experiments.rs_rv_sizing.run`

Frozen setup:
- A: equal-weight 10% across the frozen RS TOP10.
- B: RV60 quintiles from full signal-valid PIT TOP50; Q1/Q2/Q3/Q4/Q5 weights 10/7.5/5/2.5/0%; unused capital stays in zero-yield cash.
- Missing RV60 for a selected name: retain 10% baseline weight and flag it.
- C: 250 fixed-seed permutations of B's exact date-specific weight multiset across the same RS TOP10 names.
- First rebalance is the first valid RS TOP10 date; next rebalance every 60 source-calendar sessions. Signal after close; earn returns from next session.
- Keep the 2004 warm-up history for the 240-session formation calculation; portfolio path starts at PIT membership start.
- Quantities remain fixed between rebalances; weights drift.

User explicitly does not want a numeric return/risk compromise pre-fixed. After seeing A/B/C results, review volatility, MDD, CAGR, Sharpe/Calmar, cash share, turnover, temporal stability and randomized control, then decide whether the trade-off is useful. Treat this as exploratory decision-making, not confirmatory evidence from a predeclared success threshold.

Six synthetic tests and syntax compilation passed in the assistant's scratch environment. No full local SQLite/Parquet experiment has been run by the assistant. The user must pull main, run tests and the experiment, then push the report, summaries, metadata and machine outputs for review.

Do not start Layer 3 own-volatility direction forecasting or Layer 4 ML veto until Layer 2 results have been reviewed.
