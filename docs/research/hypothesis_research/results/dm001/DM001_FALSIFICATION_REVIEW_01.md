# DM-001 — Falsification and applicability review 01

**Review date:** 2026-12-01  
**Evidence source:** user-run outputs published on `main` in commit `c7939c73927591a7184b9ced2b0a3310daf80a67`  
**Code reviewed:** `scripts/experiments/dm001/01_relative_return_persistence.py`  
**Status:** statistical association observed; applicability and robustness remain under investigation

## 1. Executive conclusion

The first DM-001 run provides evidence of positive cross-sectional relative-return persistence in the PIT TOP50 sample, but it does not establish a general-purpose alpha source, out-of-sample predictive capability, or economic value.

The predeclared full-sample gate requires both daily Spearman Rank IC and the Q5–Q1 future relative-return spread to be positive with BH-adjusted q < 0.05 in the combined 24-test primary family. Seven of twelve formation/horizon combinations pass that gate:

- 20/20;
- 120/5, 120/20, 120/60;
- 240/5, 240/20, 240/60.

The 20/5, 20/60, all three 60-session formation combinations, and therefore the short/intermediate-window concept as a general rule, do not pass the full-sample gate.

The evidence is concentrated in long formation windows. The 240-session signal passes the full-sample gate and has positive period estimates in all three reported eras. The effect size nevertheless declines across eras. The 120-session results weaken materially in 2020–2026. This is a bounded empirical pattern, not evidence that every recent-return signal works.

## 2. Main quantitative findings

### Full sample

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

Q5–Q1 values are average cross-sectional future relative-return spreads over the stated horizon, not compounded portfolio returns, annualized returns, or net trading returns.

### Temporal behavior

- 240-session formation has positive Rank IC and positive Q5–Q1 means in 2005–2012, 2013–2019, and 2020–2026 for all three horizons. These period summaries are diagnostic and their p-values are not a separate multiplicity-controlled confirmation family.
- For 240/60, the period Q5–Q1 mean declines from about 8.20% in 2005–2012 to 5.32% in 2013–2019 and 4.05% in 2020–2026.
- The 120-session combinations have positive full-sample results, but none of their Q5–Q1 period means is statistically significant in 2020–2026 at an unadjusted 5% threshold.
- The 60-session formation results are weak or unsupported across the reported periods.
- The 20-session formation window is mixed: the 20/20 spread is positive in the middle period, while 20/60 has no reliable full-sample support and the recent 20/60 estimate is close to zero.

This is evidence of horizon/window dependence and changing magnitude. It is not a clean, stable response surface.

### Cohort-size sensitivity

The predeclared min-20 sensitivity changes the result for 20/5: both metrics pass its separate BH family, whereas the full-sample Q5–Q1 test does not. This means the 20/5 result is sensitive to dates with smaller PIT cohorts. It does not justify replacing the primary result with the more favorable sensitivity. The 60-session formation family remains unsupported; the 120- and 240-session families remain positive.

### Factor controls

The daily cross-sectional regressions retain positive signal coefficients after controlling for the available 60-session beta proxy, 60-session realized volatility, and log trailing VALUE. All twelve coefficient-series means have positive estimates and q < 0.05 in the separate 12-test control family.

This is encouraging but not decisive. These controls do not include historical PIT sector classification or point-in-time market capitalization. Trailing VALUE is only one liquidity/size-related proxy. The controlled regression is a robustness check, not proof that the signal is independent of all known risk and composition effects.

### Quintile shape

The 240-session quintile profiles are broadly ordered: average future relative returns increase from Q1 to Q5 across the three horizons. For shorter formation windows, the top quintile is often not clearly separated from Q4, and profiles are less consistently monotonic. This supports the conclusion that the effect is stronger for the long formation window, rather than a universal linear ranking effect.

## 3. What the current run does and does not establish

Established within this run:
- The code was run by the user and compact result CSVs were pushed to GitHub.
- The full-sample 24-test family contains seven combinations passing the predeclared joint Rank IC / Q5–Q1 gate.
- The strongest and most temporally consistent region is formation window 240, horizons 5/20/60.
- The signal coefficient remains positive in the implemented beta/volatility/VALUE controls.
- Mean future-outcome coverage is approximately 92.8%–99.5%, depending on the combination.

Not established:
- Independent out-of-sample or walk-forward predictive generalization.
- Independence from sector, capitalization, delisting, and other unobserved selection effects.
- Randomness of missing future outcomes.
- A causal mechanism.
- Net profitability, investability, capacity, or positive economic value after costs.
- Generalization beyond the PIT TOP50 universe selected using trailing VALUE.
- A universal momentum effect across formation windows and market regimes.

