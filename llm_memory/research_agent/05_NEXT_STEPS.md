# Next Steps and Open Research

Last updated: 2026-12-01

## Current stage: RC-001 Part 2.1 — user execution of missingness diagnostic

**Current focus:** Part 1 established a strong historical cross-sectional association between past and future realized-volatility ranks. The user approved a narrowly scoped Part 2 application diagnostic to test how portfolio-path outcomes vary as progressively larger portions of the highest-RV PIT TOP50 names are excluded.

### Immediate next work
1. Run the new diagnostic: `python -m scripts.experiments.rc001.part2.diagnose`.
2. Push the generated `RC001_PART2_DIAGNOSTIC_REPORT.md` and compact diagnostic CSVs for review.
3. Decide whether Part 2 return construction must be corrected to use full adjusted history. Do not interpret current incomplete paths as economic evidence.

### Previously planned Part 2 evidence review
1. Run the modular Part 2 experiment from the repository root:
   ```bash
   python -m scripts.experiments.rc001.part2.run
   ```
2. Review `docs/research/hypothesis_research/results/rc001/RC001_PART2_REPORT.md` and `portfolio_summary.csv`.
3. Check valid-day coverage first. If the daily path is incomplete, path-dependent metrics are intentionally withheld; investigate the missingness pattern before interpreting anything.
4. Compare the exclusion dose-response separately for cash and redistribution variants, against the horizon-matched unfiltered baseline.
5. Discuss whether a separate, predeclared robustness check is needed. Do not select or promote a threshold from this exploratory grid.

### Frozen Part 2 grid
- Past RV window: 60 sessions.
- Exclude highest-RV 20%, 40%, 60%, or 80%.
- Holding/rebalance horizons: 5, 20, 60 sessions.
- Baseline: equal-weight PIT TOP50.
- Capital treatment: excluded capital held in zero-yield cash, or redistributed among retained securities.
- Signal after close t; returns from t+1 through t+H; fixed weights inside each non-overlapping holding period.
- Gross diagnostic only: no cash yield, costs, or slippage. Turnover is measured, not charged.
- No stop losses, ML, parameter tuning, threshold optimization, or live allocation output.

Implementation is published under `scripts/experiments/rc001/part2/`; design is `docs/research/hypothesis_research/designs/RC001_PART2_DESIGN.md`. The agent has not executed the code against the user's local panel. Empirical results are pending user execution.

## RC-001 Part 1 — completed statistical association run

User-run corrected output is recorded in `docs/research/hypothesis_research/results/rc001/RC001_PART1_REPORT.md`. All nine formation/horizon combinations showed positive daily cross-sectional Rank IC, with bootstrap intervals above zero and extremely small HAC/BH p-values. The strongest mean IC was approximately 0.496 for L=60/H=60. Quintile summaries showed a pronounced ordering.

Interpretation boundary: this supports a historical cross-sectional relative-volatility persistence regularity. It is not evidence of within-instrument forecast deployment, causal risk reduction, or economic value. Period trends are diagnostics, not independent OOS tests.

## RC-001 forecasting track remains distinct

The Part 2 application experiment was explicitly approved as a bounded diagnostic. It does not replace the separate forecasting-validation requirement. Any future forecast model must still define the estimand, baselines, PIT information set, missingness, uncertainty, and temporal evaluation before implementation. Do not treat Part 2 portfolio metrics as forecast validation or use this exploratory grid to construct an allocation rule.

## Next after RC-001
DM-002 — trading activity and future relative returns. Do not start it before the RC-001 Part 2 evidence review and stage decision.

## DM-001 parked state
- Primary statistical result: 7/12 predeclared combinations passed the joint full-sample gate; evidence concentrated in the 240-session formation window.
- F1 report: Q1/Q5 outcome coverage differences are modest; strongest 240/60 gap is -0.617 percentage points (Q5 minus Q1).
- F2 report: only 240/60 is summarized. Association is positive and BH-significant in trailing-VALUE ranks 1–10 and 11–25; weaker and non-significant in ranks 26–50.
- F5 report: 16/24 tests are significant at each of three HAC bandwidths, but equal counts do not establish stable test identities; detailed HAC/bootstrap tables are not in GitHub.
- User instructed to stop further DM-001 checks. F3/F4 remain deferred. DM-001 is paused, not validated or rejected.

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
