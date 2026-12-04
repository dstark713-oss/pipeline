# Level 2 — Breadth × Dispersion Regime Significance

**Status:** corrected design, 2026-12-04. Replaces the earlier selector-comparison design, which did not answer the intended regime-validation question.

## 1. Research question

Do the four predeclared PIT TOP50 Breadth × Dispersion states have statistically distinguishable **subsequent broad cross-sectional market returns**?

This is a regime validation experiment. It does not compare Ridge, RS, ML models, selector lift, or portfolio P&L.

The outcome is the equal-weight mean simple forward return of the securities that belonged to PIT TOP50 on the formation date, measured over 5, 20 and 60 source-calendar sessions:

\[
R_{t,h}=Mean_{i\in PIT50_t}\left(\frac{P_{i,t+h}}{P_{i,t}}-1\right),\quad h\in\{5,20,60\}.
\]

The PIT cohort is frozen at formation date t. No future constituent membership is used. A date/horizon is retained only when at least 80% of that date's PIT constituents have valid start and end prices. The outcome is the equal-weight mean over those valid PIT constituents; coverage is reported. No missing return is imputed.

## 2. Frozen regime classifier

The regime describes the trailing cross-sectional state of the PIT panel. It is formed only from information available at or before formation date t.

### Breadth

For each date, calculate positive share minus negative share of adjacent-session adjusted returns among that date's PIT TOP50 constituents:

\[
BreadthRaw_t=PositiveShare_t-NegativeShare_t
\]

Smooth with a trailing 20-session arithmetic mean. Positive breadth means the smoothed value is strictly above zero; otherwise it is non-positive.

### Dispersion

For each date, calculate cross-sectional MAD around the daily median return:

\[
MAD_t=Median_i(|r_{i,t}-Median_j(r_{j,t})|)
\]

Smooth with a trailing 20-session median. The high/low threshold is the median of the previous 240 valid smoothed-dispersion observations, strictly excluding the current date. Above threshold is high dispersion; otherwise low.

The four states are positive/high, positive/low, non-positive/high, and non-positive/low. Warm-up dates have no state.

All returns use adjacent source-calendar sessions and the existing adjusted-price SQLite database in read-only mode. The PIT panel and database are not rebuilt or modified.

## 3. Primary inference

For each forward horizon (5, 20, 60 sessions), estimate the four regime-conditional mean forward returns using a saturated four-cell regression with date-ordered HAC/Newey–West covariance, Bartlett kernel and lag 299.

The primary null for each horizon is equality of all four regime means:

\[
H_0:\mu_{positive,high}=\mu_{positive,low}=\mu_{nonpositive,high}=\mu_{nonpositive,low}.
\]

Use a joint Wald test with 3 degrees of freedom. Apply Holm correction across the three horizon-level omnibus tests.

Also report:
- each regime's N, mean, median, HAC 95% confidence interval and p-value against zero;
- six pairwise regime-mean differences per horizon, with Holm correction within each horizon;
- per-date PIT coverage diagnostics.

The regime-mean tests against zero are secondary. The pairwise contrasts identify which regimes differ. Do not infer a between-regime difference by comparing separate p-values against zero.

The inference sample includes all dates with a warmed-up regime and a valid forward outcome. The final selector lockbox restriction is irrelevant here because no selector OOS result is used.

## 4. Sample and robustness rules

- Formation dates are unique.
- Regime features use only trailing/current information; the dispersion threshold uses only prior observations.
- Forward outcomes use the PIT cohort as it existed on the formation date.
- A date/horizon requires at least 80% valid constituent prices; lower-coverage observations are excluded for that horizon and counted in diagnostics.
- No inner-join with selector metrics, no Ridge/RS comparison, no imputation, no future constituents, no portfolio sizing.
- HAC lag is fixed at 299.
- The three horizon omnibus p-values are Holm-adjusted as one family; six pairwise contrasts are Holm-adjusted separately within each horizon.

## 5. Engineering

The existing Level 2 module and CLI are corrected in place. The Stage 4 daily selector metrics are no longer read.

Inputs:
- `data/processed/top50/top50_panel.parquet`
- existing adjusted-price SQLite database through the current read-only loader.

Outputs under `data/interim/stock_picking/regime/`:
- `level2_regime_daily.parquet`
- `level2_regime_forward.parquet`
- `level2_regime_estimates.parquet`
- `level2_regime_contrasts.parquet`
- `level2_regime_inference.json`

Human report:
- `docs/research/models/results/stock_picking/LEVEL2_REGIME_REVIEW.md`

Machine Parquets are local outputs and are not committed.

