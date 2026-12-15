# Stage 2 / Batch 5 — P5 Pairwise Dependence Persistence
## Frozen research design

**Status:** FROZEN  
**Approval:** User-approved scope on 2026-12-15  
**Implementation status:** Implemented, user-run, results reviewed; diagnostic audit PASS. See `stage2_p5_results.md` and `stage2_p5_diagnostics.md`.  
**Primary question:** Does the correlation observed over the previous 60 common return observations contain statistically significant information about the correlation of the next 20 common returns?

---

## 1. Scope and approved decisions

- Pair universe: all seven pairs listed in Section 2.
- Primary target: future pairwise correlation over H20.
- Conditional dependence: OMITTED. No volatility-state conditioning, stratification, regime split, or conditional diagnostic.
- This is a statistical dependence experiment only. It does not test trading profitability, portfolio construction, risk budgeting, or Selector utility.
- No H5 target, secondary horizon, MSE comparison, economic-value threshold, or strategy test.
- No additional pairs or post-result scope changes.

The experiment asks whether dependence persists forward in time. It does not claim that a statistically significant relationship is tradable or economically useful.

## 2. Fixed pair universe

1. NASDAQ100 ↔ S&P500
2. BTC ↔ ETH
3. Brent ↔ Copper
4. IMOEX ↔ Brent
5. IMOEX ↔ CNY/RUB
6. IMOEX ↔ RGBI
7. CNY/RUB ↔ RGBI

The pair list is a single confirmatory family of seven tests. S&P500 is included only in pair 1 of P5; this does not change its explicit exclusion from P4.

## 3. Variables and exact construction

For each pair (i,j), construct returns on exact common source intervals. A pair observation is valid only when both instruments refer to the same source interval start and end.

**Past dependence feature**

\[
\rho^{past,60}_{ij,t}
= Corr(r_{i,t-59:t},r_{j,t-59:t})
\]

This uses the 60 common return observations ending at anchor $t$.

**Primary future dependence target**

\[
\rho^{future,20}_{ij,t}
= Corr(r_{i,t+1:t+20},r_{j,t+1:t+20})
\]

This uses the next 20 common return observations after anchor $t$. It is the only target in P5.

For statistical modelling, transform both correlations with Fisher's transform:

\[
z(\rho)=\operatorname{atanh}(\rho)
\]

Clip only numerical boundary values at $\pm(1-10^{-12})$ before transformation. Report raw correlations as well as Fisher-z coefficients.

No alternative correlation estimator, lookback, target horizon, lag, or feature is permitted.

## 4. Primary anti-overlap design

The principal threat is mechanical persistence caused by repeatedly reusing returns in adjacent rolling windows. P5 will therefore NOT base its confirmatory inference on the dense daily rolling series.

For each continuous pairwise common-interval segment:

1. Partition the segment into consecutive, non-overlapping blocks of exactly 80 common return observations, anchored at the beginning of that segment.
2. For each complete block, calculate one observation:
   - past feature: correlation over the first 60 observations of the block;
   - future target: correlation over the final 20 observations of the same block.
3. Each block contributes exactly one feature-target observation.
4. Adjacent blocks share no return observations. The 60-observation feature and 20-observation target are also disjoint within each block.
5. Discard incomplete blocks. Never bridge a continuity break.

Thus, neither the feature windows nor the future H20 target windows overlap across confirmatory observations. This directly removes rolling-window reuse as a mechanical source of persistence in the primary sample.

A pair requires at least 30 valid non-overlapping 80-observation blocks. Below this threshold, its result is **INSUFFICIENT**, not KILLED or SURVIVED. This is a minimum coverage gate, not a claim that 30 observations guarantee adequate power.

## 5. Primary statistical test

For each pair, estimate the pre-specified association:

\[
z(\rho^{future,20}_{ij,b})
= \alpha_{ij}
+ \beta_{ij} z(\rho^{past,60}_{ij,b})
+ \epsilon_{ij,b}
\]

where $b$ indexes the non-overlapping 80-observation blocks.

**Directional hypothesis**

- (H_0: \beta_{ij} \le 0)
- (H_1: \beta_{ij} > 0)

The expected effect is positive persistence: stronger positive/negative dependence in the preceding 60 observations is associated with stronger dependence of the same sign in the next 20 observations.

The test statistic is the estimated slope (\hat\beta_{ij}). No forecast-MSE comparison or minimum economic effect size is used. Report the slope, sample size, raw correlations, and the observed-versus-null statistic.

## 6. Mandatory circular-shift falsification test

The non-overlapping design removes direct overlap between feature and target windows. A second mandatory test checks whether the result can still be explained by each instrument's own serial structure rather than synchronized pairwise dependence.

For each pair:

