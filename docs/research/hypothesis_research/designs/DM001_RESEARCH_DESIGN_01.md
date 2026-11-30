# DM-001 — Research Design 01
## Relative-return persistence across PIT TOP50 instruments

**Stage:** 06 — Research Design & Method Selection  
**Status:** approved by user; implementation published; local execution pending  
**Scope:** statistical hypothesis test only. No predictive ML model, trading signal, portfolio simulation, or economic backtest.

## 1. Research question

Does an instrument's relative performance over a past formation window contain statistical information about its relative return over a subsequent horizon, conditional on its point-in-time eligibility in MOEX TOP50?

The expected direction is positive persistence. Negative association is reported as evidence in the opposite direction, not reinterpreted as support.

## 2. Universe and point-in-time eligibility

- Universe: historical MOEX TOP50 membership.
- Eligibility at formation date t is taken exclusively from `top50_membership.parquet`.
- Future TOP50 membership is never used to determine eligibility, rank, quintile, or whether an instrument's later price history is loaded.
- The full adjusted daily-bar database is queried for the union of PIT constituents, including their observations after leaving TOP50.
- Price selection follows the dataset builder: TQBR preferred, EQBR fallback; a row with complete adjusted OHLC is preferred.
- The same excluded tickers and suspension interval as the dataset builder are applied.
- Returns use adjacent source-calendar sessions. Both endpoint adjusted closes must be valid and positive. No forward fill, gap bridging, or stitching.
- Missing future outcomes remain missing. Signal cohort size, matched outcome count, and coverage are reported.

The inference is conditional on the PIT TOP50 selection mechanism, which itself is based on trailing VALUE. It does not generalize automatically to all MOEX instruments.

## 3. Signal and target

For instrument i at formation date t and lookback L:

`R(i,t,L) = sum of L consecutive log returns ending at t`

`RR(i,t,L) = R(i,t,L) - median_j R(j,t,L)`

The signal is the instrument's rank within the signal-valid PIT cohort. Subtracting the cohort median defines relative performance; ranking makes the primary association measure invariant to a common cross-sectional shift.

Future outcome for horizon H:

`F(i,t,H) = sum of H consecutive log returns from t+1 through t+H`

`FR(i,t,H) = F(i,t,H) - median_j F(j,t,H)`

The future median is calculated among available outcomes from the same formation-date PIT cohort. Missing future outcomes are not silently imputed.

Formation windows: 20, 60, 120, 240 sessions.  
Future horizons: 5, 20, 60 sessions.  
All 12 combinations are tested; no combination is designated a winner after observing results.

## 4. Primary statistical tests

### 4.1 Daily Spearman Rank IC

For each date, calculate Spearman rank correlation between past relative-return score and future return across the matched PIT cohort.

Minimum cohort:
- At least 10 signal-valid instruments.
- At least 10 instruments with valid future outcomes.

For each of 12 combinations, summarize the daily IC time series: mean, median, standard deviation, positive-date share, number of valid dates, HAC standard error, test statistic, p-value, and 95% circular moving-block bootstrap confidence interval. Pearson correlation is retained as a descriptive linear-association diagnostic, not as an additional confirmatory test.

### 4.2 Daily quintile analysis

Assign Q1–Q5 using the full signal-valid PIT cohort before checking future outcome availability. Groups are near-equal in size; ties are broken deterministically by SECID.

Minimum cohort: 15 signal-valid instruments.

For each date and quintile, calculate the mean and median future relative return. Primary group contrast is Q5 minus Q1. Also report the daily rank correlation between quintile number (1–5) and the quintile mean as a descriptive monotonicity diagnostic. This diagnostic is not an additional confirmatory test. This is a cross-sectional statistical comparison, not a portfolio backtest.

### 4.3 Multiple testing

One predeclared primary family of 24 tests:
- 12 Rank IC tests.
- 12 Q5–Q1 spread tests.

Apply Benjamini–Hochberg across all 24 primary tests at FDR 5%. Report raw p-values and adjusted q-values. The min-20 sensitivity is a secondary robustness family and is corrected separately across its 24 tests. Controlled-regression coefficients form a separate 12-test robustness family.

### 4.4 Temporal dependence

Daily observations are serially dependent, especially for overlapping future horizons. Use Newey–West/HAC inference on the daily metric series with lag `max(L,H)-1`. Missing calendar dates remain missing and are not compressed.

Use a circular moving-block bootstrap over calendar dates for 95% percentile confidence intervals. The default is 500 repetitions with a fixed seed; the repetition count is configurable.

## 5. Predeclared sensitivity and temporal stability

- Repeat the primary summaries on dates with at least 20 signal-valid instruments and at least 20 valid future outcomes.
- Report three descriptive periods: 2005–2012, 2013–2019, and 2020–2026. The final period is incomplete.
- Period summaries are diagnostic; they are not used to select a winning window or horizon.

## 6. Staged control-factor analysis

After the base statistics are reviewed, interpret the separate Stage B output as a robustness check.

Available formation-date controls:
- 60-session beta to an equal-weight PIT TOP50 return proxy;
- 60-session realized volatility;
- log trailing 60-session VALUE from PIT membership.

For each date and combination, estimate a cross-sectional OLS regression of future relative return on the signal percentile and the controls. Summarize the daily signal coefficient using HAC with lag `max(L,H)-1`; apply Benjamini–Hochberg within the 12 controlled-coefficient tests.

The beta is a proxy-relative beta, not beta to an official market index. Historical PIT sector classifications and point-in-time market capitalization are not currently specified in the data contract and are excluded rather than approximated with modern classifications or unavailable data.

## 7. Interpretation gates

Possible conclusions:
- **Statistical evidence in the expected direction:** both the mean Rank IC and mean Q5–Q1 spread are positive, and each has an adjusted q-value below 0.05 in its predeclared test family. The controlled signal coefficient should remain positive; its uncertainty and q-value are reported as a robustness result, not silently folded into the primary family.
- **Evidence in the opposite direction:** statistically supported negative association.
- **No detected association:** no reproducible statistical evidence in the expected direction.
- **Inconclusive:** insufficient coverage, unstable estimates, or uncertainty too wide for a defensible conclusion.

A positive p-value result alone is not economic validation, model validation, or proof of alpha. The hypothesis passport remains under research until subsequent predictive and economic gates required by the master specification are completed.

## 8. Explicitly out of scope

- Logistic regression, tree models, boosting, or any other predictive ML model.
- Feature selection or hyperparameter optimization.
- BUY/SELL signals, target weights, portfolio construction, or rebalancing.
- Transaction costs, execution simulation, capacity, or economic backtesting.
- Selecting a preferred combination based on observed historical results.

## 9. Implementation and outputs

Code: `scripts/experiments/dm001/01_relative_return_persistence.py`

Machine outputs:
- `data/interim/dm001/daily_statistics.csv`
- `data/interim/dm001/daily_quintiles.csv`
- `data/interim/dm001/daily_controlled_regressions.csv`
- `data/interim/dm001/run_metadata.json`

Research outputs:
- `docs/research/hypothesis_research/results/dm001/DM001_RESEARCH_REPORT.md`
- `full_sample_summary.csv`
- `period_summary.csv`
- `min20_sensitivity_summary.csv`
- `quintile_summary.csv`
- `quintile_monotonicity_summary.csv`
- `pearson_diagnostic_summary.csv`
- `controlled_regression_summary.csv`
- `coverage_summary.csv`

Local execution and empirical results are pending. GitHub publication does not imply the experiment has run.
