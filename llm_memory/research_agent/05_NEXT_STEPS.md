# Current Next Steps — Research Agent

Last updated: 2026-12-06

## Active track: Level 1 Stock Picking

### Stage 1 — Targets
Implemented and user-run previously. A/B/C targets: future relative return, future cross-sectional percentile, future TOP20 membership; horizons 5/20/60. Outputs remain local/ignored.

### Stage 2 — Features
Implemented; user reported successful build. Ten PIT-date ranked features are grouped for Stage 4:
- past_returns: five non-overlapping trailing-return blocks;
- cross_security: beta120 and residual returns 0–20 / 20–240;
- risk_control: sigma60;
- pit_liquidity: current PIT liquidity rank.
The frozen RS 240/60 reference rank is not an ML input. Activity surprise remains excluded after the DM-002 primary null result. Additional context, richer PIT rank history, and movement-magnitude/directional features are deferred; do not silently add them to this run.

### Stage 3 — Temporal Splits & Baselines
Implemented; user reported successful local generation:
- 5,496 sessions; initial 50%, four sequential 10% OOS folds, final 10% evaluation block;
- horizon-specific label maturity/purge for 5/20/60;
- frozen RS TOP10, 250 matched random TOP10 draws, equal-weight PIT TOP50.
Stage 3 report was committed by user at docs/research/models/results/stock_picking/LEVEL1_STAGE3_BASELINE_REVIEW.md.
Important: Stage 3 final block was already inspected in the baseline report. It is not a pristine untouched confirmation sample.

### Stage 4 — Model Training & Incremental Feature Value
**Design and code committed; local validation/run pending.** Canonical design:
docs/research/models/LEVEL1_STAGE4_MODEL_TRAINING_DESIGN_01.md

Research question: does a feature family improve the model's out-of-sample ranking / future-leader predictions? Standalone feature IC is diagnostic only, never a gate.

Protocol:
1. Run all A/B/C targets at H=5/20/60 separately.
2. Family-only models first.
3. Combined ten-feature pool.
4. Full-vs-family-ablation comparisons.
5. Six bounded two-family interaction tests using nonlinear trees.
6. Compact model ladder: Ridge / regularized logistic and shallow histogram gradient boosting.
7. Same complete-case PIT cohort for every spec; no imputation. Constant no-skill and frozen RS 240/60 external-score baselines are evaluated on the same rows; RS is not an ML input.
8. Existing expanding folds and horizon-specific train-label maturity; fit all scalers inside train.
9. Metrics by date: A/B Spearman and top-10 target lift; C AP, ROC-AUC, log loss, top-10 precision.
10. Paired date-level deltas are persisted for full-vs-ablation and pair-vs-best-single comparisons; positive values favor the richer specification; combined ML vs frozen RS is also paired on the same dates.
11. No statistical-significance or economic-portfolio claims at this stage.

Commands from repository root (PowerShell):
```powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.stock_picking.tests.test_splits scripts.experiments.stock_picking.tests.test_baselines scripts.experiments.stock_picking.tests.test_baseline_review scripts.experiments.stock_picking.tests.test_model_training -v
python -m scripts.experiments.stock_picking.cli.train_models
python -m scripts.experiments.stock_picking.cli.review_models
```

Stage 4 reads only existing Stage 1–3 Parquets. It does not rebuild EDA, panel, adjusted DB, or SQLite. Machine outputs stay local under data/interim/stock_picking/models/ (daily metrics, summary, combined predictions, incremental_comparisons.parquet); commit the generated Markdown review only after inspecting it. Do not upload Parquets into chat.

### Stage 5 — Dependence-Aware Inference & Selection Control
**Approved, implemented and committed. Local tests and full-data execution are pending user run.**

Stage 4 report: `docs/research/models/results/stock_picking/LEVEL1_STAGE4_MODEL_REVIEW.md` (user-run report, commit `9cff40b86761844ac481c7f1ef9cd6af4ddfc917`).

Exploratory candidate: Target B + Ridge + combined ten-feature model, H=20/H=60. Fold-mean Top-10-lift deltas versus frozen RS were positive in all four folds (+0.01737 H20; +0.01685 H60), but no dependence-aware uncertainty or selection correction had yet been applied.

Stage 5 implementation:
- Reconstruct paired date-level Top-10-lift deltas directly from Stage 4 daily metrics. Do not treat fold-level averages as observations.
- Primary family: all 18 combined-vs-frozen-RS comparisons (A/B/C × H5/20/60 × Ridge/HGB), with Holm correction.
- Secondary family: all 72 full-vs-family-ablation comparisons (4 families × 9 target/horizon tasks × 2 algorithms), with separate Holm correction.
- HAC/Newey-West lag 299; moving-block bootstrap within each fold at 120/240/300 sessions, 1,000 replicates.
- Confirmatory sample is wf1–wf4 only. Exclude final_lockbox because Stage 3 baseline review already inspected that period.
- Outputs stay local under data/interim/stock_picking/inference/. Only the Markdown review may be committed after inspection.
- No new features, targets, models, model tuning, portfolio metrics or portfolio simulation.

