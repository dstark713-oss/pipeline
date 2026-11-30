# Next Steps and Open Research

Last updated: 2026-11-30

## Current stage: STAGE 06 — Research Design & Method Selection

**Current focus:** DM-001 — relative-return persistence across MOEX PIT TOP50 instruments.

- Research design approved by the user: `docs/research/hypothesis_research/designs/DM001_RESEARCH_DESIGN_01.md`.
- Implementation published: `scripts/experiments/dm001/01_relative_return_persistence.py`.
- Run instructions: `scripts/experiments/dm001/README.md`.
- Local execution and empirical results are pending. Do not claim the experiment has run.
- User runs the script locally and publishes the compact result files under `docs/research/hypothesis_research/results/dm001/`.
- Research Agent then reviews sample coverage, all 12 combinations, Rank IC, quintile profile, min-20 sensitivity, temporal subperiods, Pearson diagnostics, and staged control regressions.
- Do not change DM-001 status to supported/rejected before reviewing actual outputs. Statistical evidence is not economic validation or model approval.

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

## After DM-001 review

1. Record the evidence and limitations in the DM-001 passport and research journal.
2. Decide whether the result is supportive, opposite-direction, negative, or inconclusive under the predeclared criteria.
3. Preserve the Stage 05 priority order unless evidence provides a documented reason to revise it.
4. Proceed to the next approved hypothesis design or the next master-specification stage only after an explicit scope decision.

## Closed stage

EDA2 blocks 1–7 are complete and interpreted. Consolidated report:
`docs/research/eda2/results/compilation/EDA2_RESULTS_COMPILATION.md`

Do not reopen EDA2 blocks without explicit request or concrete material error. EDA2 findings are descriptive and do not establish predictive effects.

## Standing constraints

- Approval-gated workflow: design → user approval → implementation → user-run evidence → analysis → agreed checks → stage decision.
- Distinguish descriptive structure, association, predictive generalization, causal claims, and economic utility.
- Preserve PIT membership, instrument identity, temporal availability, missingness, and provenance.
- No lookahead, leakage, survivorship/selection bias, random temporal shuffling, or uncorrected multiple-testing fishing.
- No hypothesis is accepted solely on historical profitability or statistical significance.
- Risk Control and Direct Monetization must not be conflated.
- No BUY/SELL, trading strategy, portfolio allocation, or live execution is produced by the Research Agent.
- Never claim local execution based on GitHub inspection.
- Keep raw datasets, SQLite, Parquet, and bulky intermediate outputs out of GitHub.
