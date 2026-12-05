# Research Agent Memory Changelog

## 2026-11-23

- Created the Research Agent memory directory as the persistent context for the MOEX dataset/primitive-research workflow.
- Recorded the user's role boundaries, repository hygiene, approval process, and prohibition on premature production screener work.
- Consolidated the historical universe, raw daily history, audit, corporate-action adjustment, and PIT TOP50 panel state.
- Recorded exact primitive formulas, first-pass IC/Rank IC observations, breadth results, and diagnostics required before feature selection.
- Documented the current refresh script as code-inspected but not runtime-validated; highlighted its no-backfill behavior and checkpoint/cutoff risks.
- Moved project context out of `docs/` conceptually; `docs/` is reserved for tool instructions, with only `docs/tools/00_refresh_ds.md` retained as the planned exception.

- Reviewed research documentation, committed experiment implementations, and the user's daily_report.txt entries for 2026-11-22 and 2026-11-23. Added a separate Research Agent journal; left the user's journal untouched.
- Updated screener documentation: realized_vol_60 TOP 15 is ascending (quietest to more volatile), matching the implementation.
- Recorded the user-proposed breadth allocation heuristic and the exact-50% boundary mismatch between the agreed >= 50% rule and portfolio code's > 50% classification.
- Replaced stale deferred-screener next steps with a proposed conditional downside-risk study of the four breadth regimes. This was a proposal and is now superseded.

## 2026-11-23 | Research Agent role and scope correction

- Rewrote `01_ROLE_AND_RULES.md` to define the Research Agent as an autonomous researcher/developer of validated analytical capabilities, with the Trading Agent as a separate downstream consumer.
- Updated the directory index and project boundary in `README.md`.
- Recorded closure of the first primitive research and market-state screener hypothesis.
- Replaced the premature breadth-downside follow-up with a capability/gap assessment as the next research cycle.
- Explicitly recorded that no internal fundamental-data dataset or pipeline exists; semantic, news, company, and fundamental context is retrieved from external internet sources and must retain temporal/source provenance.
- No Python/project code, Trading Agent files, or user diary artifacts were changed.

## 2026-11-23 | Direction-prediction project and evaluation firewall

- Approved the next Research Agent project: ML prediction of price-movement direction.
- Recorded the initial range-position hypothesis as a research starting point, not a proven effect.
- Added the binding prohibition on inspecting, calculating, reporting, comparing, or using portfolio-level metrics before final model approval.
- Explicitly allowed statistical/predictive metrics on WF and recorded that the user will not create a separate fixed IS/VAL split.
- Limited portfolio evaluation to one decisive run after final model approval; portfolio results must not feed back into tuning or model selection.
- Updated the Research Agent's active project, next steps, and operating rules. No model code or portfolio evaluation was run.


## 2026-11-25 | Correct DS-first feature research constraint

- Withdrew the OHLC gap/intraday/range/CLV/wick proposal as misaligned with the user's explicit prohibition on trader-style features.
- Recorded the binding rule: no trader-derived technical indicators or price-action heuristics in the new ML predictor; ATR is an explicit example, as are RSI/MACD/Bollinger/stochastic and candlestick patterns.
- Clarified that OHLCV is the raw data domain, not a mandate to reproduce technical analysis.
- Reaffirmed statistical learning, probability, information theory, and time-series analysis as the feature-discovery lens.
- Recorded Statistical Learning under Uncertainty as a methodological direction and temporal dependence as a possible next research question, pending user approval.
- No feature code or experiment was created or run.


## 2026-11-25

- Added `RESEARCH_WORKFLOW.md` with the user's approval-gated stage protocol.
- Added `00_CUMULATIVE_KNOWLEDGE.md` as the concise cross-cycle knowledge index.
- Updated `01_ROLE_AND_RULES.md`, `README.md`, and `RESEARCH_JOURNAL.md` to reflect the workflow and context architecture.
- Corrected the ML feature-research file's stale next-step text: Rolling Statistical Moments remains closed, the OHLC decomposition proposal remains withdrawn, and no next feature family is approved.
- Clarified that `docs/` stores compact research reports/results as well as tool documentation; raw datasets and bulky dumps remain excluded.