Canonical design: `docs/research/models/LEVEL1_STAGE5_INFERENCE_DESIGN_01.md`.
Implementation:
- `scripts/experiments/stock_picking/inference.py`
- `scripts/experiments/stock_picking/cli/infer_models.py`
- `scripts/experiments/stock_picking/tests/test_inference.py`

Commands from repository root (PowerShell):
```powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.stock_picking.tests.test_inference -v
python -m scripts.experiments.stock_picking.cli.infer_models
```

Required input: existing `data/interim/stock_picking/models/daily_model_metrics.parquet`. If missing, stop and verify the Stage 4 local run; do not rebuild earlier stages automatically.

### Current Level 1 result and next step
Stage 5 report reviewed: Target B + Ridge at H=20 clears the selector inference gate against frozen RS 240/60 (mean Top-10-lift delta +0.016532; HAC(299) 95% CI [+0.007933, +0.025130]; Holm p=0.00301871 across 18 tests; positive in all four folds and all leave-one-fold-out estimates). H=60 remains inconclusive after Holm correction (adjusted p=0.500416), despite positive raw mean, HAC interval and block-bootstrap sensitivity. No feature family clears the 72-test ablation correction. See the latest Stage 5 entry in RESEARCH_JOURNAL.md and the full result report.

The supported Level 1 candidate to carry forward is Target B + Ridge, H=20. This is a relative-rank selector, not a return forecast or a validated trading strategy. Feature-family attribution remains unresolved.

### Approved research sequence

1. **Selector:** Level 1 inference is complete with one supported candidate: Target B + Ridge, H=20. Keep H=60 exploratory/inconclusive.
2. **Market regime:** Level 2 Breadth × Dispersion design is approved and implementation is published. Empirical execution is pending the user's local run. The classifier uses trailing 20-session breadth and MAD dispersion, with a strictly historical 240-session median dispersion threshold. Inference compares paired Target B + Ridge H20 versus frozen RS 240/60 on wf1–wf4 only. See `docs/research/models/LEVEL2_REGIME_DESIGN_01.md` and `llm_memory/research_agent/06_LEVEL2_REGIME_IMPLEMENTATION.md`.
3. **Sizing:** only after Level 2 results are reviewed, design how selector output and any supported regime information should affect risk allocation. No full portfolio test.
4. **Portfolio:** only after selector, regime and sizing are researched and frozen, separately design and approve portfolio evaluation.

Level 2 implementation:
- `scripts/experiments/stock_picking/level2_regime.py`
- `scripts/experiments/stock_picking/cli/run_level2_regime.py`
- `scripts/experiments/stock_picking/tests/test_level2_regime.py`

Run from repository root (PowerShell):
```powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.stock_picking.tests.test_level2_regime -v
python -m scripts.experiments.stock_picking.cli.run_level2_regime
```

Required existing inputs: PIT TOP50 panel, adjusted-price SQLite database, and Stage 4 `daily_model_metrics.parquet`. The Level 2 runner reads the database in read-only mode and does not rebuild prior stages. Machine outputs stay local under `data/interim/stock_picking/regime/`; commit the human report only after the user-run results are reviewed.

The user explicitly rejected doing the portfolio test now. Do not propose or implement it as the immediate next stage. No Stage 2 feature expansion, HGB tournament, lockbox tuning, EDA/PIT rebuild, adjusted-price DB rebuild, or SQLite writes.


## 2026-12-04 — Research lead after EDA2 review

Current Level 2 Breadth × Dispersion forward-mean-return review is null after multiplicity correction. Do not describe Risk-On/Risk-Off as validated. This does not rule out risk-state effects on future volatility, tails, drawdowns, dependence or selector quality; those are different estimands.

New research lead from EDA2: persistent movement scale. Proposed next question (design discussion only): test whether current panel scale predicts future panel scale against simple baselines. Treat time-varying systemic dependence as a separate follow-up. Do not assume two discrete states; compare continuous scale representation with discrete labels only if warranted.

No code, calculations, or new data generation approved. No change to the established selector → regime → sizing → portfolio sequence; no portfolio test. Before designing an experiment, inspect the canonical EDA2 artifacts and reconcile the stale `06_LEVEL2_REGIME_IMPLEMENTATION.md` note against `LEVEL2_REGIME_DESIGN_01.md` and the current report.


## 2026-12-04 — Next session: binary panel-direction model (design then build)

