# Next Steps and Open Research

Last updated: 2026-12-01

## Current stage: STAGE 06 — RC-001 research design

**Current focus:** move to RC-001, volatility-state forecasting for exposure adaptation. DM-001 is paused by user decision after its first statistical run and one limited F1/F2/F5 applicability pass. Do not continue investigating DM-001 for now.

### Immediate next work
1. Review the RC-001 passport and EDA2 evidence already recorded.
2. Formulate the forecasting estimand and baselines before selecting a model: future realized-volatility definition, horizons (5/20/60 sessions), information timestamp, PIT eligibility, minimum observations, missingness, aggregation, and uncertainty.
3. Distinguish instrument-specific volatility forecasting from market-wide risk-state forecasting. Decide whether both belong in the first design or whether the first pass should be narrower.
4. Define meaningful forecast baselines and evaluation metrics. Forecast accuracy/calibration is the first gate; any exposure adaptation and economic-value simulation is a later, separately approved gate.
5. Publish the RC-001 research design and obtain explicit user approval before coding or running anything.

No code or experiment is currently authorized for RC-001. Do not begin implementation until the design is approved.

## Next after RC-001
DM-002 — trading activity and future relative returns. This is the next hypothesis in the first-priority sequence after RC-001. Do not start it in parallel; first complete the RC-001 design, execution, evidence review, and stage decision.

## DM-001 parked state
- Primary statistical result: 7/12 predeclared combinations passed the joint full-sample gate; evidence concentrated in the 240-session formation window.
- F1 report: Q1/Q5 outcome coverage differences are modest; strongest 240/60 gap is -0.617 percentage points (Q5 minus Q1).
- F2 report: only 240/60 is summarized. Association is positive and BH-significant in trailing-VALUE ranks 1–10 and 11–25; weaker and non-significant in ranks 26–50.
- F5 report: 16/24 tests are significant at each of three HAC bandwidths, but equal counts do not establish stable test identities; detailed HAC/bootstrap tables are not in GitHub.
- Human-readable report is committed. Machine outputs under local `data/interim/dm001/falsifications/` are not in the GitHub tree.
- User has instructed to stop further DM-001 checks. F3/F4 remain deferred; no more F1/F2/F5 work is planned. DM-001 is paused, not validated or rejected.

## Approved hypothesis pool

Risk Control:
- RC-001 — volatility-state forecasting.
- RC-002 — changing asset dependence and systemic risk.
- RC-003 — activity as a possible risk warning.

Direct Monetization:
- DM-001 — relative-return persistence (paused).
- DM-002 — activity and future relative returns.
- DM-003 — heterogeneity and asset-selection opportunity.
- DM-004 — compensation for bearing risk.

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
- For RC-001, do not jump directly to an exposure rule or portfolio simulation. Establish whether volatility forecasts add information over simple baselines first.


## RC-001 Part 1 — implemented (2026-12-01)

User approved the narrow statistical-regularity test. Design and code are published. Run:
```bash
python scripts/experiments/rc001/01_volatility_persistence.py
```
Review `docs/research/hypothesis_research/results/rc001/RC001_PART1_REPORT.md`, `primary_summary.csv`, `period_summary.csv`, and `quintile_summary.csv`. Machine output in `data/interim/rc001_part1/`. Initial user-run output revealed a calendar-compression issue in inference. The script is corrected: HAC and circular bootstrap now preserve daily IC calendar positions and missing-date gaps. Re-run the same script and review regenerated inferential results before the RC-001 Part 1 stage decision. Do not proceed to the drawdown/exposure question until corrected results are reviewed.
