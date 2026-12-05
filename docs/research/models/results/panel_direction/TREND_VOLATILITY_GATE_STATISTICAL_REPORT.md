# Trend × Volatility Gate — Statistical Test Report

## Scope

This is a historical conditional-return inference test, not a portfolio simulation, exposure rule, or trading recommendation.
Signal: Risk-on when the trailing 20-session compounded PIT panel return is positive and the current V20/V60 ratio is no higher than its prior-756-session 80th percentile; Risk-off otherwise when the signal is available.
Outcome: H=20 forward equal-weight adjusted-price return of the fixed formation-date PIT TOP50 cohort, with the established >=80% endpoint price-coverage rule.
The trailing signal uses the daily reconstituted PIT panel return series; the forward outcome uses the fixed formation-date cohort. These are deliberately distinct objects.
Adjusted-price outcomes are not guaranteed total returns; dividend completeness is not guaranteed.
The same broad historical market dataset has been examined in earlier research. This is not an untouched independent confirmation sample.

## Frozen specification

- Trend window: 20 sessions; minimum valid panel returns: 16.
- Volatility threshold: prior 756 sessions, quantile 80%; current date excluded.
- Primary horizon: H=20; HAC lag: 59.
- Circular moving-block bootstrap: 1000 replicates; blocks 60, 120, 240.
- Valid state/outcome observations: 2,126; signal-available dates: 2,154.

## Primary test

| Metric | Result |
|---|---:|
| Risk-on observations | 1,007 |
| Risk-off observations | 1,119 |
| Mean difference, Risk-on minus Risk-off | 0.00616950 |
| HAC standard error | 0.00753641 |
| HAC 95% CI | [-0.00860159, 0.02094060] |
| One-sided HAC p-value | 0.20649981 |
| Minimum state sample-size gate | True |

## Moving-block bootstrap

| Block length | Valid replicates | 95% CI | Positive share |
|---:|---:|---:|---:|
| 60 | 1000/1000 | [-0.00848936, 0.02144031] | 0.759 |
| 120 | 1000/1000 | [-0.00875802, 0.02248317] | 0.756 |
| 240 | 1000/1000 | [-0.00799421, 0.02087086] | 0.772 |

## Chronological stability

| Period | Start | End | Risk-on N | Risk-off N | Difference | Estimable |
|---:|---|---|---:|---:|---:|:---:|
| 1 | 2004-01-05 | 2009-10-14 | 0 | 0 | nan | False |
| 2 | 2009-10-15 | 2015-07-15 | 34 | 19 | -0.00627262 | False |
| 3 | 2015-07-16 | 2021-03-25 | 724 | 712 | -0.00102227 | True |
| 4 | 2021-03-26 | 2026-12-03 | 249 | 388 | 0.01493556 | True |

### Leave-one-period-out

| Excluded period | Risk-on N | Risk-off N | Difference |
|---:|---:|---:|---:|
| 1 | 1007 | 1119 | 0.00616950 |
| 2 | 973 | 1100 | 0.00652234 |
| 3 | 283 | 407 | 0.01443372 |
| 4 | 758 | 731 | -0.00140664 |

## State diagnostics (descriptive only)

| State | N | Sample share | Mean | Median | Q10 | Q90 | Mean negative return | Mean endpoint coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| risk_on | 1007 | 0.474 | 0.006214 | 0.007391 | -0.044237 | 0.055249 | -0.029835 | 0.991 |
| risk_off | 1119 | 0.526 | 0.000044 | 0.004585 | -0.073073 | 0.065184 | -0.049698 | 0.992 |

## State episode diagnostics

| State | Episodes | Mean length | Median length | Maximum length |
|---|---:|---:|---:|---:|
| risk_on | 91 | 11.2 | 5.0 | 71 |
| risk_off | 92 | 12.4 | 6.5 | 103 |

## Predeclared gate

**Result: FAIL**

Pass requires positive overall difference, positive HAC 95% lower bound, one-sided HAC p < 0.05, positive bootstrap lower bounds at all block lengths, at least three positive and all four estimable chronological periods, all positive leave-one-period-out differences, and at least 100 observations per state.

A pass is historical statistical evidence only. It does not establish investable net alpha, causality, an independently replicated result, or a validated exposure policy. A separate full-pipeline economic design is required before any trading interpretation.

No HMM/PCA or alternative thresholds were tested. A failed gate closes this hypothesis; it does not authorize post-hoc replacement searches.
