# DM-001 — Relative-return persistence

**Status:** preliminary in-sample statistical support; applicability review pending  
**Run provenance:** user-run locally; compact summaries pushed to GitHub in commit `c7939c73927591a7184b9ced2b0a3310daf80a67`. The Research Agent inspected the code and committed outputs; it did not independently rerun the local database.

## Research design

- PIT TOP50 membership at formation date.
- Past cumulative log return relative to same-date PIT cohort median.
- Future cumulative log return over 5/20/60 sessions, relative to available future outcomes in the same initial cohort.
- Formation windows 20/60/120/240.
- Primary metrics: daily Spearman Rank IC and Q5–Q1 future relative-return spread.
- BH FDR 5% across one combined 24-test primary family.
- HAC/Newey–West lag max(L,H)-1 and circular block bootstrap.
- Secondary min-20 sensitivity and controlled regressions are separate test families.

Full design: `../../designs/DM001_RESEARCH_DESIGN_01.md`.

## Main result

The predeclared joint full-sample gate requires both metrics to be positive and each BH q-value below 0.05. Seven of twelve combinations pass:

| Formation / horizon | Mean Rank IC | Rank IC q | Mean Q5–Q1 | Q5–Q1 q | Gate |
|---|---:|---:|---:|---:|---|
| 20 / 5 | 0.0232 | 0.0092 | 0.206% | 0.0848 | Fail |
| 20 / 20 | 0.0314 | 0.0093 | 0.901% | 0.0101 | Pass |
| 20 / 60 | 0.0236 | 0.1167 | 1.226% | 0.0987 | Fail |
| 60 / 5 | 0.0236 | 0.0093 | 0.088% | 0.4621 | Fail |
| 60 / 20 | 0.0254 | 0.1137 | 0.422% | 0.3651 | Fail |
| 60 / 60 | 0.0382 | 0.0987 | 2.064% | 0.0558 | Fail |
| 120 / 5 | 0.0282 | 0.0025 | 0.343% | 0.0092 | Pass |
| 120 / 20 | 0.0430 | 0.0101 | 1.290% | 0.0093 | Pass |
| 120 / 60 | 0.0746 | 0.0047 | 3.268% | 0.0093 | Pass |
| 240 / 5 | 0.0444 | 0.000013 | 0.464% | 0.000146 | Pass |
| 240 / 20 | 0.0713 | 0.000041 | 1.852% | 0.000146 | Pass |
| 240 / 60 | 0.1074 | 0.000146 | 5.297% | 0.000146 | Pass |

Q5–Q1 is an average cross-sectional future relative-return spread over the horizon, not a compounded or annualized portfolio return.

## Temporal and sensitivity findings

- The 240-session formation window is positive across all three diagnostic periods (2005–2012, 2013–2019, 2020–2026) and all three horizons. Its Q5–Q1 magnitude declines over time; for 240/60 it is approximately 8.20%, 5.32%, and 4.05%.
- The 120-session family is positive in the full sample but Q5–Q1 does not reach unadjusted 5% significance in 2020–2026.
- The 60-session family does not pass the joint full-sample gate.
- The 20-session family is mixed.
- Min-20 sensitivity makes 20/5 pass its separate family, unlike the primary full-sample result. This indicates sensitivity to smaller cohorts; it does not replace the primary result.
- Controlled signal coefficients remain positive and BH-significant in all twelve combinations after beta60 proxy, realized volatility60, and log trailing VALUE controls. Historical PIT sector and capitalization controls are unavailable.

## Coverage

Mean future-outcome coverage across combinations ranges from approximately 92.8% to 99.5%. Overall coverage does not reveal whether missing future observations are concentrated in low-signal or high-signal quintiles. That is a priority falsification question.

## Interpretation

The data support a limited in-sample statistical association, concentrated in long formation windows, especially 240 sessions. They do not support a universal relative-momentum rule. No independent OOS validation, causal mechanism, economic value, investability, or net profitability has been established.

## Falsification and applicability

See `DM001_FALSIFICATION_REVIEW_01.md`. The next review must address:
1. future-price attrition by signal quintile, horizon, and period, including unresolved delisting/terminal-return effects;
2. dependence on PIT TOP50 membership and trailing VALUE selection;
3. missing historical sector/capitalization and common-factor exposures;
4. temporal effect-size decay;
5. predeclared inference sensitivity.

Do not proceed to the next hypothesis until the applicability questions are reviewed and the next experiment scope is approved.

## Result files

- `full_sample_summary.csv`
- `period_summary.csv`
- `quintile_summary.csv`
- `quintile_monotonicity_summary.csv`
- `pearson_diagnostic_summary.csv`
- `min20_sensitivity_summary.csv`
- `controlled_regression_summary.csv`
- `coverage_summary.csv`
