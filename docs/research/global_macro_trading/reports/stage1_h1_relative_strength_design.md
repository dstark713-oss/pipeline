# H1 — Relative Strength: simple ranking design

**Status:** approved design; implementation and experiment are not yet authorized by this artifact alone.  
**Date:** 2026-12-14  
**Research stage:** Stage 1, user-authored H1.  
**Next model layer:** user-authored H2 (Ridge / Boosting for RS selection), strictly downstream of the simple RS gate.

## 1. Research question

Does a simple trailing relative-strength ranking contain stable out-of-sample information about subsequent relative performance across the approved Global Macro universe?

This is an alpha/ranking hypothesis, not a portfolio construction, sizing, risk-management or execution test. A surviving ranking signal is only a candidate input for the later Selector.

The simple RS gate must be evaluated before any ML challenger. A negative result closes only the exact tested branch/specification, not every conceivable definition of relative strength.

## 2. Universe and comparison branches

The tradable universe remains the fixed ten instruments:

- Equity: IMOEX, Nasdaq 100, S&P 500.
- Crypto: BTC, ETH.
- Commodities: Brent, Copper, Gold.
- Singleton instruments: RGBI and CNY/RUB.

Two distinct comparison branches are required:

1. **Intra-class RS:** rank instruments only against members of the same class. Equity, crypto and commodities are separate groups. RGBI and CNY/RUB are singletons and have no intra-class ranking.
2. **Inter-class RS:** rank all ten instruments together as a cross-asset relative-performance list.

Do not assume that intra-class and inter-class RS have the same economic meaning or should share one model. Do not silently drop an instrument or change class membership after seeing results.

The crypto intra-class group has only two members. Its rank correlation is degenerate and cannot be treated as equivalent to a cross-section with three or ten members. Report pairwise ordering accuracy and coverage as a descriptive diagnostic; do not present it as a robust rank-IC test or let it alone establish survival.

## 3. Simple RS definition

For instrument i at decision time t, the primary trailing score is cumulative log return over the previous 20 usable observations:

\[
RS^{(20)}_{i,t}=\sum_{k=0}^{19} r_{i,t-k}
\]

The 60-observation score is a secondary lookback robustness specification:

\[
RS^{(60)}_{i,t}=\sum_{k=0}^{59} r_{i,t-k}
\]

At each eligible decision timestamp, rank the available instruments by the corresponding trailing score within the relevant comparison branch. Higher trailing return receives a higher rank. No volatility normalization, risk adjustment, residualization, sector/factor neutralization, smoothing, or optimized weighting is included in this first simple specification. Those would be separate hypotheses.

The calculation must use the existing point-in-time decision panel and only observations strictly prior to the decision timestamp. Do not forward-fill missing prices or manufacture zero returns. Preserve instrument-specific continuity breaks and source timestamps. Cross-sectional ranks may only use instruments that are genuinely available under the frozen PIT/observation-age rule for that timestamp; the implementation design must state that rule and report coverage before the experiment is run.

Raw returns are dimensionless but the instruments are not economically interchangeable. In particular, CNY/RUB return direction, bond-index returns and vendor continuous commodity series have distinct interpretations. Preserve the existing `VENDOR_CONTINUOUS_ASSUMPTION` for Brent, Copper and Gold. A pooled rank is a relative-performance ordering hypothesis, not proof of equal risk, liquidity, tradability or economic exposure.

## 4. Targets and horizons

Evaluate subsequent cumulative log returns and their cross-sectional ordering:

\[
R^{future}_{i,t,H}=\sum_{j=1}^{H} r_{i,t+j}
\]

- H5: primary forecast horizon.
- H20: secondary horizon.
- H means the next usable observations under the canonical decision-panel convention, not a promise of identical calendar days or exchange sessions.

The primary simple lookback is RS-20; RS-60 is secondary. Do not choose the best lookback/horizon after viewing OOS results without accounting for the expanded testing family.

## 5. Ranking evaluation

