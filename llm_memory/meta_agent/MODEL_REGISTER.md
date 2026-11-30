# Model Register and Evidence Policy

Last updated: 2026-11-30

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
9. Record each discretionary analysis with timestamp, candidate, prompt/context packet, model version, thesis, evidence, scenarios, invalidation and outcome tracking.
10. LLM role assignments are workflow hypotheses, not proven model rankings. Update conditional observations from repeated, comparable cases rather than one round.

## Discretionary LLM configuration and first observations (2026-11-30)

The active workflow now collects independent views from Claude, Gemini, DeepSeek and Qwen. ChatGPT is the adjudicator and portfolio compiler, not a fifth vote.

| Model | Intended contribution | First observed strength | First observed weakness / caution |
|---|---|---|---|
| Claude | Structural analysis, scenarios, counterarguments, disciplined abstention | Clearly articulated conditional triggers and downside scenarios; surfaced weak entry quality | In this round leaned toward waiting for stronger confirmation, potentially underweighting short-horizon opportunities |
| Gemini | Impulse / structural signals and explicit scenario sizing | Produced concrete directional scenarios and levels; identified NG Long and Gold Short candidates | Moved quickly from thesis to large allocations (e.g. 20% NG, 15% Gold) without transparent contract-level risk derivation |
| DeepSeek | Tactical opportunity hunter; actively search for 1–5 day asymmetry | Expanded opportunity set and challenged passive consensus; proposed Brent Long and conditional BTC Short | Some causal chains and event claims needed verification; mixed structural and short-term arguments; sizing rationale insufficiently auditable |
| Qwen | Tactical portfolio strategist; relative attractiveness, opportunity cost, portfolio construction | Added MIX Long as a new candidate; compared asymmetric scenarios and explicitly discussed cash hurdle, contract expiry and notional vs margin | Political-negotiation catalyst was a major unverified assumption; mixed 1–5 day mandate with holding language extending to Dec 9–18; proposed precise sizing/risk without sufficient contract-level inputs |

### Round-level conclusion

- First four-model discretionary review completed on 2026-11-30 for NG, BTC, Brent, Gold and IMOEX/MIX.
- Meta-Agent adjudication elevated MIX Long to the leading candidate, with Gold Short second but conditional; Brent, NG and BTC remained neutral.
- The user approved a single IMOEX futures limit-order idea: Buy Limit 2320, 1 contract. User reports the limit order(s) are entered; fill is unverified.
- This is one qualitative observation per model, not a performance ranking, win-rate estimate or evidence of predictive superiority.
- Track subsequent thesis evolution, timing, whether orders fill, adverse excursion, favorable excursion, decision changes and realized outcomes. Do not attribute outcomes to a model if the final thesis materially changed during adjudication.

## Current registry

No production-eligible research model is recorded. Claude, Gemini, DeepSeek and Qwen are independent discretionary analysis inputs under observation; none is statistically validated as a standalone signal source. ChatGPT adjudicates and compiles; it does not count votes.