User selected a direct binary target as the preferred Level 2 direction:
- Target: whether the forward equal-weight PIT TOP50 panel return is > 0.
- Horizons: 5, 20 and 60 sessions, treated separately.
- Candidate action after predictive validation: 100% exposure if predicted probability of positive return > 0.5; otherwise 0%.
- First establish whether a genuine OOS signal exists versus constant-prevalence and simple baselines. Use chronological walk-forward, horizon-specific label maturity / overlap purge, PIT controls, train-only transformations, Brier/log loss/calibration and directional metrics.
- Specify panel return, missingness, delisting, execution timing, cash yield and costs before implementation.
- If no robust predictive signal: close this Level 2 direction and proceed to portfolio evaluation of the supported Level 1 RS Ridge selector. Do not invent another regime proxy.
- No implementation or experiment execution authorized today. Tomorrow: finalize design, then proceed only within the user's explicit build authorization.


## AUTHORITATIVE CURRENT NEXT ACTION — Panel-direction feature pool (2026-12-05)

This section supersedes the earlier “Next session: binary panel-direction model” feature/model assumptions where inconsistent.

### Approved design principles
- Target remains positive vs non-positive forward equal-weight PIT TOP50 panel return; horizons 5/20/60 are separate tasks.
- Feature pool is **EDA-informed but not EDA-exclusive**. Add principled mathematical/statistical or explicitly mechanistic candidates even if not previously surfaced in EDA.
- No privileged feature family. Momentum is not a default and not prohibited; it must earn inclusion through transparent rationale and equal evaluation, without trader folklore.
- Each feature/family records provenance/rationale. Bound the candidate pool; freeze it before outcome evaluation and account for selection/multiplicity.
- Regularized logistic and gradient boosting are co-equal primary model candidates under the same splits, baselines, metrics and statistical gate.
- Statistical predictive-skill gate first. No separate economic test of panel classifier.
- If gate passes, economic test only for the full system: frozen Level-1 Target B + Ridge H20 selector output, gated by panel direction into 100%/0% exposure, compared with relevant end-to-end baselines and with realistic execution/cash yield/costs.
- If gate fails, close panel-direction branch and proceed to portfolio evaluation of the supported RS Ridge selector; no replacement regime invention.

### Immediate next action
Form a bounded, rationale-tagged feature pool for user review and external Claude audit. No code, run, or statistical/economic test until the feature pool/design is frozen and implementation explicitly authorized.


## AUTHORITATIVE CURRENT PLAN — Panel Direction Tool (2026-12-06)

This section supersedes earlier sequencing, including Market Risk State, shadow prospective, and the previous prohibition on implementation.

### Operating contract
- No repeated engineering/data inventory stage. Dataset inventory is already complete; fix concrete defects if surfaced.
- No shadow-prospective stage. This is an inference tool for the portfolio agent, not a standalone trading model.
- Assistant authors and commits code to main.
- User runs locally after `git pull --ff-only origin main`, pushes generated human-readable reports/results, and Research Agent reads those reports.
- Machine Parquet/SQLite outputs stay local and ignored.
- Add runtime monitoring near the end, before freezing the final output contract. It must report degradation when invoked by the portfolio agent.

### Frozen research design
- Target: adjusted-price-only forward return of fixed formation-date PIT TOP50 cohort; initial equal weights; horizons 5/20/60 separately.
- Dividend / total-return limitation documented.
- Accepted pool: R(0,5), R(5,20), R(20,60), R(60,120), DD240, B20, S_xs, V60, V20/60, DownShare60, QS20, rho60. B20 retained as challenger. rho60 only after synthetic estimator validation.
- EDA-informed but not EDA-exclusive feature governance; no privileged family, no trader folklore.
- Logistic Regression and Gradient Boosting co-equal candidates.
- Historical walk-forward, horizon-specific maturity/purge, train-only preprocessing, Brier Skill primary, dependence-aware inference and multiplicity correction.
- Economic test only after statistical confirmation, and only on full Ridge TOP10 × panel-direction × exposure-orchestrator pipeline.
- If no robust signal, close panel-direction branch and evaluate supported Ridge selector portfolio.

### Implementation stages
1. **Target and feature dataset construction:** implemented in `scripts/experiments/panel_direction/`. Builds one row per date/horizon target and one row per date feature matrix. User-run pending.
2. **Walk-forward and baselines:** chronological folds, label maturity/purge, constant prevalence and simple sign baseline; freeze fold schedule and eligible observations.
3. **Models:** Logistic Regression and Gradient Boosting as equal-status candidates; bounded predeclared configurations; OOS probability predictions.
4. **Inference and statistical gate:** Brier Skill, log loss, calibration and directional diagnostics; HAC/block-bootstrap uncertainty; multiplicity correction; fold stability. No economic test unless gate passes.
5. **Portfolio-agent tool integration contract:** deterministic input/output schema, model/version/feature provenance, explicit missing-data and fallback behavior; no trade execution.
6. **Runtime monitoring:** build immediately before final output contract freeze. Report missing/invalid inputs, feature distribution drift, prediction distribution drift, matured-label calibration/performance degradation, stale model/schema versions, and overall health. Distinguish unavailable evidence from observed degradation.
7. **Full-pipeline economic evaluation:** only after statistical gate and tool integration are ready; compare frozen Ridge selector with/without direction gate, including realistic execution, costs and cash yield.