## 2026-11-25 | EDA stage implemented

- Approved descriptive EDA for temporal coverage, variable distributions, cross-instrument/time heterogeneity, internal consistency, and Close[t] to Close[t+1/5/20] empirical behavior.
- Excluded the already-completed general structure/quality audit and `numtrades`, which is absent from the current EDA data contract.
- Added `scripts/experiments/ml_1/eda/` and `docs/research/eda/EDA_SPEC.md`.
- Replaced stale fixed binary t-to-t+5 target and fixed WF assumptions in canonical active-project context. Target, horizons, model count, and whether prediction is warranted remain open until EDA evidence is reviewed.
- Implementation is committed but not run here; local runtime results are pending the user's pull/run/push cycle.


## 2026-11-26 | EDA reviewed and context corrected

- Reviewed the user-run EDA report, metadata, summary tables, annual summaries, consistency diagnostics, and board/adjustment composition on `main`.
- Added `docs/research/eda/EDA_ANALYSIS.md` with findings, interpretation limits, and a proposed targeted validation plan.
- Replaced the active ML research specification to remove stale fixed t-to-t+5 target/WF assumptions, withdrawn OHLC price-action proposal, and unresolved merge-conflict markers.
- Updated next steps, cumulative knowledge, repository index, and dataset snapshot to reflect the actual EDA run and its findings.
- Recorded the 1,214 incomplete bar-available rows, one quarantined mixed-scale row, heavy-tailed returns, changing PIT universe size, and exact endpoint coverage as issues/findings to validate or interpret.
- Targeted diagnostic checks are proposed but not yet approved or implemented. No project Python code or source data was changed.


## 2026-11-26 | Repair overlay and substantive EDA v2 proposal

- Added standalone incomplete-bar repair utility using MOEX ISS daily candles; raw SQLite remains append-only.
- Added separate repair overlay with source payload and original-row provenance.
- Integrated overlay application into adjusted dataset rebuild and recorded repair provenance in derived output.
- Added offline unit tests and dataset-script documentation. Runtime validation on local data remains pending.
- Withdrew repeated generic audit follow-up after user clarified the 1,214 incomplete bars are a known refresh defect and the single BELU quarantined row needs no separate investigation.
- Added EDA v2 plan for return distribution geometry, temporal/cross-sectional dependence, dispersion, heterogeneity, PIT rank mobility, and activity concentration. Awaiting user approval; implementation not started.

## 2026-11-27 | STAGE 05 Hypothesis Research approved

- Updated the Master Specification's STAGE 05 to define exactly two economic-value categories: Risk Control and Direct Monetization.
- Registered the approved initial pool of three Risk Control and four Direct Monetization hypotheses.
- Added an explicit economic-value filter, information-advantage requirement, predeclared falsification criteria, and net-of-cost validation requirements.
- Created seven individual hypothesis passports, a central registry, and a research-priority document under `docs/research/research_hypothesis/`.
- Created the Stage 05 research plan and a separate results directory under `docs/research/hypothesis_research/`.
- Updated next steps, cumulative knowledge, README navigation, and the Research Agent journal.
- No hypothesis experiments, model code, backtests, or runtime checks were executed. The initial pool is approved for research, not empirically validated.
- Sprint closed for 2026-11-27.


## 2026-11-30

- Advanced active research context to Stage 06 for DM-001 after user approval of the statistical design.
- Added DM-001 design, implementation, and run instructions; recorded that local execution and empirical results remain pending.
- Updated current-stage and next-step memory; preserved the distinction between statistical evidence, predictive validation, and economic value.


## 2026-12-01 | DM-001 first run and falsification review

