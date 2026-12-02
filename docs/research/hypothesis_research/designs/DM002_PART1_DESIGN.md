# DM-002 — Part 1 Research Design
## Daily VALUE surprise and future relative returns

**Stage:** 06 — Research Design & Method Selection  
**Status:** approved by user; implementation published; local execution pending  
**Scope:** primary statistical test of the registered DM-002 hypothesis. No predictive ML model, portfolio simulation, trading signal, or economic backtest.

## 1. Research question

Does unusually high or low daily trading VALUE, measured relative to the instrument's own recent history, contain information about its subsequent cross-sectional relative return? More specifically, does that information remain after controlling for past relative returns, current realized volatility, and ordinary instrument liquidity?

The expected sign is deliberately two-sided. Unusual activity may accompany gradual information incorporation or temporary overextension/liquidation. No sign will be selected after observing results.

## 2. Universe, source data, and point-in-time rules

- Formation universe: MOEX TOP50 point-in-time membership from `data/processed/top50/top50_membership.parquet`.
- Membership at date t alone determines formation eligibility. Future membership is never used to determine the signal cohort.
- Daily source: `adjusted_daily_bars` in `data/processed/moex_daily_adjusted.sqlite`.
- Approved boards: TQBR and EQBR. Daily VALUE is additive across approved boards, following the TOP50 panel builder. Raw VOLUME is deferred to a later robustness part and is not loaded in Part 1. Adjusted close uses a single price row: prefer complete adjusted OHLC, then TQBR, then EQBR.
- Excluded tickers: GAZC, GAZS, GAZT. Excluded suspension interval: 2022-02-28 through 2022-03-23, consistent with the dataset builder.
- Source history begins 2004-01-01 to provide warm-up for the first 2005 signal dates.
- Full adjusted price history is loaded for the union of PIT constituents, including after a constituent exits TOP50. Future outcomes therefore do not stop merely because PIT membership ends.
- Returns use adjacent market-calendar observations only. Both endpoint adjusted closes must be valid and positive. No forward fill, gap bridging, or stitching.
- For activity, a missing source row after the instrument's first observed source date is treated as zero recorded activity, consistent with the TOP50 builder. Before the first source observation, activity is unknown. Since the primary transform is log(VALUE), zero and negative VALUE observations are not valid log observations and are excluded from the activity baseline and current signal.

The estimand is conditional on the PIT TOP50 selection process, which itself depends on trailing turnover. Results do not automatically generalize to all MOEX instruments.

## 3. Primary activity signal

Primary activity measure: daily monetary turnover VALUE, aggregated across TQBR/EQBR.

For instrument i at date t:
- Transform positive VALUE with the natural logarithm.
- Historical reference window: the 60 market sessions immediately preceding t; current date t is excluded.
- Calculate the rolling median and median absolute deviation (MAD) over valid positive historical log(VALUE) observations.
- Require at least 40 valid historical observations in the 60-session window.
- Robust scale: 1.4826 × MAD.
- Activity surprise: (log(VALUE_t) − trailing_median) / (1.4826 × trailing_MAD).
- If current VALUE is not positive, historical valid count is below 40, or MAD is zero/non-finite, the activity signal is unavailable. No fallback scale or imputation is introduced.

This is a standardized surprise relative to the instrument's own recent history. It is not a probability, forecast, or calibrated measure of order flow.

## 4. Outcomes and formation controls

Future horizon H: 5, 20, and 60 market sessions.

For each eligible instrument:
- Forward return is the sum of adjacent log returns from t+1 through t+H.
- Future relative return is that instrument's forward return minus the median forward return among instruments with valid outcomes in the same date-t signal cohort.
- Full H-session outcome coverage is required. Missing future outcomes remain missing.

Formation-date controls:
1. Past relative returns over 20, 60, 120, and 240 sessions. Each instrument's cumulative log return ending at t is demeaned by the cross-sectional median of the same PIT signal cohort on date t.
2. Current realized volatility: square root of the sum of squared adjacent log returns over the 60 sessions ending at t.
3. Ordinary liquidity: natural logarithm of mean daily VALUE over the 60 sessions immediately preceding t. The current date is excluded.