### Current checkpoint
Stage 1/2 code is published. User must run the documented tests and dataset builder, then push the generated Markdown report. No full-data execution or empirical result is claimed. Next action after report review: fix any concrete surfaced issues, then implement walk-forward and baselines.


## AUTHORITATIVE UPDATE — Panel Direction Stage 3 implementation (2026-12-06)

This section supersedes the earlier immediate-next-action wording in this file and the previous generic Stage 3/Stage 4 sequence in the implementation note.

### Correct stage order
1. Stage 1/2 target and feature dataset construction is implemented; the user has pushed the report and its summary has been reviewed.
2. Stage 3 is **validation infrastructure only**, not model training:
   - separate `scripts/experiments/panel_direction/validation.py`;
   - expanding chronological walk-forward;
   - horizon-specific label maturity for H=5/20/60;
   - purge at least H formation sessions;
   - no shuffle;
   - fold-local train-only preprocessing;
   - freeze the fold schedule and exact OOS observations;
   - define prevalence and sign-last-block baselines;
   - freeze the full pre-specified model/feature comparison family.
3. Stage 4 trains Logistic Regression and Gradient Boosting, co-equally, across the frozen specs and generates OOS probabilities. No arbitrary search/tuning.
4. Stage 5 performs dependence-aware inference and multiplicity correction. Include the already-viewed EDA2 and Level 2 evidence in the research-wide interpretation, separately from the fresh model comparison family.
5. Economic evaluation remains blocked until the statistical gate passes, and then applies only to the full frozen RS Ridge TOP10 × panel-direction × exposure orchestrator.

### Frozen Stage 3 details
- Initial train fraction: 50%; sequential OOS block fraction: 10% of formation dates. Both are explicit runner parameters and are recorded in the report.
- Training label eligibility: `target_date < test_start`, applied independently by horizon. This guarantees the forward label has matured before the first OOS formation date and removes at least H preceding formation sessions.
- Prevalence baseline: training-fold matured positive-label share.
- Sign-last-block baseline: sign of R(0,5); missing R(0,5) falls back to training prevalence.
- Frozen feature specs: Core; Core + DD240; Core + B20; Core + DownShare60; Core + QS20; Core + rho60.
- Both Logistic Regression and Gradient Boosting run on every spec for each horizon: 2 × 6 × 3. No extra combinations are authorized.
- Any learned imputation/scaling is fit on the training fold only.

### Stage 3 implementation status
Published on main:
- `scripts/experiments/panel_direction/validation.py`
- `scripts/experiments/panel_direction/run_validation.py`
- `scripts/experiments/panel_direction/tests/test_validation.py`
- frozen model/feature specification constants in `config.py`

The runner reads existing Stage 1/2 Parquets and writes a local fold manifest, exact train/purge/OOS row assignments, baseline predictions and `PANEL_DIRECTION_STAGE3_VALIDATION_REPORT.md`. It does not train models or run statistical/economic tests.

### Immediate user checkpoint
Pull main, run the focused validation tests and Stage 3 runner, then push the generated Stage 3 Markdown report. Research Agent reviews it before writing Stage 4 model training. No tests are claimed as passed until execution evidence is returned.


## AUTHORITATIVE CURRENT NEXT ACTION — Panel Direction Stage 4 (2026-12-06)

Stage 3 validation infrastructure and the user-pushed report have been reviewed. The corrected functions are present on main; no unresolved Stage 3 blocker remains. The Stage 3 report is accepted as the frozen split/baseline checkpoint.

Stage 4 design: `llm_memory/research_agent/08_PANEL_DIRECTION_STAGE4_DESIGN.md`.

Implement 180 fold fits across the frozen 2 algorithms × 6 feature specifications × 3 horizons × 5 OOS folds. Logistic Regression and bounded HistGradientBoostingClassifier are co-equal. Hyperparameters are fixed in the design; no tuning, calibration, new features, model selection, statistical inference or economics. Reconstruct and verify the exact Stage 3 split artifacts, fit preprocessing on train only, and emit probabilities for precisely the frozen OOS keys. Join Stage 3 baselines unchanged. Add synthetic tests for leakage, key coverage, deterministic probabilities and fail-closed behavior.

After implementation is committed, user pulls, runs tests and the Stage 4 runner, and pushes the Markdown report. Research Agent reviews the report before Stage 5 inference.


## AUTHORITATIVE UPDATE — Stage 4 implemented on main (2026-12-06)

Stage 3 is accepted. Stage 4 implementation is now published:
- `scripts/experiments/panel_direction/modeling.py`: frozen 180-fit training loop, exact Stage 3 reconstruction checks, train-only preprocessing, positive-class probability extraction, unchanged baseline join, local artifacts and input/config fingerprints.
- `scripts/experiments/panel_direction/run_stage4.py`: local CLI runner and human-readable report generator.
- `scripts/experiments/panel_direction/tests/test_modeling.py`: synthetic checks for frozen configurations, deterministic fits, class-probability mapping, Stage 3 artifact mismatch failures and a full 180-fit end-to-end run.
- README includes Stage 4 commands and output contract.

