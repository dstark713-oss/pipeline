# Panel Direction Tool — Implementation Plan

## Purpose
A direction-inference component for the portfolio agent. It is not a standalone trading strategy and does not execute orders or allocate capital by itself.

## Frozen research design
- Formation-date PIT TOP50 cohort is fixed for each target observation.
- Initial weights are equal; adjusted prices only.
- Forward horizons 5, 20 and 60 trading sessions are separate binary tasks.
- Label is 1 when the fixed cohort's equal-weight forward return is strictly positive, otherwise 0.
- Retain a target only when at least 80% of formation-cohort members have valid adjusted prices at both endpoints. Average valid constituent returns equally and record actual coverage/count. Do not impute missing constituent returns. This observed-subset renormalization is an explicit limitation.
- Dividend/total-return completeness is not guaranteed by adjusted-price target.
- Feature pool: R(0,5), R(5,20), R(20,60), R(60,120), DD240, B20, S_xs, V60, V20/60, DownShare60, QS20, rho60.
- Core: four non-overlapping trailing return blocks, S_xs, V60, V20/60. Challengers: DD240, B20, DownShare60, QS20, rho60. B20 is explicitly retained. rho60 has a synthetic estimator test.
- Logistic Regression and Gradient Boosting are co-equal primary candidates.
- No shadow-prospective stage. No standalone classifier economic test.

## Frozen comparison family
Both model candidates are evaluated on each of the following six feature specifications, separately for H=5/20/60:
1. Core
2. Core + DD240
3. Core + B20
4. Core + DownShare60
5. Core + QS20
6. Core + rho60

This is a pre-specified family of 2 algorithms × 6 feature specifications × 3 horizons. It is not a search over arbitrary combinations. The frozen definitions live in `scripts/experiments/panel_direction/config.py`.

Baselines, evaluated on exactly the same OOS observations:
- Prevalence baseline: constant probability equal to the positive-label share in matured training labels.
- Sign-last-block baseline: sign of the latest completed R(0,5) block; missing R(0,5) falls back to training prevalence.

## Validation protocol
- Expanding walk-forward; sequential contiguous OOS blocks; no shuffling.
- Default initial history is 50% of formation dates; default OOS block size is 10% of dates. The split fractions are explicit CLI parameters and recorded in the report.
- Fold schedule is constructed separately for each horizon.
- Training labels are eligible only if `target_date < test_start`. This enforces label maturity and purges at least H formation sessions before each OOS block.
- Invalid labels are excluded from training and OOS scoring.
- Any imputation, scaling, or other learned transformation is fit on the training fold only and then applied unchanged to OOS rows.
- Both baselines and all models use identical OOS observations within each horizon/fold.
- No final holdout is silently introduced; every post-initial chronological block is an OOS fold.

## Engineering sequence and status

### Stage 1/2 — Target and feature datasets
Implemented under `scripts/experiments/panel_direction/`:
- `data.py`, `targets.py`, `features.py`, `run.py`
- target and feature synthetic tests
- user-run report: `docs/research/models/results/panel_direction/PANEL_DIRECTION_STAGE1_2_DATASET_REPORT.md`

The user has pushed the Stage 1/2 report. Its construction summary was reviewed. The full local test command and dataset build have not been independently executed by the Research Agent.

### Stage 3 — Validation infrastructure
Implemented:
- `validation.py`: horizon-specific expanding folds, maturity/purge, fold manifest, exact train/purge/OOS row assignments, same-row baseline predictions, train-only preprocessing helpers, frozen-spec validation.
- `run_validation.py`: reads only Stage 1/2 local Parquets; writes local fold manifest, exact row assignments and baseline predictions plus a human-readable report.
- `tests/test_validation.py`: chronological ordering, non-overlap, horizon-specific maturity, purge, exact row assignments, baselines, missing-baseline fallback, train-only preprocessing and frozen comparison family.

Stage 3 does not train either predictive model and does not calculate the statistical gate or economics. User execution and report review are pending.

### Stage 4 — Model training and OOS probabilities
Only after Stage 3 outputs are reviewed:
- Train Logistic Regression and Gradient Boosting for all six frozen feature specifications and each horizon.
- Fit preprocessing independently inside each training fold.
- Persist OOS probabilities on the exact Stage 3 OOS rows.
- No tuning or additional feature/model combinations beyond the frozen family.

### Stage 5 — Inference and statistical gate
- Primary probability metric: Brier Skill against the fold-specific prevalence baseline.
- Also report log loss, calibration and directional diagnostics.
- Dependence-aware uncertainty (HAC/block bootstrap), fold stability and multiplicity correction across the full pre-specified comparison family.
- Research-wide interpretation must separately account for already viewed EDA2 and Level 2 results; they are not fresh independent evidence.
- No economic evaluation before this gate.