- Reviewed user-run DM-001 result summaries and source code from GitHub commit `c7939c73927591a7184b9ced2b0a3310daf80a67`; did not independently rerun local SQLite/Parquet data.
- Recorded the full-sample joint gate result: 7/12 combinations pass, with evidence concentrated in the 240-session formation window; 120-session results weaken in 2020–2026 and 60-session formation is unsupported.
- Recorded positive available beta/volatility/VALUE controlled coefficients, while explicitly retaining missing sector/capitalization controls and untested group-specific future-price attrition.
- Added `DM001_FALSIFICATION_REVIEW_01.md`, replaced the generated placeholder report with actual results and interpretation, updated the DM-001 passport and registry, and paused the next-hypothesis handoff pending applicability checks.
- DM-001 remains `in_research`: preliminary in-sample statistical association only; no OOS prediction, alpha, causal claim, or economic value established.


## 2026-12-01 | DM-001 falsification implementation

- Narrowed the approved pass to F1, F2, and F5. F3 (historical sector/size/common factors) and F4 (rolling temporal dynamics) are conditional/deferred; F6 is excluded from this pass.
- Explicitly prohibited manual sector classification of historical tickers.
- Added a separate falsification design and modular implementation with one runner.
- F1 records coverage by signal quintile/decile, source-row absence, invalid closes, price resumption, and PIT membership state.
- F2 tests association within PIT trailing-VALUE rank bands; no hand-labeled sectors or market-cap claims.
- F5 varies HAC bandwidth and bootstrap block length at predeclared 1.0x/1.5x/2.0x values with 2,000 bootstrap repetitions by default.
- Machine outputs are directed to local data/interim; human-readable interpretation to docs/results.
- Code publication only; local execution and empirical results remain pending.


## 2026-12-01 | DM-001 paused; RC-001 handoff

- Inspected latest GitHub commit `72bfd7eb2546004f0237aee59dfd99f8a1ae0706` and read the committed DM-001 F1/F2/F5 human report.
- Recorded F1's modest Q1/Q5 coverage differences, F2's limited 240/60-only VALUE-strata result, and F5's unchanged 16/24 significance count across HAC bandwidths.
- Explicitly recorded that detailed F2/HAC/bootstrap machine outputs are not present in the GitHub tree; no local runtime was performed.
- User instructed to stop further DM-001 checks. Marked DM-001 paused rather than validated/rejected; F3/F4 remain deferred.
- Advanced the active research handoff to RC-001 design. Recorded DM-002 as the next hypothesis after RC-001.
- No experiment code was written or run.


## 2026-12-01 | RC-001 Part 1

- User-approved regularity test implemented and published: design, Python script, README/run instructions.
- Daily cross-sectional Spearman past/future RV test across nine combinations, descriptive quintiles and periods, BH adjustment, HAC inference and block-bootstrap intervals.
- Updated research journal, cumulative context and next-step handoff. No local execution or results claimed.


## 2026-12-01 | RC-001 inference calendar bug fix

- Fixed RC-001 Part 1 inference to preserve calendar positions and NaN gaps for HAC and circular block bootstrap.
- Bootstrap now samples 20-session calendar blocks, not compressed valid IC observations.
- Updated README and research handoff/memory. Inferential outputs must be regenerated; no local execution performed.


## 2026-12-02 | RC-001 Part 2 valuation and simulation correction

- Replaced strict whole-day invalidation for ordinary no-trade observations with last-close marking and cumulative return recognition on resumption.
- Added a documented 60-session terminal-disappearance zero-recovery proxy.
- Preserved prior holdings when a scheduled rebalance has no valid signal.
- Corrected portfolio mechanics from constant target weights each day to buy-and-hold quantities with drifting weights between rebalances.
- Added stale-price/delisting exposure fields and synthetic unit tests.
- Updated design, README, journal, cumulative knowledge, and next-step instructions. Local full-data execution remains pending.


## 2026-12-02 | RC-001 interpretation and DM-002 handoff

