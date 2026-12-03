# RS Selector — Falsification Design Proposal 01

**Status:** user-approved; initial long-dependence rerun reviewed; a second HAC missing-calendar normalization defect was found and corrected; final local rerun pending.
**Date:** 2026-12-03
**Architecture parent:** `MODEL_RESEARCH_ARCHITECTURE_V1.md`
**Existing statistical specification:** `docs/research/hypothesis_research/designs/DM001_RESEARCH_DESIGN_01.md`

## 1. The question we are actually testing

Does a deliberately simple 240-session Relative Strength rule select a TOP10 set whose subsequent 60-session relative performance is modestly but reproducibly better than a random TOP10 drawn from exactly the same point-in-time eligible universe?

This is a selector test, not an alpha-maximization exercise.

A small positive edge over random selection is the intended scale of success. There is no requirement for spectacular CAGR, a large Q5-Q1 spread, or a standalone trading strategy. The first layer only needs to provide a slightly better-than-random set of names for downstream risk controls.

## 2. Frozen candidate rule

Reuse the approved DM-001 definitions:

- Formation universe: PIT TOP50 members eligible on date t, using membership known at t only.
- Formation horizon: 240 consecutive source-calendar sessions ending at t.
- Per-instrument cumulative formation return: sum of 240 adjacent log returns.
- Relative Strength score: instrument formation return minus the median formation return of the signal-valid PIT cohort on date t.
- Selection: sort eligible instruments by this score and select the ten highest.
- Ties: deterministic SECID tie-break, consistent with DM-001.
- Future evaluation horizon: 60 consecutive source-calendar sessions from t+1 through t+60.
- Future relative outcome: instrument's 60-session cumulative log return minus the median 60-session return among available outcomes from the same formation-date PIT cohort, consistent with DM-001.

No alternate formation windows, holding horizons, thresholds, or score transformations are searched in this experiment. The 240/60 choice is frozen for this first pass.

## 3. Primary benchmark: matched random TOP10

For every formation date:

1. Construct the eligible candidate cohort using signal availability at t only.
2. Select ten names using RS.
3. Generate a large, predeclared number of random ten-name portfolios from that exact same cohort, without replacement.
4. Give RS and every random portfolio equal weights.
5. Apply the same formation date, 60-session outcome window, price/outcome availability rules, and missing-outcome treatment.
6. Compare the RS TOP10's mean future relative return with the distribution of random TOP10 mean future relative returns.

Random portfolios are uniform samples without replacement from the signal-valid formation-date PIT cohort. To accelerate without weakening the benchmark, the expected mean of a random TOP10 is calculated exactly as the cohort mean whenever all future outcomes are observed; its finite-population standard error is also exact. Only dates with incomplete future outcomes use vectorized Monte Carlo (10,000 draws, fixed seed), because the observed-name denominator then varies by draw. Future outcomes and future membership never enter signal formation or selection.

The primary date-level effect is:

`RS advantage_t = mean(FR_60 for RS TOP10_t) - mean(FR_60 for a random TOP10_t)`

The random benchmark expectation is estimated from the repeated draws for that date. Aggregate the date-level advantage through time with dependence-aware uncertainty estimates.

## 4. Secondary benchmarks and falsification controls

These are diagnostics, not opportunities to redefine the primary success criterion after results are seen.

- **Equal-weight eligible cohort:** establishes the value of selecting ten names versus simply holding the whole eligible cohort.
- **Bottom-10 RS placebo:** tests whether the direction of the ranking matters. It should not be used as a substitute for the random benchmark.
- **Within-date shuffled RS placebo:** randomly permute RS scores within each date and repeat selection. This should behave like random selection; a persistent apparent advantage indicates a possible implementation or inference problem.
- **Random-exclusion control:** useful only for the later volatility-sizing layer, not a condition for accepting the RS selector itself.

Do not add a large battery of alternative selectors in this first experiment. If RS fails, the next selector should be chosen from the remaining hypotheses in a separate design.

## 5. Evaluation schedule and dependence

The signal may be calculated on each eligible formation date, but adjacent 60-session outcomes overlap heavily. The analysis must not treat daily formation dates as independent observations.

- Preserve the full market-session calendar, including dates with missing cross-sectional results.
- Preserve the full market calendar for inference. The date-level effect at t uses both a 240-session formation history and a 60-session forward outcome, so its full information window spans 300 sessions. Daily observations can therefore remain dependent through lag 299, not merely lag 59.
- Primary HAC/Newey–West bandwidth: 299 calendar sessions. Predeclared sensitivity: 59/119/239/299.
- For a series with missing calendar observations, estimate each lag covariance as the sum of valid centered lagged products divided by the number of valid observations used in the sample mean. Do not divide by the count of available lagged pairs; that changes the scale of the covariance terms as missingness varies.
- Primary circular moving-block bootstrap length: 300 calendar sessions. Predeclared sensitivity: 60/120/240/300. Keep missing calendar positions in the resampling series.
- Report period-level HAC estimates at the same four bandwidths; period estimates are descriptive stability diagnostics, not separate pass/fail tests.
- The fixed-offset non-overlapping diagnostic samples every 60th calendar date. This removes overlap in the 60-session outcome only partially: the 240-session formation windows still overlap across up to four sampled lags. Use HAC lag 4 for this diagnostic, not lag 59.
- Also report a non-overlapping 60-session-origin diagnostic, with the origin offset fixed before execution. It is a low-frequency stability check, not a second primary test.
- Report the number of dates, eligible cohort size, selected names, matched outcomes, and coverage at each stage.
- Report effect size in basis points of 60-session relative log return, confidence interval, median date-level advantage, share of dates with positive advantage, and fold-level results.

