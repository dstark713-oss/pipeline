# Model and Quantitative Tool Register

Last updated: 2026-12-01

This register is for quantitative research/models/tools that may inform portfolio management. The former LLM discretionary-trading ensemble and model-role leaderboard are retired.

## Current availability

- Portfolio Management Agent currently has **no ML tools**.
- Research Agent outputs may be considered where relevant, with their provenance and validation status distinguished.
- No model is assumed to be live, validated or available merely because it exists in the research repository.

## Evidence requirements for future quantitative models

For a model/tool, record:
- identity, version and implementation;
- intended task, target, horizon and universe;
- data provenance, point-in-time rules and snapshot;
- training/validation protocol, including walk-forward/OOS where relevant;
- coverage and sample size;
- predictive metrics, calibration and uncertainty;
- robustness, subperiod stability, sensitivity and leakage checks;
- economic assessment only under a defined protocol, including costs and turnover;
- runtime/operational reliability;
- deployment status and limitations.

## Evidence policy

- Keep predictive quality, economic performance, robustness and operational reliability separate.
- Compare models using comparable samples and protocols where possible.
- Show uncertainty and sample size.
- Do not infer model quality from a single metric, backtest, short period or narrative alignment.
- Do not invent model outputs or imply tools are connected when they are not.
- No production-eligible or live portfolio ML signal source is recorded for this agent as of 2026-12-01.