- Recorded the corrected RC-001 Part 1 evidence: nine positive and BH-significant cross-sectional past/future realized-volatility Rank IC combinations, with bootstrap intervals above zero.
- Recorded the corrected RC-001 Part 2 historical portfolio comparison: strongest risk/return rationale for excluding the highest-RV 20% and holding released capital in zero-yield cash at 20/60-session horizons; no claim of statistical significance for portfolio-metric differences or a validated allocation rule.
- Preserved the 60-session terminal-disappearance proxy caveat and the report's 171 inferred events.
- User selected DM-002, third in the first-priority sequence, as the final hypothesis to examine before the model transition.
- Next action is a formal DM-002 design proposal for approval. No code implementation is authorized yet.
- Do not automatically continue to the remaining hypotheses after DM-002; move to model research unless a concrete gap is identified.


## 2026-12-02 | DM-002 Part 1 design and implementation

- User approved the DM-002 concept without changes and authorized the design commit plus Part 1 implementation.
- Added formal design at docs/research/hypothesis_research/designs/DM002_PART1_DESIGN.md.
- Added modular package scripts/experiments/dm002/part1/ for source loading, feature construction, conditional cross-sectional OLS, Rank IC/quintile analysis, calendar-aware HAC, BH correction, and reporting.
- Primary activity measure is daily log(VALUE) robust surprise versus prior 60 sessions, using median/MAD and a 40-valid-observation minimum.
- Primary conditional test controls for past relative returns 20/60/120/240, RV60, and trailing log mean VALUE60; outcomes are 5/20/60-session future relative returns.
- Added synthetic tests for timing, missing outcomes, activity normalization, zero MAD, quintile assignment, calendar HAC, cohort separation, and regression.
- Raw VOLUME, 120-session normalization, portfolio simulation, ML, and trading rules remain deferred/out of scope.
- Code and design publication do not imply tests or empirical analysis were executed. User-side test and experiment runs are pending.


## 2026-12-03 | Model research transition and independent brainstorm

- Reviewed user-run DM-002 Part 1 report from commit `390510c`; primary conditional activity coefficients, Rank IC and Q5-Q1 spreads were insignificant across horizons.
- Recorded DM-002 as unsupported under the primary specification; activity surprise is excluded from the initial core model feature set. Period sign reversal remains descriptive only.
- Preserved the scope discrepancy: raw VOLUME and 120-session normalization were part of the broad approved concept but not included in the executed Part 1; they must not be used post hoc to rescue the null result.
- Added `docs/research/models/MODEL_RESEARCH_ASSISTANT_PROPOSAL_V1.md` as the assistant's user-approved independent proposal, explicitly not the final architecture.
- Recorded the three-version process: assistant, independent Claude proposal, user proposal; compare only after all exist, without first-version anchoring.
- No model design has been finalized and no model code has been authorized or implemented.


## 2026-12-03 | First-generation architecture and RS falsification plan

- Compared the independent assistant, Claude, and user architecture proposals.
- Added the user-approved staged architecture at `docs/research/models/MODEL_RESEARCH_ARCHITECTURE_V1.md`: RS TOP10 selector; conditional realized-volatility sizing; conditional volatility-direction forecast; final binary nonlinear ML veto.
- Recorded the key objective: RS need only be modestly and credibly better than random selection; no exceptional alpha or absolute-return target is required at this stage.
- Added `docs/research/models/RS_SELECTOR_FALSIFICATION_DESIGN_01.md` as a proposed, not-yet-approved design.
- The RS test uses the DM-001 240/60 definitions, TOP10 selection, and repeated matched random TOP10 benchmarks from the same PIT cohort; inference accounts for overlapping 60-session outcomes.
- Added reverse-ranking and shuffled-score placebos, temporal/name concentration checks, and outcome-coverage diagnostics.
- Recorded that 240/60 was selected after historical inspection, so historical walk-forward is not fully independent confirmation.
- No RS code or model implementation was authorized or executed. Awaiting user approval of the falsification design.


## 2026-12-03 | RS selector 240/60 implementation