The implementation does not tune, calibrate, rank models, run inference or evaluate economics. Raw outputs remain ignored/local. No test execution or real-data Stage 4 run is claimed by the Research Agent.

Immediate user action: pull main, run the focused Stage 4 tests and runner, then push `PANEL_DIRECTION_STAGE4_MODEL_REPORT.md`. Review the report before Stage 5 inference.


## AUTHORITATIVE UPDATE — Stage 5 inference implemented on main (2026-12-06)

Stage 4 report has been reviewed and accepted after classifying the 90 Logistic Regression warnings as the scikit-learn 1.8+ FutureWarning for deprecated `penalty="l2"`; no convergence warnings were present. The warning is API deprecation only and does not invalidate the completed fits.

Stage 5 design is frozen in `llm_memory/research_agent/09_PANEL_DIRECTION_STAGE5_DESIGN.md`.

Published implementation:
- `scripts/experiments/panel_direction/inference.py`: strict Stage 4 prediction validation; 36 paired model/spec/horizon comparisons; Brier Skill and paired loss improvement; HAC/Newey-West inference; Holm correction; within-fold moving-block bootstrap; fold and leave-one-fold-out stability; secondary calibration/directional diagnostics; local machine outputs and report writer.
- `scripts/experiments/panel_direction/run_stage5.py`: reads only the existing Stage 4 predictions and writes the Stage 5 Markdown report.
- `scripts/experiments/panel_direction/tests/test_inference.py`: synthetic tests for Holm correction, HAC inference, deterministic block bootstrap, exact-family/key validation and a 36-comparison end-to-end run.
- README includes the exact local command and output contract.

Frozen inference settings:
- Primary Brier Skill comparator: fold-specific matured-training prevalence.
- Primary HAC lag 59; sensitivity lags 119 and 239.
- Circular moving-block bootstrap within each fold: 1,000 replicates at block lengths 60, 120 and 240.
- Holm family-wise correction across all 36 primary one-sided HAC tests.
- Statistical gate requires positive Brier Skill, positive primary HAC lower 95% bound, Holm-adjusted p < 0.05, positive bootstrap lower bounds at all block lengths, improvement in at least 4/5 folds and positive leave-one-fold-out effects.
- Sign-last-block remains descriptive; no second significance family.
- No economics, tuning, calibration, thresholds or trading logic.

Immediate user checkpoint: pull main, run the focused Stage 5 test module and runner, then push `PANEL_DIRECTION_STAGE5_INFERENCE_REPORT.md`. Raw CSV/JSON outputs remain local and ignored. Research Agent must review the real-data report before deciding whether the statistical gate passed. No tests or real-data Stage 5 execution are claimed as completed by the Research Agent.


## DEBUG CHECKPOINT — Stage 5 OOS key validation fix

User's first real Stage 5 run failed in the input validator because it compared the first candidate's OOS keys against the next candidate globally, even when the horizon changed. This incorrectly treated legitimate horizon-specific sample sizes as candidate key mismatches (the real Stage 3 totals differ: H5 2,737; H20 2,730; H60 2,710).

Fixed in inference.py by maintaining one reference OOS key set per horizon and comparing all 12 model/spec candidates only against other candidates at the same horizon. Added a synthetic test with deliberately different OOS sample counts across horizons while requiring identical keys within each horizon. The existing corruption test still checks that a genuine within-horizon candidate mismatch fails closed.

Fix commits:
- implementation: 681a437998fd4ea5105f4b0b6d659a7ff41ae86c
- test: ede9bd4b2a7181311f9a79cace946646d4598676

The user should pull main and rerun the focused test module before rerunning Stage 5. No real-data inference result has been produced yet.


Follow-up test hardening: the deliberately corrupted OOS date now shifts by 1,000 days so it cannot collide with an existing row and accidentally trigger the duplicate-key guard before the intended within-horizon alignment assertion. Commit: 73ea3426b9ad1bc5cb84aaa2c9d310375624c388. Regression test updates are committed; no local execution is claimed.


## AUTHORITATIVE UPDATE — Stage 5 result reviewed (2026-12-06)

The user executed Stage 5 on the frozen Stage 4 predictions and pushed `PANEL_DIRECTION_STAGE5_INFERENCE_REPORT.md`. The report records 98,124 OOS rows and all 36 frozen comparisons. **Zero candidates clear the predeclared statistical gate.** The best candidate (Logistic Regression, Core+B20, H=5) has Brier Skill +0.00075, HAC(59) lower 95% bound -0.00397, raw one-sided p=0.46535, Holm p=1.0 and only 2/5 positive folds. All other candidates have negative Brier Skill. Close the panel-direction branch; no post-hoc tuning, new features, thresholds or replacement regime classifier.

