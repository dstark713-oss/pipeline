# Claude C1 — daily cross-market association design

**Status:** approved design; implementation committed, local run pending.  
**Scope:** Stage 1, item 2. This is a narrow daily-data association study, not a full cross-market network, causal identification, or the Stage 2 economic-relations program.

## Research question

Do the latest available daily changes in selected external markets show a stable time-series association with subsequent returns of IMOEX or RGBI?

The study first observes the data relationship without fitting a predictive model or inventing a threshold rule. Ridge is a later Stage B question, not part of this experiment.

## Predefined pairs and features

| Target | External predictor | Predictor definition |
|---|---|---|
| IMOEX | S&P 500 | Latest available daily log return |
| IMOEX | VIX | Latest available daily log change in VIX |
| RGBI | CNY/RUB | Latest available daily log return |

Nasdaq 100 is excluded from the primary family. It may replace S&P 500 only in a separately declared robustness check, not be added to the base predictor set. Oil and Copper remain in the separately approved Stage 2/user H5 work; they are not added ad hoc to C1.

For decision date D, every feature must come from an observation dated strictly before D. Use the latest available observation for each predictor and retain its source date and calendar age. No intraday interpretation is permitted. No arbitrary stale-observation cutoff is introduced after seeing the results.

## Targets and horizons

For target instrument j and horizon H:

\[
Y_{j,t,H}=\sum_{k=1}^{H} r_{j,t+k}
\]

where returns are consecutive usable daily log returns after decision date D. H1 and H5 are primary; H20 is secondary. A target is invalid if its forward path crosses a continuity break or contains an invalid return.

Repeated decision dates that point to the same target close are deduplicated, retaining the first decision state after a new target close. The observation unit is a target-instrument time series, not a cross-sectional asset ranking.

## Stage A — association, no ML

Primary statistic: time-series Spearman rank correlation between each external predictor and the corresponding future cumulative target return.

Primary confirmatory family contains exactly six tests:

1. S&P 500 → IMOEX, H1
2. S&P 500 → IMOEX, H5
3. VIX → IMOEX, H1
4. VIX → IMOEX, H5
5. CNY/RUB → RGBI, H1
6. CNY/RUB → RGBI, H5

Report rho, sample size, dates, 95% percentile circular moving-block bootstrap interval, raw two-sided p-value from the centered bootstrap distribution (bootstrap rho minus observed rho, plus-one correction), and Holm-adjusted p-value. Use 9,999 bootstrap repetitions, 40 consecutive target observations per circular block, base seed 29; each test uses deterministic seed = base seed + horizon + predictor-ID length. The six-test family size remains six if a test is unavailable.

H20 is secondary and descriptive; it does not enter the six-test confirmatory family.

No direction is imposed in advance. Tests are two-sided. No thresholds, bins, cutoffs, or trading rules are optimized. Conditional-group tables may be added only as descriptive diagnostics and must not become a second unadjusted confirmatory family.

## Temporal stability

For each pair/horizon, report calendar-year association estimates where sample size permits, expanding-prefix estimates by year, and the latest rolling five-year estimate. These are stability diagnostics, not additional independent hypothesis tests. A full-sample correlation is descriptive evidence and must not be described as proof of out-of-sample predictive value.

## Inference and interpretation

Future H5/H20 labels overlap in time. They are retained for the association estimate; uncertainty is estimated by resampling contiguous 40-observation time blocks, not IID rows. The report must disclose the overlap and bootstrap resolution. No causal claim is allowed.

A Spearman result detects monotonic association only. A weak/zero Spearman estimate does not rule out non-monotonic dependence. Conversely, a nonzero association does not establish incremental value beyond the target's own history.

## Own-history diagnostics (non-confirmatory)

For context, calculate simple time-series Spearman ICs between the target instrument's own latest daily return and trailing cumulative returns over 5 and 20 observations, versus future H1/H5/H20 returns. These are descriptive diagnostics only: no p-value family, no model fit, no threshold selection, and no claim of incremental information. The implementation writes them separately to own_history_diagnostics.csv. They help distinguish an external association from ordinary own-series persistence but do not replace Stage B's matched OOS comparison.

## Stage B — separate later gate

Only after Stage A is reviewed may the project specify the Ridge comparison:
- own-history-only Ridge;
- extended Ridge with the predefined external predictors;
- simple zero and historical-mean baselines;
- chronological OOS evaluation, identical matched rows, and purging of training targets whose forward interval overlaps the test boundary.

Stage B is not authorized by a positive in-sample association alone. Its exact features, training protocol, metrics, and decision thresholds require a separate frozen design.

## Data feasibility boundary

Use the existing processed SQLite database and canonical decision panel. Load only the five relevant series (IMOEX, RGBI, S&P 500, VIX, CNY/RUB) for this hypothesis-specific check. Verify the processing version and decision-panel fingerprint using the existing loaders. Do not repeat the general dataset audit.

The single implementation entry point builds the targeted panel, checks strict-prior feature dates and target continuity, computes Stage A statistics, and writes compact outputs/report in one pass. No broad audit sprint and no model training are part of this run.


## Implementation entry point

- Script: `scripts/global_macro_research/c1_association.py`
- Pure-function tests: `scripts/global_macro_research/tests/test_c1_association.py`
- Run instructions: `scripts/global_macro_research/README.md`
- Default local output directory: `data/gm_dataset/c1_association/`
- Generated report: `docs/research/global_macro_trading/reports/stage1_c1_association_report.md`

The implementation is committed but not yet run against the user's local SQLite databases. A reduced-repetition smoke run is for plumbing only; preregistered inference requires the default 9,999 repetitions.