- User approved the RS falsification construction and explicitly authorized implementation, emphasizing maximum runtime speed without quality loss.
- Added the 240/60 TOP10 runner, synthetic tests and execution README under scripts/experiments/rs_selector/.
- Updated RS falsification design status to approved/implemented; local execution remains pending.
- Optimized matched random benchmark: exact finite-population expectation and standard error when all outcomes are observed; vectorized Monte Carlo only for dates with incomplete outcomes.
- Vectorized rolling calculations, pre-indexed PIT cohorts, bounded-memory batched block bootstrap.
- Added deterministic SECID tie-breaking, bottom-10 placebo, calendar-aware inference, non-overlapping diagnostic, period summaries, coverage asymmetry, name contribution and leave-one-out diagnostic.
- Confirmed source adjustment limitation from dataset builder: corporate-action price-scale adjustments are present; cash-dividend reinvestment is not. Do not label outputs total returns.
- Missing forward outcomes remain missing and are not zero-imputed.
- Published to main; no local tests or full-data experiment have been executed by the assistant. User-side execution and pushed outputs are pending.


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


## 2026-12-04 | RS frozen; Layer 2 RV sizing design proposed

- Recorded user decision to freeze the RS 240/60 TOP10 selector and stop further RS tests/parameter searches.
- Added `docs/research/models/LAYER2_RV_SIZING_FALSIFICATION_DESIGN_01.md` as a proposal, not implementation authorization.
- Proposed matched comparison: equal-weight RS TOP10 vs RV60-quintile sizing (10/7.5/5/2.5/0%) plus a within-date randomized weight-assignment control preserving cash share.
- Updated research journal, next steps, cumulative knowledge and model architecture handoff. ML remains downstream of Layer 2.
- Corrected repository boundary: Research Agent context belongs in pipeline; do not modify biz or other agents' context.
- No experiment code was written or run.

## 2026-12-04
- Approved and implemented Layer 2 RV60 sizing on frozen RS TOP10 in `scripts/experiments/rs_rv_sizing/`.
- Added A equal-weight, B RV60 sizing and C randomized exact-weight-multiset control; fixed 60-session rebalance schedule; missing RV60 retains 10%.
- Updated Layer 2 design, model architecture handoff, research journal and next steps.
- Six synthetic tests and syntax compilation passed in assistant scratch environment; full local-data run remains pending.
- User elected to judge the return/risk trade-off after inspecting results. Do not frame the post-result judgment as confirmatory testing.

## 2026-12-04 (Layer 2 performance fix)
- Investigated apparent hang in Layer 2 runner. No unbounded loops found; the dominant bottleneck was 250 randomized full-history simulations using repeated Pandas row-level `.loc` indexing.
- Reworked portfolio simulation to use preloaded NumPy arrays and added stage/permutation progress messages.
- Synthetic parity check matched old and optimized paths/turnover for equal, RV and randomized modes to floating-point tolerance. Synthetic benchmark: 10 simulations over 2,000 sessions/50 names improved from 28.7s to 1.7s (~16.5x) in assistant scratch environment. This is not a benchmark on the user's machine or full dataset.


## 2026-12-04 | Layer 2 boolean aggregation fix

- Diagnosed stage-7 report crash: randomized metric table includes boolean path_complete; generic quantile interpolation fails with NumPy boolean subtraction TypeError.
- Updated runner to calculate mean/median/p05/p95 only for numeric non-boolean columns and emit separate boolean count/share summary.
- Commit: 9c8a3b2693d02800e3b1abf9ff06200d7f403b68.
- Updated research journal, next steps and cumulative knowledge. Full rerun and user-side tests are still required; no empirical result was reviewed.


## 2026-12-04 | Layer 2 RV60 sizing results reviewed