- Primary ranking metric for groups with at least three eligible instruments: cross-sectional Spearman Rank IC between the trailing RS score/rank and subsequent realized return/rank, calculated at each decision timestamp.
- Report the time series and distribution of per-date Rank IC, not only a pooled correlation across stacked instrument rows.
- For inter-class RS, additionally report top-5 membership quality: realized future-return rank/return of the selected top five versus the remaining eligible instruments, with matched-date coverage. Top-5 is an evaluation of the inter-class ten-instrument list, not a separate intra-class strategy.
- For the two-instrument crypto group, report pairwise ordering accuracy, tie frequency and coverage as descriptive diagnostics; do not use its mechanically binary rank correlation as comparable evidence to larger groups.
- Report annual and rolling temporal stability, sample counts, coverage and instrument participation. Low-coverage or composition-changing dates must remain visible.

A rank association is not by itself proof of useful predictive value. The design must distinguish association, stable OOS ranking quality and incremental usefulness.

## 6. Validation and inference

Apply the Stage 0 research protocol:

- Strict chronological walk-forward evaluation; no random shuffling.
- Point-in-time features and labels; purge/embargo overlapping future target intervals.
- Same eligible dates when comparing lookbacks, branches or later model challengers.
- Preserve missing timeline positions and continuity breaks in time-dependent inference.
- Use block-based inference appropriate to the date-level Rank IC series and overlapping horizons.
- Predeclare the exact confirmatory family, bootstrap specification, multiplicity correction and minimum coverage before implementation/run. Holm controls the confirmatory family; exploratory diagnostics must be labeled as such.
- Report results by year and through time. An aggregate result concentrated in one episode is not sufficient evidence of a stable signal.

The detailed run specification must freeze the walk-forward geometry, minimum training/coverage requirements, block length and repetitions, and treatment of ties before code is written. No post-hoc parameter search is authorized.

No portfolio Sharpe, CAGR, MDD, turnover, sizing or strategy P&L is part of this individual alpha gate.

## 7. Simple RS decision gate

Evaluate Intra-class and Inter-class branches independently. A branch may be:

- **Survived:** passes the predeclared OOS ranking, uncertainty, temporal-stability and coverage criteria.
- **Conditionally Survived:** passes only for a clearly specified class, horizon or time/state domain that was supported by the frozen design and adequate evidence.
- **Killed:** fails the frozen criteria for the tested specification.

A dead branch does not kill the other branch. Do not merge a dead branch with a live branch to make a combined signal appear stronger.

## 8. H2 ML challenger: downstream, not part of this implementation

Only a simple RS branch that survives may advance to an H2 challenger. The initial challenger should be Ridge/Elastic Net, trained to predict future relative performance/ranking from point-in-time information. It must be compared on the exact same OOS dates and target against the surviving simple RS baseline.

The question is incremental OOS value, not whether ML can fit the target. If ML does not show a stable, statistically supported and practically meaningful improvement over simple RS, retain the simple version. Boosting is not included in this initial design; it requires a separate complexity/economic rationale and explicit approval.

A simple RS branch that is killed does not automatically authorize an ML model to search for a replacement effect. Any nonlinear hypothesis would need its own explicit design and justification.

## 9. Combining branches and Selector handoff

Do not decide whether to retain both branches from their raw correlation alone. After independent evaluation:

1. Check overlap, correlation and disagreement on matched OOS dates.
2. Test whether the joint candidate adds incremental OOS ranking information over each surviving branch separately.
3. If both add distinct, stable information, retain both as separate candidate inputs.
4. If one adds no incremental value, prefer the simpler surviving branch or specify a supported conditional-use rule.
5. If evidence is inconclusive, do not force a combination; preserve the uncertainty/abstention outcome.

Any Selector use is a later stage. Selector must be trained/evaluated only on historical OOS predictions and must explicitly handle conditional usefulness, redundancy, conflicts, reliability and abstention. RS does not set portfolio weights.

## 10. Explicit exclusions

This design does not authorize:
- implementation, local data execution or unit-test claims;
- volatility-adjusted or risk-adjusted RS;
- arbitrary new asset classes, class reassignment or instrument removal;
- window/threshold optimization or post-hoc horizon selection;
- Boosting, deep learning or a broad model tournament;
- portfolio construction, sizing, execution or P&L evaluation;
- reviving a killed branch by combining it with another signal.

**Next step:** freeze the detailed confirmatory family and operational PIT/coverage rules, then implement the simple RS calculation and its OOS evaluation. No code or experiment is included in this commit.
