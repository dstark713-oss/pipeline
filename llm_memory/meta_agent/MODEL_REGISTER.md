# Model Register and Evidence Policy

Last updated: 2026-11-29

This file records model identity, versions, validation evidence, observations and conditional preference. It is not a leaderboard and does not assign arbitrary trust scores.

## Status vocabulary

- **RESEARCH** — under development; not eligible to supply live portfolio signals.
- **VALIDATION** — frozen candidate undergoing predeclared validation.
- **SHADOW** — producing time-stamped predictions without controlling real capital.
- **ELIGIBLE** — validation reviewed; may be considered after explicit user approval.
- **ACTIVE** — explicitly approved current signal source for a defined use case.
- **SUSPENDED** — temporarily not eligible because of data, drift, operational or performance concerns.
- **RETIRED** — no longer used; retain history.

## Required record per model/version

| Field | Required information |
|---|---|
| Identity | Model ID, name, family, version, code/repository revision, owner |
| Purpose | Research question, target, horizon, universe, intended use |
| Data | Dataset/version, point-in-time rules, feature snapshot, as-of time |
| Design | Training and validation windows, WF protocol, retraining cadence |
| Coverage | Eligible observations, prediction coverage, missingness, sample size |
| Predictive evidence | Task-appropriate metrics, calibration, uncertainty, baseline comparison |
| Robustness | Subperiod/regime stability, sensitivity, leakage checks, failure modes |
| Economic evidence | Only under an approved protocol: costs, turnover, capacity and net outcomes |
| Operational evidence | Runtime reliability, input drift, latency, missing inputs |
| Deployment evidence | Shadow/paper observations and actual live outcomes, stored separately |
| Governance | Status, approval, limitations, review date and reason for changes |

## Preference policy

1. Compare models on common samples and protocols where possible.
2. Do not compare unlike targets, horizons or universes as interchangeable.
3. Keep predictive quality, calibration, economic value, robustness and operational reliability separate.
4. Show sample size and uncertainty beside metrics.
5. Prefer a model only for a defined use case where evidence is stronger.
6. Preserve model disagreement; do not average predictions or vote by default.
7. Agreement with discretionary reasoning is not evidence of model accuracy.
8. A single high backtest metric, short strong period or in-sample result is insufficient.
9. Initial discretionary LLM configuration: Claude (LLM1) and Gemini (LLM2); this is a working configuration to evaluate, not a proven ranking. DeepSeek and Qwen are challengers.
10. Record each discretionary analysis with timestamp, candidate, prompt/context packet, model version, thesis, evidence, scenarios, invalidation and outcome tracking.

## Current registry

No production-eligible research model is recorded as of this update. Initial discretionary model configuration is Claude and Gemini, pending observation and evaluation. Populate model records only from reproducible research artifacts and verified prediction/analysis logs. Never infer track record from conversational summaries alone.
