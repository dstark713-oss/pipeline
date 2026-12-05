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
- Core: four non-overlapping trailing return blocks, S_xs, V60, V20/60. Challengers: DD240, B20, DownShare60, QS20, rho60. rho60 requires synthetic validation.
- Logistic Regression and Gradient Boosting are co-equal model candidates.
- Historical walk-forward; no shadow-prospective stage.
- Statistical confirmation precedes economic evaluation. Economic evaluation applies only to the complete Ridge TOP10 × panel direction × exposure orchestrator.

## Engineering sequence
1. Target and feature dataset construction.
2. Walk-forward folds and baselines.
3. Model training and OOS probabilities.
4. Dependence-aware inference and statistical gate.
5. Portfolio-agent tool integration contract.
6. Runtime monitoring subsystem, implemented near the end and before final output contract freeze.
7. Full-pipeline economic evaluation, only after statistical confirmation.

## Runtime monitoring requirements
Monitor input health, feature distribution drift, prediction distribution drift, matured-label calibration/performance degradation, stale/incompatible model and feature-schema versions, and overall tool health. Distinguish unavailable evidence (e.g. insufficient matured labels) from observed degradation. Return component statuses, measured values, thresholds, timestamp and model/data version. Monitoring is diagnostic only and never silently changes model behavior.

## User execution contract
Research Agent commits code to main. User runs `git pull --ff-only origin main`, executes the documented PowerShell command, pushes the generated Markdown report under `docs/research/models/results/panel_direction/`, and Research Agent reviews the report from GitHub. Raw Parquet outputs remain local and ignored.

## Current checkpoint
Stage 1/2 code builds targets and features only. It does not train models, run inference, test economic value, or emit a portfolio-agent forecast contract.
