# DM-001 — Falsification Design 01

**Status:** implementation published; local execution pending  
**Approved scope:** F1, F2, F5  
**Conditional/deferred:** F3, F4  
**Purpose:** test applicability and inference sensitivity of the first DM-001 result. No strategy, model, or economic backtest.

## 1. F1 — informative future-outcome attrition

### Question
Does the availability of the full future return horizon differ by past-signal strength, PIT period, or membership state?

### Population and construction
- Reuse the primary DM-001 formation dates, PIT membership, adjusted-close source, board preference, exclusions, suspension interval, and adjacent-session return rule.
- For every signal-valid PIT constituent and each of the 12 predeclared formation/horizon combinations, assign signal quintile and signal decile before checking future outcome availability.
- A future outcome is observed only when all H adjacent future returns are valid. No imputation, zero substitution, or delisting-return fabrication.
- Record the count of future sessions with no selected source row separately from sessions with a selected row but invalid/non-positive adjusted Close.
- Record whether PIT membership is present at the horizon-end date, only where a membership snapshot exists. This is a descriptive state, not a causal explanation for missing prices.

### Outputs
- Coverage and denominators by formation window, horizon, broad period, signal quintile, and signal decile.
- Missing source-row and invalid-close counts by signal quintile.
- Cross-tabulation of outcome availability and PIT membership at horizon end.
- Security/date-level machine panel in Parquet.

### Interpretation
Materially lower coverage in Q1 can bias complete-case Q5−Q1 upward. Similar coverage reduces this specific concern but does not prove missing-at-random outcomes. Missing terminal/delisting returns remain unresolved if no reliable source exists.

F1 is descriptive; no significance test is added.

## 2. F2 — dependence on PIT TOP50 selection

### Question
Is the signal association concentrated in the lower trailing-VALUE portion of the PIT TOP50 cohort?

### Strata
Within each formation date, rank eligible PIT constituents by trailing value_60d, descending, with SECID as deterministic tie-breaker:
- top_10: PIT VALUE ranks 1–10;
- 11_25: ranks 11–25;
- 26_50: ranks 26–50.

These are liquidity/selection strata, not industry or market-cap classifications. No manual ticker labeling or current-day classification is used.

### Metrics
For each of 12 formation/horizon combinations and each PIT rank band:
- Daily Spearman association between the original cumulative-return signal and future relative return.
- Daily OLS slope of future relative return on the signal's within-cohort percentile rank, expressed per full percentile range.
- A date contributes only with at least six matched outcomes and at least three distinct signal values.
- Preserve dates with insufficient observations as missing; do not compress the calendar series.
- Summarize with HAC lag max(L,H)-1.

One secondary family contains 72 tests (12 combinations × 3 strata × 2 metrics); apply BH FDR 5% jointly across all 72.

### Interpretation
A result concentrated in 26_50 narrows applicability to the lower trailing-VALUE segment of PIT TOP50. It does not show that the effect generalizes outside TOP50. Early periods with smaller cohorts and unequal stratum sizes must be reported with sample counts and coverage.

## 3. F5 — inference sensitivity

### Question
Does the statistical conclusion depend materially on the original HAC bandwidth or bootstrap block length?

### Input
Use the primary run's data/interim/dm001/daily_statistics.csv. Do not recompute or alter the primary daily Rank IC and Q5−Q1 series.

### Predeclared variants
For each of the 24 primary metric series:
- HAC bandwidth: 1.0×, 1.5×, and 2.0× the original max(L,H)-1 lag, rounded upward.
- Circular moving-block bootstrap length: 1.0×, 1.5×, and 2.0× the original max(L,H) block length, rounded upward.
- Default 2,000 bootstrap repetitions, fixed seed.
- Retain the original calendar-date rows and NaNs; never compress missing dates.
- Recalculate BH q-values across the same 24 primary tests separately for each HAC bandwidth. Bootstrap intervals are reported as sensitivity intervals, not a new p-value family.

### Interpretation
Report whether signs, uncertainty intervals, and adjusted inference are stable across the declared variants. Do not select the bandwidth/block length that produces the most favorable result.

## 4. Deferred checks

- **F3 — sector/size/common-factor explanations:** deferred. No reliable historical PIT sector or point-in-time capitalization source is currently specified. Manual classification of hundreds of historical tickers is explicitly excluded. Revisit only if a suitable source becomes available or F1/F2/F5 leaves a material unresolved question.
- **F4 — temporal concentration:** deferred. Three broad periods have already been compared and the declining magnitude recorded. Rolling estimates are not mandatory now; revisit only if F1/F2/F5 indicates a specific temporal question that could change the applicability conclusion.

## 5. Implementation architecture

Entry point:
scripts/experiments/dm001/falsifications/run_falsifications.py

Modules:
- common.py: shared PIT/source loading and calendar-safe calculations.
- f1_future_attrition.py: F1 instrument/date outcome-availability panel and aggregates.
- f2_pit_selection.py: F2 stratified association estimates.
- f5_inference_sensitivity.py: F5 HAC/bootstrap sensitivity.

Detailed machine outputs belong in data/interim/dm001/falsifications/. Human-readable interpretation belongs in docs/research/hypothesis_research/results/dm001/falsifications/.

Run from repository root:

    python scripts/experiments/dm001/falsifications/run_falsifications.py

The runner requires the primary DM-001 run's daily_statistics.csv for F5. It reads source SQLite in read-only mode. Publishing code does not mean the analysis has executed.