The repository does not contain the machine run metadata or raw daily intermediate outputs from the local run. The review therefore relies on the committed compact summaries and inspected code; the exact local database snapshot and runtime provenance cannot be independently reconstructed from the committed documentation alone.

## 4. Falsification questions, not a kill-at-all-costs exercise

The next stage must distinguish genuine conditional information from plausible alternative explanations. A test may narrow applicability rather than reject the entire concept.

### F1. Informative future-price attrition — highest priority

The current Rank IC uses only instruments with observed future outcomes. Quintile means also use only observed outcomes within each assigned group. Overall coverage is high, but aggregate coverage cannot show whether missing outcomes are concentrated in Q1, Q5, specific periods, or specific instruments.

Required diagnostics:
- Future-outcome availability by signal quintile, formation window, horizon, and period.
- Entry/exit/missingness rates by quintile and signal rank.
- Persistence of missingness and whether missingness follows membership exit or disappearance from the price source.
- Compare complete-case estimates with transparent bounds/sensitivity analyses. Do not silently impute delisting returns or treat missing as zero.
- If historical delisting/terminal returns are unavailable, explicitly quantify the unresolved bias rather than claiming it is solved.

Interpretation: materially higher missingness among Q1 could bias the observed Q5–Q1 spread upward. Similar coverage across groups would reduce, but not eliminate, this concern.

### F2. Dependence on the PIT TOP50 selection mechanism

TOP50 membership is linked to trailing VALUE. The current result is conditional on that selected universe.

Required diagnostics:
- Report results by PIT membership rank bands or trailing VALUE strata, without changing the primary universe.
- Check whether the effect is concentrated in the least liquid or smallest-value part of the cohort.
- Keep conclusions limited to PIT TOP50 unless a separately approved broader-universe design is run.

### F3. Risk and common-factor explanations

Current controls cover a beta proxy, realized volatility, and trailing VALUE, but not all plausible exposures.

Required next extension, only where reliable historical data exist:
- Historical PIT sector-neutral signal and outcome comparisons.
- Additional market/common-factor exposure controls.
- Point-in-time capitalization or a defensible size proxy.
- Compare signal coefficients and coverage before and after each control, with declared multiplicity.

Do not fabricate historical sectors or capitalization from present-day classifications.

### F4. Temporal concentration and changing effect size

The 240-session signal remains positive across all three broad periods, but the spread magnitude declines. The period boundaries are coarse and period tests are not multiplicity-corrected.

Required diagnostics:
- Rolling estimates with a fixed, predeclared window and uncertainty bands.
- No searching over break dates to find the most favorable result.
- Distinguish gradual decay from abrupt regime dependence.
- Preserve the 2020–2026 period as a partial and heterogeneous interval.

### F5. Inference sensitivity

The current analysis uses HAC lag max(L,H)-1 and circular block bootstrap with block length max(L,H), 500 repetitions.

Required sensitivity:
- Report the stability of inference under a small, predeclared set of longer dependence bandwidths/block lengths.
- Increase bootstrap repetitions for final reported intervals.
- Verify missing-date handling and effective sample sizes.
- Do not choose the bandwidth that produces the smallest p-value.

### F6. Signal definition and rank robustness

The main signal is cumulative log return relative to the PIT cohort median. Rank IC and quintile spreads agree most clearly at L=240.

Potential follow-up:
- Compare the primary cumulative-return score with its cross-sectional percentile representation; this should preserve ordering except for ties.
- Test mean-centering versus median-centering only as a predeclared sensitivity, not a new search across many transformations.
- Report whether a few extreme instruments or dates dominate the spread using robust descriptive summaries.
- Do not introduce new windows or thresholds after seeing the current winner.

## 5. Decision boundary

Current classification: **in research; preliminary statistical support is concentrated in the 240-session formation window**.

DM-001 must not be described as:
- a validated alpha factor;
- the main alpha candidate;
- an out-of-sample predictor;
- an economically profitable strategy.

It may be described as:
- a statistically supported in-sample cross-sectional association in the specified PIT TOP50 sample, strongest for 240-session relative performance;
- a candidate information primitive whose applicability is not yet established.

Do not proceed to the next hypothesis until the agreed DM-001 applicability checks are reviewed. The purpose is to map where the effect holds, weakens, or becomes unidentifiable, not to manufacture a rejection.

## 6. Canonical result files

- `full_sample_summary.csv`
- `period_summary.csv`
- `min20_sensitivity_summary.csv`
- `controlled_regression_summary.csv`
- `coverage_summary.csv`
- `quintile_summary.csv`
- `quintile_monotonicity_summary.csv`
- `pearson_diagnostic_summary.csv`