The controlled regression uses a common complete-case feature cohort for activity, all four past-relative-return controls, RV60, and trailing VALUE liquidity. Each predictor is standardized cross-sectionally (mean zero, unit standard deviation) within the date's regression cohort. The dependent variable is future relative return. An intercept is included.

## 5. Primary and supporting analyses

### 5.1 Primary incremental-information test

For each date and horizon, estimate a cross-sectional OLS regression:

`FutureRelativeReturn = intercept + beta_activity × ActivitySurprise + beta_20 × PastRR20 + beta_60 × PastRR60 + beta_120 × PastRR120 + beta_240 × PastRR240 + beta_RV × RV60 + beta_liquidity × LogMeanVALUE60 + error`

The primary estimand is the time-series mean of the daily activity coefficient. Test it two-sided using calendar-aware Newey–West/HAC inference with lag H−1 (4, 19, and 59 sessions). Missing calendar dates remain in the series and are never compressed. Require at least 20 complete cross-sectional observations and a full-rank regression design on a date. HAC p-values are reported only when the calendar series contains at least 30 valid daily estimates.

The primary multiple-testing family contains exactly three activity-coefficient tests, one for each horizon (5/20/60). Apply Benjamini–Hochberg at FDR 5%.

### 5.2 Supporting univariate association

For each date and horizon, calculate:
- Spearman Rank IC between ActivitySurprise and future relative return.
- Quintile profile formed from the full signal-valid cohort before checking future-outcome availability.
- Q5−Q1 difference in mean future relative return.

Minimum cross-section: 10 matched observations for Rank IC; 15 signal-valid observations for quintile formation. Calculate calendar-aware HAC p-values for the mean daily Rank IC and Q5−Q1 spread; apply BH separately within each three-horizon supporting family. These analyses describe the unconditional relationship and do not replace the primary conditional test.

### 5.3 Temporal diagnostics

Report descriptive means for 2005–2012, 2013–2019, and 2020–2026 (the final period is partial). Period results are diagnostics, not independent out-of-sample validation and not additional confirmatory tests.

## 6. Interpretation

- **Incremental activity information:** the primary conditional activity coefficient is statistically supported after the predeclared BH correction; report its sign, magnitude, uncertainty, sample coverage, and period behavior.
- **Unconditional association only:** Rank IC/quintile patterns exist, but the conditional coefficient does not remain supported. Activity may be redundant with the baseline controls.
- **No convincing relationship:** neither the primary conditional test nor supporting analyses show a stable association.
- **Inconclusive:** inadequate cohort/coverage, unstable estimates, or uncertainty too wide for a defensible conclusion.

A statistically significant association is not out-of-sample predictive validation, causal evidence, alpha, or proof of net economic value.

## 7. Explicitly deferred to a later robustness part

The following are not part of this Part 1 implementation:
- 120-session activity normalization.
- Raw VOLUME as a secondary activity diagnostic.
- Additional activity definitions, rolling activity persistence, or threshold searches.
- Portfolio simulation, transaction costs, execution, capacity, or allocation rules.

These are not to be added opportunistically after seeing Part 1 results. Any extension requires a separately recorded scope decision.

## 8. Explicitly out of scope

- Predictive ML, feature selection, hyperparameter tuning, or model fitting.
- Trading signals, BUY/SELL labels, portfolio construction, or rebalancing.
- Threshold optimization or selecting a preferred horizon after observing results.
- Causal claims or claims of economic profitability.

## 9. Implementation and outputs

Code package: `scripts/experiments/dm002/part1/`

Expected machine outputs:
- `data/interim/dm002_part1/daily_statistics.csv`
- `data/interim/dm002_part1/controlled_regressions.csv`
- `data/interim/dm002_part1/run_metadata.json`

Human-readable output:
- `docs/research/hypothesis_research/results/dm002/DM002_PART1_REPORT.md`
- `docs/research/hypothesis_research/results/dm002/summary.csv`
- `docs/research/hypothesis_research/results/dm002/period_summary.csv`

The user runs the experiment locally and pushes generated outputs. Publishing code does not mean the analysis has executed.
