# H4-A2 — CNY/RUB signed-return Ljung–Box diagnostic

**Status:** approved diagnostic; implementation committed; local execution pending.

## Question
Does the CNY/RUB daily log-return series show joint linear serial dependence at short and medium lags?

This is a diagnostic gate only. It does not test predictive value, estimate a tradable feature, or reopen H4-A.

## Input and scope
- Read only `CNYRUB_TOM` from `data/gm_dataset/global_macro_processed.sqlite`.
- Reuse the processed observations and continuity-segment labels. Do not rebuild or rerun EDA.
- Use signed daily log returns only. Absolute/squared returns are excluded because volatility clustering is a different hypothesis.
- Preserve continuity breaks. The test is computed within each uninterrupted segment; segment Ljung–Box statistics are summed and compared with a chi-square reference using the sum of segment degrees of freedom. This is an explicitly documented segmented-series approximation, not a claim that the concatenated observations form one uninterrupted series.

## Tests
- Fixed lag family: Q(5), Q(10), Q(20).
- Two-sided omnibus Ljung–Box tests.
- Holm correction across the three full-sample tests.
- Q(20) is the broadest lag test; Q(5)/Q(10) help localize dependence. No lag search.
- Annual Q(20) estimates/p-values and sample sizes are descriptive stability diagnostics only; they do not form another confirmatory family.

## Interpretation gate
- A statistically significant full-sample result indicates evidence against the joint zero-autocorrelation null at the tested lags. It does not establish a useful predictor or stable sign.
- If the full-sample family does not survive Holm correction, stop this simple signed-return autocorrelation branch; do not move to OOS prediction metrics.
- If it survives, separately freeze a predictive design using only pre-decision rolling ACF features, then evaluate OOS prediction error, p-value and IC. No predictive test is part of this diagnostic.

## Runtime
Run:
```powershell
python -m unittest scripts.global_macro_research.tests.test_h4_autocorrelation_ljung_box -v
python -m scripts.global_macro_research.h4_autocorrelation_ljung_box
```

The script writes a compact Markdown report and small machine-readable summary files locally. No raw daily series or large CSV is required for review.
