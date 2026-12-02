# Research Agent — Next Steps

## Current stage: Stage 06 — DM-002 Part 1 implementation published; user run pending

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


## Current stage: first-generation model architecture agreed; RS design awaiting approval

Canonical architecture:
`docs/research/models/MODEL_RESEARCH_ARCHITECTURE_V1.md`

Proposed first experiment:
`docs/research/models/RS_SELECTOR_FALSIFICATION_DESIGN_01.md`

### Immediate next step
User reviews the RS falsification design. Do not implement until explicit approval.

### Agreed sequence
1. RS 240/60 simple deterministic selector chooses TOP10. Test whether it is modestly but credibly better than matched random TOP10 from the same date-specific PIT cohort. No requirement for exceptional returns or alpha.
2. Only if RS survives: add realized-volatility quintile sizing from 10% at Q1 to 0% at Q5, with a predeclared monotonic intermediate schedule and residual cash.
3. Only after the first two layers: compare linear and nonlinear forecasts of the direction of change in each instrument's own realized volatility; move the sizing quintile by one step.
4. Last: Gradient Boosting binary veto, with Decision Tree control; pass or set position to zero.

### RS evaluation guardrails
- Random portfolios must use the exact same date-specific PIT signal-valid cohort, same count (10), equal weights, same forward 60-session outcome and missing-outcome policy.
- Use repeated random draws, not a single lucky/unlucky sample.
- Account for overlapping 60-session outcomes with calendar-aware inference and block resampling of at least 60 sessions.
- Report chronological stability, name concentration, selection/outcome coverage, and placebo controls.
- No minimum absolute return, CAGR or Sharpe threshold. The target is a small positive selection advantage over random.
- If the result is positive but uncertain, call it inconclusive. If no credible positive advantage, stop RS and do not build downstream layers.
- The 240/60 choice was made after historical inspection; describe historical walk-forward as not fully independent confirmation.
- Resolve/document dividend adjustment and terminal missing-outcome handling before execution.

No model code or RS experiment implementation is authorized yet.