### Next research line
Return to the supported Level 1 selector: **Target B + Ridge, H=20**. The next task is to design its portfolio evaluation separately, freezing execution timing, rebalance/holding protocol, turnover, transaction costs, cash yield, benchmark and risk metrics before any full-data run. Do not launch an ad hoc portfolio simulation. The selector's statistical ranking result is not itself a portfolio result.

### Small Stage 5 reporting correction
The report listed sensitivity HAC lags as 59/119/239 because the implementation redundantly included the primary lag 59 in its sensitivity tuple. The frozen design specifies primary lag 59 and sensitivity lags 119/239. Corrected the code and added a test in commits `ff642ab247994d0f8743147b1cde7dbc519c7e25` and `158564a550b928674b8fb423cd45f803d7df613b`. This does not change primary statistics or the gate decision. After pulling, rerun the focused Stage 5 tests and Stage 5 runner from the existing local prediction Parquet, then push the regenerated Markdown report. Tests and rerun have not yet been independently verified by the Research Agent.


## AUTHORITATIVE CURRENT NEXT ACTION — Trend × Volatility Gate (2026-12-06)

The user approved one final, simple panel-state statistical experiment before deciding whether Ridge remains an analytical selector or can be paired with a validated regime signal. This supersedes the older next-step instruction to proceed directly to portfolio evaluation after closing panel-direction ML.

### Frozen question and rule
- Test whether the H=20 forward adjusted-price return of the fixed formation-date PIT TOP50 cohort is higher after a Risk-on than a Risk-off state.
- Trailing trend: 20-session compounded return of the daily equal-weight PIT panel return series, requiring at least 16 valid sessions.
- Volatility: existing Stage 1/2 `v20_60` feature.
- Threshold: prior 756 trading-session 80th percentile of `v20_60`, excluding current date and requiring a complete window.
- Risk-on iff trend20 > 0 and v20_60 <= prior q80; Risk-off otherwise when signal inputs are available. Missing inputs remain unavailable.
- One primary horizon H=20, one primary conditional-mean difference. No alternative thresholds/horizons/states.

### Inference and gate
- HAC/Newey-West lag 59; circular moving-block bootstrap with 1,000 replicates and blocks 60/120/240.
- Four chronological periods and leave-one-period-out stability.
- Pass requires positive Risk-on minus Risk-off mean, positive HAC 95% lower bound, one-sided p < .05, positive bootstrap lower bounds at every block length, at least 3/4 positive estimable periods, all four LOO estimates positive, and >=100 observations per state.
- This is historical conditional-return inference only. No portfolio metrics, Ridge conditioning, exposure, or trading simulation. Dataset reuse/data-snooping caveat must remain explicit.

### Implementation published on main
- Design: `docs/research/models/TREND_VOLATILITY_GATE_DESIGN_01.md`.
- Logic/inference: `scripts/experiments/panel_direction/regime_gate.py`.
- Runner: `scripts/experiments/panel_direction/run_trend_volatility_gate.py`.
- Synthetic tests: `scripts/experiments/panel_direction/tests/test_regime_gate.py`.
- README has exact run instructions and input/output contracts.

### User checkpoint
After pull, run:
```powershell
python -m unittest scripts.experiments.panel_direction.tests.test_regime_gate -v
python -m scripts.experiments.panel_direction.run_trend_volatility_gate
```
The runner consumes existing Stage 1/2 Parquets and the established read-only price loader; it does not rebuild upstream datasets. Push only `TREND_VOLATILITY_GATE_STATISTICAL_REPORT.md`; raw machine outputs remain local/ignored. Research Agent must review the real-data report before deciding whether the gate passed. No tests or empirical run have been independently executed by the Research Agent.

If the gate fails, close this regime hypothesis and keep Ridge as an analytical selector without a validated panel-state signal. If it passes, the only next permitted step is to design (not automatically run) a separate full-pipeline economic test: frozen Ridge TOP10 × state gate × exposure, with execution, costs, cash yield and benchmarks.


## AUTHORITATIVE RESULT — Trend × Volatility Gate closed (2026-12-06)

The user pushed and the Research Agent reviewed `docs/research/models/results/panel_direction/TREND_VOLATILITY_GATE_STATISTICAL_REPORT.md`.

- Valid observations: 2,126; signal-available dates: 2,154.
- Risk-on 1,007; Risk-off 1,119; mean H20 difference +0.00616950.
- HAC(59) 95% CI [-0.00860159, +0.02094060], one-sided p=0.20649981.
- Bootstrap 95% CIs for blocks 60/120/240 all cross zero.
- Chronological periods: 0/0 in period 1; 34/19 in period 2 (not estimable); period 3 delta -0.00102227; period 4 delta +0.01493556. LOO excluding period 4 gives -0.00140664.
- Predeclared gate FAILS on inference and temporal stability. Do not alter periods, tune thresholds, try HMM/PCA, or create a replacement rule to rescue this result.
- The Research Agent reviewed the report and implementation but did not independently execute local tests or reproduce the full-data run.

