# Next Steps and Open Research

Last updated: 2026-12-01

## Current stage: STAGE 06 — DM-001 applicability and falsification

**Current focus:** establish where relative-return persistence holds, weakens, or becomes unidentifiable before moving to another hypothesis.

- Initial design: `docs/research/hypothesis_research/designs/DM001_RESEARCH_DESIGN_01.md`.
- Implementation: `scripts/experiments/dm001/01_relative_return_persistence.py`.
- User-run compact results: `docs/research/hypothesis_research/results/dm001/`, pushed in commit `c7939c73927591a7184b9ced2b0a3310daf80a67`.
- Main interpretation and applicability questions: `docs/research/hypothesis_research/results/dm001/DM001_FALSIFICATION_REVIEW_01.md`.
- DM-001 remains `in_research`: seven of twelve predeclared full-sample combinations pass the joint Rank IC / Q5–Q1 criterion; evidence is concentrated in 240-session formation. No OOS predictive or economic validation.
- Highest priority: measure future-outcome availability by signal quintile, formation window, horizon, and period; investigate missing/delisted instruments and terminal returns. Overall coverage is not enough to rule out informative attrition.
- Then assess PIT TOP50/trailing-VALUE selection, available historical sector/size/common-factor exposures, temporal effect-size decay, and predeclared inference sensitivity.
- Do not start DM-002 or another hypothesis until the applicability review is complete and the next scope is explicitly approved.
- Do not describe DM-001 as an alpha factor, main alpha candidate, OOS predictor, or profitable strategy.

## Approved hypothesis pool

Stage 05 has exactly two categories:
- **Risk Control:** preserve capital and improve capital-use efficiency.
- **Direct Monetization:** identify reproducible sources of additional net return.

Approved initial pool (approved for research, not empirically validated):
- RC-001 — volatility-state forecasting.
- RC-002 — changing asset dependence and systemic risk.
- RC-003 — activity as a possible risk warning.
- DM-001 — relative-return persistence.
- DM-002 — activity and future relative returns.
- DM-003 — heterogeneity and asset-selection opportunity.
- DM-004 — compensation for bearing risk.

## Closed stage

EDA2 blocks 1–7 are complete and interpreted. Consolidated report:
`docs/research/eda2/results/compilation/EDA2_RESULTS_COMPILATION.md`

Do not reopen EDA2 blocks without explicit request or concrete material error. EDA2 findings are descriptive and do not establish predictive effects.

## Standing constraints

- Approval-gated workflow: design → user approval → implementation → user-run evidence → analysis → agreed checks → code/results → stage decision.
- Distinguish descriptive structure, association, predictive generalization, causal claims, and economic utility.
- Preserve PIT membership, instrument identity, temporal availability, missingness, and provenance.
- No lookahead, leakage, survivorship/selection bias, random temporal shuffling, or uncorrected multiple-testing fishing.
- No hypothesis is accepted solely on historical profitability or statistical significance.
- Risk Control and Direct Monetization must not be conflated.
- No BUY/SELL, trading strategy, portfolio allocation, or live execution is produced by the Research Agent.
- Never claim local execution based on GitHub inspection.
- Keep raw datasets, SQLite, Parquet, and bulky intermediate outputs out of GitHub.