1. Keep one instrument's return sequence fixed.
2. Circularly shift the other instrument's return sequence relative to it by a random offset of at least 80 common observations, within each eligible continuous segment.
3. Treat the circular wrap point as a continuity break. Exclude every 80-observation block that touches that break.
4. Rebuild the past-60 feature and future-20 target from the shifted pair, using the same non-overlapping block construction.
5. Re-estimate the same slope (\hat\beta^{shift}_{ij}).
6. Repeat for 9,999 random circular shifts, using fixed seed 29.

This null preserves the internal temporal order, autocorrelation, and volatility clustering of each instrument (apart from the explicitly excluded wrap boundary), while destroying their original time alignment. The complete feature/target construction is repeated for every shift, so the null includes the same 60/20 window mechanics as the observed statistic.

The empirical one-sided p-value is:

\[
p_{shift}
= \frac{1 + \#\{\hat\beta^{shift}_{ij} \ge \hat\beta^{obs}_{ij}\}}
{1 + 9999}
\]

A pair cannot SURVIVE based only on a conventional regression p-value. The circular-shift test is mandatory and supplies the raw confirmatory p-value.

If a segment is too short to admit a valid shift of at least 80 observations while retaining eligible blocks, it is excluded from both the observed and shifted samples. The Data Gate must report excluded segments and resulting block counts. A pair failing the 30-block minimum after this common eligibility rule is INSUFFICIENT.

## 7. Multiple-testing correction and verdicts

- Confirmatory family: exactly seven pair-level tests.
- Raw p-value: circular-shift empirical one-sided p-value from Section 6.
- Family-wise error control: Holm correction at 5% across all seven raw p-values.
- No additional confirmatory tests, subgroups, or post-hoc families.

**Pair-level SURVIVED** requires all of the following:

1. At least 30 eligible non-overlapping 80-observation blocks.
2. Observed (\hat\beta_{ij} > 0).
3. Holm-adjusted circular-shift p-value below 0.05.

Otherwise:
- **KILLED** if the data gate passes but the statistical criteria fail.
- **INSUFFICIENT** if the predeclared coverage or data-integrity requirements fail.

No effect-size/MDE gate is imposed because the approved question is statistical significance of forward dependence, not economic value. Effect size must still be reported so statistical significance is not mistaken for practical importance.

## 8. Data integrity and point-in-time rules

- Decision convention: 00:05 UTC after the relevant source intervals have closed.
- Exact matching of source interval start and end for each pair.
- No forward fill, synthetic zero returns, row shifts, or inferred missing observations.
- Continuity breaks invalidate any block crossing the break.
- Source freshness cap: 3 calendar days at decision time.
- Preserve the canonical decision/source timeline and all missingness; do not compress gaps into adjacent observations.
- Record source database lineage, processing version, inventory fingerprint, interval coverage, segment boundaries, excluded segments, and eligible block counts.
- The circular-shift procedure must operate only within each pair's eligible continuous common-interval segments.

There is no 756-observation training minimum: P5 does not fit a walk-forward forecasting model. Its sample unit is the predeclared non-overlapping 80-observation block.

## 9. Required outputs

For each pair:

- pair identifier and source lineage;
- number of raw exact common intervals;
- continuous-segment inventory and exclusions;
- number of eligible 80-observation blocks;
- block-level past-60 raw correlation and Fisher-z feature;
- block-level future-H20 raw correlation and Fisher-z target;
- observed slope;
- 9,999 circular-shift slope statistics or sufficient reproducible summary plus seed and algorithm metadata;
- raw empirical shift p-value;
- Holm-adjusted p-value;
- pair-level verdict and explicit reason.

The report must show all seven pairs, including KILLED and INSUFFICIENT results. No result may be omitted because it is inconvenient.

## 10. Explicitly excluded

- Conditional dependence and volatility-state stratification.
- H5 or any other target horizon.
- Dense overlapping-window inference as a confirmatory result.
- Forecast-MSE, baseline-versus-extended comparisons, MDE, Sharpe, PnL, drawdown, portfolio metrics, transaction costs, sizing, and Selector integration.
- DCC-GARCH, copulas, HMM, boosting, clustering, alternative estimators, lookback sweeps, lag searches, threshold searches, and pair additions.
- Causal claims or claims of tradability.

## 11. Interpretation boundary

Passing P5 supports only this statement: for a specified pair, past 60-observation dependence is positively associated with next-20-observation dependence, and the association is unlikely under the predeclared circular-shift null after Holm correction.

It does not prove causality, guarantee out-of-sample forecast performance, establish economic value, or justify portfolio use. The non-overlapping sample and circular-shift falsification specifically address mechanical overlap and individual-series serial dependence; they do not eliminate every possible source of non-stationarity or structural confounding.

**Frozen decision:** implement this specification without changing the hypothesis, pairs, 60/20 windows, non-overlap construction, circular-shift null, or inference family. Any change requires explicit owner approval before implementation.