### Next action
Close the regime hypothesis. Keep Target B + Ridge H20 as an analytical selector, without a validated regime gate. Prepare a separate frozen design for a Ridge-only portfolio evaluation, specifying execution timing, rebalance/holding protocol, turnover, transaction costs, cash yield, benchmarks and risk metrics. Do not run an ad hoc simulation. The historical data reuse and adjusted-price/dividend limitations remain explicit.


## AUTHORITATIVE CURRENT ACTION — Ridge H20 direct portfolio risk test (2026-12-06)

The user explicitly approved moving directly to a portfolio test of the supported selector, despite the prior research sequence's deferred portfolio test. This is the only active work now. Do not start the portfolio-agent tool/README, information audit, or next research design until the user has run this test and the report has been reviewed.

### Frozen test
- Stage 4 security-level predictions from `data/interim/stock_picking/models/combined_model_predictions.parquet`; filter Target B, Ridge, H=20, OOS folds wf1-wf4. Exclude final_lockbox because it was previously inspected.
- Select TOP10 by model predicted future cross-sectional percentile. Do not use target_value or future outcomes in construction.
- Matched baseline: frozen `reference_rs_240_60_rank` TOP10 from the same complete-case prediction cohort. Rank direction verified from `features.py`: ascending percentile rank means higher is better.
- Broad baseline: full formation-date PIT cohort, up to 50 names, equal weight. Cash return is 0, not SBMM proxy.
- Signal at close t, execute adjusted open t+1. Each signal opens a buy-and-hold vintage with up to 1/20 current NAV, limited by available cash. Hold fixed quantities for 20 open-to-open intervals, then exit. Up to 20 vintages overlap; no intra-vintage rebalance. Initial deployment ramps over the first 20 sessions.
- Net same-SECID exits and entries before calculating transaction costs, so rolling an overlapping position does not create fictitious sell/rebuy costs. Charge costs on actual net buys/sells.
- Cost sensitivity: 0/5/10/25/50 bps per side. No leverage. Unexecutable entry slices remain cash; expired positions without an open remain locked and are retried. Terminal marking follows the established 60-session-after-last-valid-open policy.
- Risk outputs include return/CAGR, vol, Sharpe/Sortino, max drawdown/duration, worst day and rolling 20/60-session returns, VaR/CVaR, exposure/cash, stale/locked positions, turnover, costs, concentration and terminal write-offs.
- Adjusted-open returns do not reinvest cash dividends. No market impact, taxes, SBMM yield or capacity model. Results are not a live-trading recommendation.

### Implementation published on main
- Design: `docs/research/models/RIDGE_H20_PORTFOLIO_TEST_DESIGN_01.md`
- Engine: `scripts/experiments/stock_picking/portfolio_test.py`
- Runner: `scripts/experiments/stock_picking/cli/evaluate_ridge_portfolio.py`
- Synthetic tests: `scripts/experiments/stock_picking/tests/test_portfolio_test.py`
- Report destination: `docs/research/models/results/stock_picking/RIDGE_H20_PORTFOLIO_TEST_REPORT.md`
- Local outputs: `data/interim/stock_picking/portfolio_test/` (do not commit generated Parquet/CSV/JSON).
- Current main HEAD at implementation checkpoint: `9c91b0a2ebf67b83861091ad3474800f21594c76`.

### User checkpoint
From repository root:
```powershell
git pull --ff-only origin main
python -m unittest scripts.experiments.stock_picking.tests.test_portfolio_test -v
python -m scripts.experiments.stock_picking.cli.evaluate_ridge_portfolio
```
Commit only the Markdown report after reviewing it. The Research Agent has not run the synthetic tests or real-data portfolio test. GitHub Actions currently reports zero workflow runs; do not claim tests pass. Review the report before any subsequent work.

### Explicit next sequence after report review
Regardless of portfolio result: (1) implement the portfolio-agent tool and README; (2) perform an information audit and encode verified conclusions/limits in the portfolio agent's context; (3) only then design the next research line. No next research is to be designed now.


### Portfolio test implementation correction (2026-12-06)

The engine was further reviewed and refined after the initial implementation note above:
- Overlapping vintages are true buy-and-hold lots, not daily rebalanced target weights.
- Due vintage sells and new buys are netted by SECID before costs to avoid charging a fictitious sell/rebuy round trip when a name remains selected.
- Expired untradeable holdings remain locked and are retried; full-history price marking prevents premature terminal write-off at the simulation slice boundary.
- The report explicitly states risk is daily adjusted-open-to-adjusted-open; intraday drawdowns/liquidation are not measured.
- The PIT benchmark uses the full date-specific PIT cohort of up to 50 names (not an assumption of exactly 50 on every historical date).