## 6. Chronological stability

Use chronological contiguous evaluation blocks, with no random train/test split. Because the rule has no fitted parameters, the purpose is temporal stability assessment rather than model fitting.

Report:
- full eligible history;
- predeclared contiguous chronological folds;
- broad historical periods already used in DM-001 (2005–2012, 2013–2019, 2020–2026) as descriptive diagnostics;
- the final period separately, without selecting a preferred window after seeing results.

The 240/60 specification was chosen after prior inspection of historical DM-001 results. Therefore even a chronological historical evaluation is not fully independent confirmation. Label it historical walk-forward evidence, not a clean untouched experiment.

## 7. What counts as passing

The pass criterion is deliberately modest and selector-specific.

RS survives only if:
1. The average out-of-sample RS advantage over matched random TOP10 is positive.
2. Both primary dependence-aware checks support a positive advantage: HAC lag 299 has p<0.05 and the 300-session block-bootstrap 95% interval has a positive lower bound. Sensitivity bandwidths must be shown alongside the primary estimate.
3. The direction is not entirely explained by one short subperiod or one/few selected instruments.
4. Coverage and missing-outcome patterns do not materially favor RS over the random portfolios.

No minimum absolute return, CAGR, Sharpe, or large economic spread is required. The target is a small positive selection advantage over random, not alpha.

If the estimated advantage is positive but uncertainty remains wide, classify the result as inconclusive rather than claiming success or failure. If the estimate is negative or there is no credible positive advantage, stop the RS branch and do not build downstream layers on it.

## 8. Specific ways to break the RS result

The experiment should actively try to falsify the selector:

1. **Matched randomization:** test against many random TOP10 portfolios from the same date-specific PIT cohort, not a single random portfolio or a generic index.
2. **Reverse-ranking placebo:** check whether the bottom ten outperform the top ten. If so, the signal direction is wrong.
3. **Score-shuffle placebo:** shuffled within-date scores should not recreate the RS advantage.
4. **Temporal concentration:** inspect whether the effect exists across chronological folds or is carried by one regime/period.
5. **Name concentration:** measure how much of the aggregate advantage is attributable to individual instruments; run leave-one-selected-name-out diagnostics.
6. **Coverage asymmetry:** compare future-outcome coverage for RS-selected and random names. Missing delisted/terminal outcomes must not silently disappear in a way that benefits RS.
7. **Implementation invariance:** verify deterministic ranking, no lookahead, correct 240-session windows, and exact t+1...t+60 target timing using synthetic tests.
8. **Selection versus broad exposure:** compare with the equal-weight eligible cohort so the result cannot be misdescribed as market direction or general market drift.

Do not add post-hoc controls or alternative features to rescue a failed result. Any new selector or amended signal is a new registered experiment.

## 9. Data and interpretation caveats to resolve before implementation

- Reuse the DM-001 adjusted-price and return construction exactly unless the user approves an amendment.
- Explicitly document whether adjusted returns include cash dividends and other distributions. Do not call them total returns unless the source supports that claim.
- Keep post-exit price history for all PIT constituents.
- Missing forward outcomes remain visible and are reported by RS rank/selection status. Do not silently drop terminal disappearances or impute them without a predeclared source-backed policy.
- The current PIT TOP50 is a liquidity-selected universe; conclusions apply to that universe and do not automatically generalize to all MOEX instruments.
- A historical walk-forward test does not erase the fact that 240/60 was selected after historical inspection.

## 10. Decision boundary

The original implementation and initial long-dependence rerun are complete. The latter used the intended HAC lag 299 and bootstrap block 300, but a code review found that HAC lag covariances were normalized by the number of available lagged pairs rather than by the valid sample size. The runner and synthetic tests have now been corrected. The latest pushed HAC p-values are provisional and must not be used for acceptance until the corrected local rerun is reviewed. The bootstrap calculation is unchanged by this HAC correction; its reported 300-session interval remains positive, but the joint pass criterion is not yet met.

Implementation: scripts/experiments/rs_selector/01_rs_selector_falsification.py; synthetic tests: scripts/experiments/rs_selector/tests/test_rs_selector_falsification.py. The runner uses vectorized calculations, bounded-memory bootstrap batches, and separate machine-readable and human-readable outputs. The final local execution after the HAC normalization correction remains pending.
