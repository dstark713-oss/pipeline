# Research Journal — RS and Volatility Experiments

**Updated:** 2026-12-04  
**Purpose:** Preserve decisions, findings, and limitations from the completed RS and volatility-related research branches. This is a research record, not a claim that the tested approaches are production strategies.

## 1. RS 240/60 TOP10 — Layer 1 selector

**Status:** Frozen historical research benchmark. Not a mandatory production picker and not reopened for parameter search in the Level 1 ML experiment.

### Recorded result

- PIT TOP50, point-in-time selection.
- RS 240/60 TOP10.
- Estimated mean advantage over matched random selection: **+135.7 bp**.
- HAC, lag 299: **p = 0.000501**.
- Block bootstrap, block 300: **95% interval +53.4 to +207.4 bp**.

### Interpretation and limitations

The historical result supports retaining RS 240/60 as a benchmark. It does not establish a deployable alpha or guarantee future performance.

- The estimate weakened in the 2020–2026 subperiod.
- Name-concentration diagnostics were not fully closed.
- The adjusted-price series captures corporate price-scale adjustments but does not represent reinvested dividend total return.
- Transaction costs, slippage, capacity, and live execution were not established by this result.

### Decision

Keep the implementation and result frozen as a benchmark. In L1-01 compare ML selection against RS TOP10 on matched dates and conventions. Do not restart RS parameter mining.

## 2. RV60 sizing experiment — Layer 2

**Status:** Economically rejected as a sizing/portfolio-management rule. Preserve as a completed negative result.

### Experiment variants

- **A:** frozen equal-weight RS TOP10, 10% per security.
- **B:** RV60 cross-sectional quintile weights Q1–Q5 = 10/7.5/5/2.5/0%, with residual in zero-yield cash.
- **C:** 250 fixed-seed datewise permutations of B's weight multiset across the same ten names, preserving invested amount and cash.
- Rebalance: first valid RS TOP10, then every 60 source-calendar sessions. Weights drift between rebalances.
- RV ranks calculated from the full PIT TOP50; returns use strict adjacent adjusted-close observations.
- Marking carries the last close through pauses; the 60-source-session no-later-quote rule is an inferred zero-recovery proxy, not an official delisting feed.

### Portfolio results

| Metric | A: RS equal weight | B: RV60 sizing |
|---|---:|---:|
| CAGR | 3.7618% | 1.3921% |
| Annualized volatility | 27.4298% | 10.7042% |
| Maximum drawdown | -74.5632% | -46.5700% |
| Sharpe | 0.2749 | 0.1830 |
| Calmar | 0.05045 | 0.02989 |
| Ending wealth | 2.1599 | 1.3341 |
| Mean invested | 100% | 40.884% |
| Mean cash | 0% | 59.116% |

### Inference and randomized control

- B reduced annualized volatility by about 16.73 percentage points (about 60.9% relative); block-bootstrap intervals for the reduction were approximately -20.06 to -13.45 pp (block 60) and -20.66 to -13.15 pp (block 120).
- Maximum drawdown was about 27.99 pp shallower, but CAGR was lower by about 2.37 pp.
- The daily A-minus-B return difference was not statistically established: HAC p = 0.2013; block-bootstrap intervals included zero.
- Across 250 randomized controls, B's mean CAGR percentile was 50%; mean volatility percentile was 0% (lower than all randomized variants); maximum-drawdown percentile was 34.8%; Sharpe percentile was 52.8%.
- B-minus-mean-random daily return HAC p = 0.934.
- The 250 permutations are finite Monte Carlo diagnostics, not formal predeclared p-values.

### Decision

The apparent risk reduction is largely an exposure/cash effect and does not demonstrate improved capital efficiency. RV60 sizing did not establish a return or risk-adjusted advantage over the randomized controls. Do not use RV60 quintile weights or volatility-based sizing in the approved architecture.

## 3. Volatility-direction ML — Layer 3 experiment

**Status:** Rejected as an applied portfolio strategy; preserve implementation and outputs with explicit defects.

### Intended question

Test whether predicting the direction of a security's future RV60 could inform bounded position-weight changes.

### Reported outputs (not fully trustworthy)

- Logistic Brier: 0.2241 vs baseline 0.2509; reported skill about 0.0269.
- Gradient boosting Brier: 0.2215 vs baseline 0.2509; reported skill about 0.0295.
- Reported confidence intervals for skill were positive, but the inference implementation was defective.
- Pure RS: CAGR 3.76%, volatility 27.43%, MDD -74.56%, Sharpe 0.275.
- Logistic portfolio: CAGR 2.07%, volatility 12.07%, MDD -46.57%, Sharpe 0.231, mean exposure 45.8%.
- GB portfolio: CAGR 2.02%, volatility 12.15%, MDD -46.57%, Sharpe 0.226, mean exposure 45.5%.
- Across 250 random controls, mean CAGR was 2.31% (median 2.30%, p25 2.14%, p75 2.48%). Logistic CAGR percentile 19.6%; GB 10.4%. Sharpe percentiles were similarly weak.

### Implementation defects identified

1. Random control was not an exact matched shuffle of final weights across the same ten names; it shuffled decisions and recalculated from volatility quintiles, changing exposure.
2. GB random controls incorrectly used the logistic default model.
3. RV scale formula omitted division by window length.
4. Feature-family ablation was not implemented despite being in the approved design.
5. Bootstrap p-value was calculated from raw observations around the observed mean rather than a null-centered distribution.
6. Calibration/log-loss evaluation was incomplete.
7. Identical drawdowns across all random controls and model variants were suspicious and not adequately explained.

The pushed results commit was `210ac51b4c13db8746edce3674f0cdefa85064d2`. Given the defects above, reported significance intervals and model comparisons must not be treated as valid confirmation.

### Decision

Do not repair and optimize this branch into a production signal. Its economic conclusion is negative: volatility-direction predictions did not demonstrate useful portfolio selection or sizing value, and randomized controls outperformed the model portfolios on key return metrics.

This conclusion is specific to the tested portfolio architecture and target. It does **not** logically disprove every possible use of movement magnitude as an input to a different stock-picking hypothesis.

## 4. Boundary for the new L1-01 hypothesis

The new **Price Movement Magnitude & Directional Composition** feature family is not a revival of volatility-based sizing or a standalone volatility signal.

It tests whether the model can combine:
- historical magnitude of price movements;
- positive/negative directional composition;
- net direction relative to total movement magnitude;
- changes in those relationships over historical windows;
- interactions with relative strength, trading activity, and cross-sectional context.

The hypothesis is incremental information for ranking future relative stock performance. It must pass family-level incremental tests and out-of-sample validation. No volatility-only selection score, exposure veto, or mechanical volatility weighting is permitted.

## 5. Research continuity rules

- EDA2 remains complete; do not repeat it.
- RS 240/60 remains frozen as a benchmark.
- RV60 sizing and volatility-direction ML remain closed negative branches.
- Preserve failed code and results; do not silently erase or rehabilitate them.
- L1-01 uses PIT TOP50, targets relative to the same frozen formation cohort, horizons 5/20/60, and only TOP10 plus full TOP50 portfolio evaluation.
- Use the existing adjusted-price series for relative ranking; do not start a separate dividend-reconstruction project. State the limitation when interpreting results.