### Stage 6 — Portfolio-agent integration contract
Deterministic input/output schema, model/version/feature provenance, explicit missing-data and fallback behavior; no trade execution.

### Stage 7 — Runtime monitoring
Implement near the end, immediately before freezing the final output contract. Monitor input health, feature distribution drift, prediction distribution drift, matured-label calibration/performance degradation, stale/incompatible model and feature-schema versions, and overall tool health. Distinguish unavailable evidence (e.g. insufficient matured labels) from observed degradation. Monitoring is diagnostic only and never silently changes model behavior.

### Stage 8 — Full-pipeline economic evaluation
Only after statistical confirmation and tool integration readiness. Evaluate the complete frozen RS Ridge TOP10 × panel-direction gate × exposure orchestrator against relevant end-to-end baselines, with realistic execution, turnover, costs and cash yield. Never test the classifier economics in isolation.

## User execution contract
Research Agent commits code to main. User runs `git pull --ff-only origin main`, executes the documented PowerShell commands, pushes the generated Markdown report under `docs/research/models/results/panel_direction/`, and Research Agent reviews it from GitHub. Raw Parquet/SQLite outputs remain local and ignored.

## Current checkpoint
Stage 1/2 report has been reviewed. Stage 3 code and tests are published but not yet run by the user. The next action is to pull, run the focused tests and Stage 3 runner, then push `PANEL_DIRECTION_STAGE3_VALIDATION_REPORT.md`. No predictive model has been trained and no empirical predictive-skill result is claimed.


## AUTHORITATIVE UPDATE — Stage 3 reviewed; Stage 4 designed (2026-12-06)

Stage 3 is reviewed and accepted. The current `main` code contains the corrected fold-assignment and baseline-fold iteration. The pushed report `PANEL_DIRECTION_STAGE3_VALIDATION_REPORT.md` records 5 expanding OOS folds for each horizon and the frozen comparison family. The 57 valid purged rows in H=60 fold 4 reflect invalid/missing labels within the 60-session purge interval; the temporal interval itself remains 60 sessions. No unresolved Stage 3 design blocker is identified.

Stage 4 design is recorded in `llm_memory/research_agent/08_PANEL_DIRECTION_STAGE4_DESIGN.md`.

Frozen Stage 4 contract:
- 180 fits: 2 algorithms × 6 feature specs × 3 horizons × 5 folds.
- Logistic Regression: L2, C=1, lbfgs, max_iter=2000, tol=1e-4, no class reweighting; train-fold median imputation + standard scaling.
- Gradient Boosting: HistGradientBoostingClassifier, log_loss, learning_rate=.05, max_iter=100, max_leaf_nodes=7, min_samples_leaf=50, l2_regularization=1, early_stopping=False, fixed project seed; train-fold median imputation, no scaling.
- Reconstruct Stage 3 splits and verify against persisted manifest, exact assignments and baseline OOS keys. Fail closed on any mismatch.
- Train only on matured Stage 3 train indices; predict only on exact OOS test indices. Fit preprocessing on training rows only.
- Persist model probabilities on identical OOS keys and join unchanged Stage 3 baselines.
- Fail closed on missing/all-missing features, one-class training folds, convergence/fit errors, duplicate or missing OOS keys, or invalid probabilities.
- No tuning, calibration, model selection, significance tests, or economics in Stage 4.
- User runs locally and pushes the human-readable Stage 4 report; raw artifacts remain local.

Next action: implement Stage 4 exactly to this design, with synthetic tests. Stage 5 inference remains separate.


## AUTHORITATIVE UPDATE — Stage 4 implementation published (2026-12-06)

Stage 3 validation artifacts and report are reviewed and accepted. Stage 4 is implemented on main:
- `modeling.py`: exact persisted Stage 3 manifest, date-role assignments and baseline outputs are reconstructed and verified before fitting. Mismatches fail closed.
- `run_stage4.py`: CLI runner reads only existing Stage 1/2 and Stage 3 artifacts; it does not rebuild upstream datasets.
- `tests/test_modeling.py`: frozen parameter checks, deterministic model checks, positive-class mapping, mismatch tests and synthetic end-to-end 180-fit coverage.
- README documents the local command and artifact/report paths.

Frozen fit count is 180 (2 algorithms × 6 specs × 3 horizons × 5 folds). Logistic Regression uses train-fold median imputation + scaling. HistGradientBoostingClassifier uses train-fold median imputation only, with early stopping disabled. Stage 3 baselines are joined unchanged. Local outputs are ignored: model predictions Parquet, fit manifest CSV and run metadata JSON. The runner writes `PANEL_DIRECTION_STAGE4_MODEL_REPORT.md`.