Latest engine commit: `4d71467cfddeedb50f8af1b5243e84bebbc2b346`; latest design commit: `ebb3939b9b4149c647a6e9fad1234478f3cfdf85`. Synthetic tests and empirical run remain unexecuted by the Research Agent; the user must run the commands above and supply the report.


### Report review finding — effective holdings metric correction required (2026-12-06)

The first user-pushed Ridge portfolio report (commit `e68ce5a04121e78e14b958f503e5e689b4cdbf00`) shows strong headline performance, but review found a reporting bug in `effective_names`: the implementation used `1 / sum(raw_NAV_weights^2)` rather than normalizing weights by invested exposure. During partial cash deployment this inflated effective holdings far beyond the actual number of held securities (e.g. report mean effective names 2,026 for PIT TOP50 while mean positions were 45.9). This does not change NAV, returns, costs, drawdowns, volatility or turnover; it invalidates only the effective-holdings/concentration diagnostic.

Corrected formula: `sum(position_weights)^2 / sum(position_weights^2)`, where position weights are relative to NAV. Added a synthetic test with 5% gross exposure and two equal holdings, which must report exactly 2 effective names.
- Engine fix: `28c1518f6a0c05c3d611d37a3020b8a62015d418`
- Regression test: `3c0a2c6d55e0c8a75697342d60bc9f2db167a619`

User must pull, rerun focused unit tests and the same portfolio runner, then push regenerated Markdown report. Until then, do not quote effective holdings values from the first report. All headline return/risk values above are unaffected by this formula correction. Do not start portfolio-agent tool/README or information audit until the corrected report is reviewed.


---

## 2026-12-06 update — current operational task: RS/Ridge signal tool

The user approved the orchestrator design and requested implementation of a one-click current-signal tool. This section supersedes earlier statements in this file that portfolio evaluation was still deferred or that no current signal generator existed.

Implementation is committed on main:
- scripts/tools/01_rs_ru_stocks/run.py — IDE Run-button launcher; no CLI arguments.
- scripts/tools/01_rs_ru_stocks/orchestrator.py — builds report and machine-readable package.
- scripts/tools/01_rs_ru_stocks/signals.py — latest RS 240/60 and Ridge Target B/H20 signal generation.
- scripts/tools/01_rs_ru_stocks/degradation.py — independent source health and historical OOS monitor.
- scripts/tools/01_rs_ru_stocks/tests/test_core.py — pure-logic unit tests.
- docs/tools/rs_ru_stocks/README.md — user instructions and status definitions.

Behavior:
1. Require the latest PIT panel date to equal the latest adjusted TQBR/EQBR database date. A stale panel blocks generation.
2. Rebuild the existing approved feature matrix from adjusted prices.
3. Compute RS 240/60 using the frozen Stage 4 reference feature.
4. Rebuild Target B/H20 labels and fit the frozen Stage 4 Ridge estimator (StandardScaler + Ridge(alpha=1000)) on all complete-case rows whose H20 endpoint is strictly earlier than the current signal date.
5. Score the latest complete-case PIT TOP50 cohort and emit independent TOP10 lists.
6. Monitor current coverage, minimum training size, score degeneracy, and paired Stage 4 OOS Ridge-vs-RS Top-10 lift on wf1–wf4.
7. Write docs/tools/rs_ru_stocks/latest.md; machine JSON/history stay under ignored data/output/rs_ru_stocks/.

The historical OOS monitor is explicitly a warning diagnostic, not a live expected-return estimate. Existing Stage 4 OOS history may be stale; this can mark Ridge DEGRADED while still publishing its candidate list. One blocked source does not disable the other. No score blending, position sizing, order execution, or data refresh is performed.

Validation status: code inspected and committed; assistant has not run local tests or the full-data signal generation because the local Parquet/SQLite data and project runtime are not available in this session. The user must pull main, run scripts/tools/01_rs_ru_stocks/tests/test_core.py (or unittest discovery), then click Run on scripts/tools/01_rs_ru_stocks/run.py. Do not describe the tool as runtime-validated until those results are reported.

## 2026-12-06 follow-up — rerun current signal tool after OOS status fix

The user reported that the current Ridge signal was marked DEGRADED only because Stage 4 daily OOS metrics stopped at 2024-10-10. This was an incorrect coupling: current Ridge was successfully refit on 150,121 rows with latest matured label endpoint 2026-12-04, while the stale date belonged to a separate historical OOS artifact.

Fix committed on main: 38ec436f83547d3852fed666cf7173e3967becbc. Current Ridge health is now independent from historical OOS freshness. The OOS diagnostic reports STALE or UNAVAILABLE separately; only sufficiently recent paired OOS underperformance degrades Ridge. Regression tests were added but not executed by the assistant.

Next action: pull main and rerun scripts/tools/01_rs_ru_stocks/run.py. Confirm Ridge status and the separate historical OOS status in docs/tools/rs_ru_stocks/latest.md.