- Reviewed user-pushed full-history report, paired inference, period summaries, random-control metrics and runner source.
- Added `docs/research/models/results/rs_rv_sizing/LAYER2_REVIEW_01.md` with return/risk trade-off and control interpretation.
- Corrected generated report's stale note implying no local run; now identifies it as user-run full-history results with local source DB excluded.
- Recorded Layer 2 as a static volatility-suppression baseline: B annualized vol 10.70% vs A 27.43%, MDD -46.57% vs -74.56%, but CAGR 1.39% vs 3.76%, Sharpe 0.183 vs 0.275, and ~59.1% mean cash. Mean-return inference not significant.
- Against 250 matched random weight assignments, B volatility was lower than all draws, but CAGR/Sharpe percentiles were near median and MDD was not better. No claim of broad risk-adjusted superiority.
- Updated research journal, next steps, cumulative knowledge and architecture handoff. Next authorized activity is Layer 3 design proposal only; no model code until approval. Layer 4 remains deferred.


## 2026-12-04 | Layer 3 approved and implemented
- Corrected the primary benchmark from Layer 2 B to frozen equal-weight RS TOP10 per user decision.
- Committed modular RV60-direction forecast package with EDA-informed PIT features, forward target, walk-forward Logistic/GB, Brier inference, one-quintile action rule, portfolio path and matched exact weight-permutation control.
- Updated current next steps and cumulative knowledge. Code/test/full-data execution remains pending local validation; no results claimed.


## 2026-12-04 — Context ownership and active Stage 3

Centralized research-agent context policy in pipeline/llm_memory/research_agent: this is the only canonical home for technical research state. biz must not receive research checkpoints, experiment summaries, or research plans. Level 1 Stage 3 Temporal Splits & Baselines was approved; next action is implementation with horizon-specific purging and a locked final 10% holdout.


## 2026-12-04 — Stage 3 implemented

Added Level1 temporal split/baseline implementation in commit ca2a04aad521d0209a636fcb029d3c1400dd152c. User-local tests and builds pending. Research context remains exclusively in this directory; no checkpoint was written to biz.

- 2026-12-04: Optimized Level 1 Stage 3 baselines: reuse deterministic date-wise random draws across horizons, process 100-date batches, stream Parquet row groups, and report progress. Added batched-output parity test. Local tests and full-data rerun pending.


## 2026-12-04 | Stage 3 baseline review unit correction

User ran the Stage 3 split/baseline builders successfully and executed the review test suite. Seven tests passed; `test_fold_summary_and_random_reference` exposed a units bug: paired RS-minus-random differences were stored in columns named `_bp` while still in decimal-return units. Corrected both relative and raw paired differences by multiplying the date-paired mean difference by 10,000. Added an explicit synthetic assertion for both fields. Commits: 3070aac09dcb5793af883de70c11c3df521dfbca and eca9ed90c2f54c2ad541bf78a5dd68773b9b39bc. User-side rerun remains pending; do not claim tests pass yet. Once tests pass, run `python -m scripts.experiments.stock_picking.cli.review_baselines` and inspect the generated Markdown report. No Stage 4 model design until empirical Stage 3 baselines have been reviewed; keep final lockbox separate.


## 2026-12-04 | Level 1 Stage 4 model training

Added approved Stage 4 design and modular implementation: family-first model comparisons, combined pool, family ablations, bounded nonlinear pairwise tests, date-level OOS metrics, and combined-model predictions. Updated stock-picking README and research-agent handoff. User-local tests and full model execution remain pending; no empirical results are claimed.


Stage 4 review refinement: added no-skill and external frozen-RS score baselines, plus paired date-level incremental deltas for ablations, family pairs and combined ML vs RS. Local test/run remains pending.


## 2026-12-04 | Level 1 Stage 4 results reviewed; Stage 5 proposed

User pushed the Stage 4 review report (commit `9cff40b86761844ac481c7f1ef9cd6af4ddfc917`). The most promising descriptive result is Target B + Ridge combined model at H=20/60: mean paired Top-10-lift advantage over frozen RS was +0.01737 and +0.01685, respectively, with positive mean deltas in all four OOS folds. PIT liquidity showed the clearest conditional full-vs-ablation contribution. Spearman results were weaker; no significance, profitability or tradability claim is justified.