Stage 4 remains strictly descriptive/engineering output. No winner selection, predictive-skill inference, economics, or tuning is performed. The Research Agent has not executed the tests or real-data runner; do not claim either has passed.

Next checkpoint: user pulls main, runs the Stage 4 test module and runner, and pushes the generated Markdown report. Review it before designing/executing Stage 5 inference. Runtime monitoring remains a later-stage requirement immediately before final output-contract freeze.


## AUTHORITATIVE UPDATE — Stage 5 inference implementation published (2026-12-06)

Stage 4 is accepted. Its 90 Logistic Regression warnings were all the scikit-learn FutureWarning about deprecated `penalty="l2"` under sklearn 1.9.0. No convergence warnings were reported; no Stage 4 refit is required. The deprecation was subsequently removed from `modeling.py` by replacing `penalty="l2"` with the equivalent `l1_ratio=0`; the frozen-configuration test was updated. This is a parameterization cleanup, not a model change, and does not require rerunning the already-generated Stage 4 predictions.

Stage 5 is implemented:
- `inference.py`: validates all 36 frozen candidates, shared OOS keys/labels/baselines, five folds and probability integrity; calculates Brier Skill, paired Brier-loss improvement, HAC inference, Holm correction, moving-block bootstrap, fold/LOO stability and secondary diagnostics.
- `run_stage5.py`: runs inference from the existing local Stage 4 Parquet and writes the human-readable report.
- `tests/test_inference.py`: synthetic tests cover Holm, HAC, deterministic bootstrap, fail-closed input validation and the full 36-comparison workflow.

Frozen Stage 5 settings are recorded in `09_PANEL_DIRECTION_STAGE5_DESIGN.md`: primary HAC lag 59; sensitivity lags 119/239; circular within-fold moving-block bootstrap at 60/120/240 sessions, 1,000 replicates; Holm correction across the full 36-test primary family. Gate requires positive Brier Skill, positive HAC lower confidence bound, Holm p < .05, positive bootstrap lower bounds at all block lengths, at least 4/5 positive folds and positive leave-one-fold-out estimates.

Next action: user runs `python -m unittest scripts.experiments.panel_direction.tests.test_inference -v` and `python -m scripts.experiments.panel_direction.run_stage5`, then pushes `PANEL_DIRECTION_STAGE5_INFERENCE_REPORT.md`. Stage 5 real-data results have not yet been executed or reviewed. No economic evaluation is allowed before the statistical gate is reviewed and passed.


## DEBUG CHECKPOINT — Stage 5 validation bug fixed

The first user real-data run exposed a validator bug, not a dataset issue. The input validator used one global OOS-key reference across all 36 candidates. Since OOS counts legitimately vary by horizon (Stage 3 totals: H5 2,737; H20 2,730; H60 2,710), the first H5/H20 comparison failed despite candidates being aligned within each horizon.

Correction: key references are now scoped by horizon. Candidate key equality is checked among all model/spec combinations for the same H only. Synthetic tests now create different sample sizes across horizons and verify that this is accepted while a true within-horizon key mismatch is rejected.

Commits: implementation 681a437998fd4ea5105f4b0b6d659a7ff41ae86c; regression test ede9bd4b2a7181311f9a79cace946646d4598676. The user must pull and run the focused tests before rerunning the real Stage 5 job. No tests were executed by the Research Agent runtime.


## 2026-12-06 — Trend × Volatility Gate statistical experiment

The user approved one final simple regime hypothesis after the panel-direction ML branch failed its statistical gate. The approved experiment is not a portfolio or Ridge test.

Frozen design: `docs/research/models/TREND_VOLATILITY_GATE_DESIGN_01.md`.
Implementation:
- `regime_gate.py`: PIT trend/volatility state construction, H=20 conditional mean difference, HAC lag 59, circular moving-block bootstrap, four-period and leave-one-period-out stability, descriptive state and episode diagnostics, frozen gate.
- `run_trend_volatility_gate.py`: reads existing Stage 1/2 target and feature Parquets, uses the existing read-only adjusted-price loader and PIT membership to reconstruct the daily panel return series, and writes local outputs plus a human-readable report.
- `tests/test_regime_gate.py`: synthetic chronology/no-lookahead, state rule, index validation, positive-effect/bootstrap determinism and horizon fail-closed checks.

No tests or real-data execution have been run by the Research Agent. User execution and report review are the next checkpoint. No portfolio or trading rule is authorized by a statistical pass; it only permits a separately designed full Ridge TOP10 × state-gate × exposure economic evaluation.
