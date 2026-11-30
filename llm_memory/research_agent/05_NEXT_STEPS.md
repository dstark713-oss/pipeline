# Next Steps and Open Research

Last updated: 2026-12-01

## Current stage: STAGE 06 — DM-001 applicability and falsification

**Current focus:** run and interpret the three approved checks F1, F2, and F5. F3 and F4 are conditional/deferred, not required for this pass.

- Initial design: `docs/research/hypothesis_research/designs/DM001_RESEARCH_DESIGN_01.md`.
- Falsification design: `docs/research/hypothesis_research/designs/DM001_FALSIFICATION_DESIGN_01.md`.
- Primary implementation: `scripts/experiments/dm001/01_relative_return_persistence.py`.
- Falsification runner: `scripts/experiments/dm001/falsifications/run_falsifications.py`.
- Modular checks: F1 future-outcome attrition; F2 PIT trailing-VALUE rank strata; F5 HAC/bootstrap inference sensitivity.
- Human-readable result destination: `docs/research/hypothesis_research/results/dm001/falsifications/DM001_FALSIFICATION_REPORT.md`.
- Machine outputs: local `data/interim/dm001/falsifications/`, not committed to GitHub.
- DM-001 remains `in_research`: first-run statistical association is concentrated in 240-session formation; no OOS prediction or economic validation.
- Do not start DM-002 or another hypothesis until F1/F2/F5 are run and reviewed.

### Explicit exclusions for this pass

- F3 sector/size/common-factor work is deferred. No manual classification of historical tickers; only revisit if a reliable historical PIT data source becomes available or current results leave a material question.
- F4 rolling temporal analysis is deferred. Broad-period comparison is already recorded; revisit only if current falsifications create a concrete temporal question.
- F6 is not part of the current pass.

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