Added a proposed Stage 5 inference design covering date-level dependence-aware uncertainty, selection/multiplicity correction across the full Stage 4 comparison families, fold stability and final-lockbox restrictions. Proposal only: no code or execution until user approval.


## 2026-12-04 | Level 1 Stage 5 inference implementation

- User approved implementation of the Stage 5 dependence-aware inference design with one explicit scope correction: no portfolio test at this point.
- Implemented date-level paired comparisons from Stage 4 daily metrics, covering the full 18-test combined-vs-frozen-RS family and separate 72-test full-vs-family-ablation family.
- Added Newey-West/HAC inference with lag 299, Holm family-wise correction, and moving-block bootstrap sensitivity at 120/240/300 sessions with 1,000 replicates within each OOS fold.
- Excluded final_lockbox from confirmatory inference because the period was already inspected in Stage 3.
- Added focused CLI, synthetic tests, execution instructions and report generation. User-side test and full-data run remain pending; code publication is not evidence that tests passed.
- Frozen research order by user: Level 1 selector → Level 2 market regime → Level 3 sizing → portfolio evaluation. Portfolio work is prohibited until the first three levels are researched and frozen.
- No new features/models, no lockbox tuning, no portfolio simulation, and no rebuild of EDA/PIT/adjusted-price DB/SQLite.


## 2026-12-04 | Stage 5 empirical result reviewed

- User pushed the Stage 5 inference report. Target B + Ridge H=20 passes the predeclared Level 1 selector gate: mean paired Top-10-lift delta +0.016532, HAC(299) 95% CI [+0.007933, +0.025130], Holm p=0.00301871 over 18 primary comparisons, positive in all four OOS folds and all leave-one-fold-out estimates.
- Target B + Ridge H=60 is inconclusive after Holm correction (adjusted p=0.500416), despite positive raw estimate, HAC interval, fold means and block-bootstrap sensitivity.
- No feature family clears the 72-test ablation correction; do not attribute the selector edge to PIT liquidity or another family.
- Carry Target B + Ridge H=20 into Level 2 regime research as a frozen selector candidate. It is not a return forecast or proof of a profitable strategy.
- User sequence unchanged: selector → regime → sizing → portfolio. Portfolio test remains deferred.
- Test-suite output was not present in the pushed report; do not claim unittest success based on the inference report.


## 2026-12-05 | Panel-direction design corrections
- Replaced implicit momentum-first framing with bounded, provenance-tagged feature pool: EDA-derived plus principled statistical/structural hypotheses; no privileged family and no trader-folklore admission.
- Promoted regularized logistic and gradient boosting to co-equal primary candidates.
- Removed classifier-only economic test. Economic evaluation is conditional on statistical gate and applies to full RS Ridge selector × panel-direction 100%/0% orchestrated pipeline.
- If predictive gate fails, close panel-direction branch and proceed to RS Ridge portfolio evaluation.
- Updated journal, cumulative knowledge and next-step handoff. No feature pool frozen, implementation or experiment run authorized.


## 2026-12-06 | Current signal tool

- Added the one-click RS 240/60 + Ridge Target B/H20 signal generator and source-specific degradation monitor under scripts/tools/01_rs_ru_stocks/.
- Added user instructions under docs/tools/rs_ru_stocks/README.md.
- Added the current operational checkpoint and updated the Research Agent memory index.
- Runtime tests and full-data signal generation remain pending user execution; no generated local data/report was fabricated or committed.

## 2026-12-06 | Separate stale OOS evidence from current Ridge health

- Fixed status coupling: stale Stage 4 OOS history no longer marks a freshly generated current Ridge signal as DEGRADED.
- Added STALE historical evidence status, report section, and regression tests.
- Commit: 38ec436f83547d3852fed666cf7173e3967becbc.
- Tests and full local rerun remain pending.