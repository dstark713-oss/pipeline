# H1 — Relative Strength: simple ranking design

**Status:** approved design; pooled inter-class RS implementation committed, local tests and experiment pending.  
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

**Next step:** user runs the committed pooled inter-class RS tests and experiment; the resulting report is reviewed before assigning a gate status.


## 11. Implementation authorization and frozen pooled-RS run specification (2026-12-14)

The user approved implementation of the **inter-class pooled RS branch**. This run does not implement or evaluate intra-class RS.

### Frozen operational rules

- Fixed pool: all ten approved instruments, without post-hoc removal or class reassignment.
- Primary feature: RS20, cumulative log return over the last 20 usable observations in the same continuity segment.
- RS60 is calculated as a secondary descriptive diagnostic only; it cannot rescue RS20.
- Decision timestamps and feature/target alignment follow the canonical decision panel: decision at 00:05 UTC on date D; only observations dated strictly before D enter features.
- PIT freshness: latest prior usable close must be no more than three calendar days old.
- A date is eligible only when all ten instruments have valid RS20 features. Partial cross-sections are not used.
- H5 and H20 labels are read from the canonical decision panel's `forward_targets` table, with each target anchor cross-checked against the feature source close. Canonical simple returns are converted with log1p to cumulative log returns. All ten forward labels must be valid and remain inside the canonical continuity checks. Commodity labels retain the existing vendor-continuous-series assumption.
- Daily decision dates are retained on the canonical calendar. If a market is closed, its latest prior close may remain eligible while age is at most three days; this is a genuine stale-as-of PIT state, not forward filling. The full date timeline is preserved in inference.
- Top-5 is the five largest RS20 scores. A tie at the fifth/sixth RS cutoff excludes that date from Top5 spread metrics; ticker order is never used to break a tie. Rank IC remains calculable with average ranks.
- Future top-half Hit Rate is descriptive and excludes dates tied at the fifth/sixth future-return cutoff.

### Metrics and inference

- Date-level Spearman Rank IC between RS20 and future cumulative log returns.
- Top5-All spread: mean future return of RS20-selected Top-5 minus the equal-weight mean future return of all ten names.
- Top5-Bottom5 spread: mean future return of RS20-selected Top-5 minus the mean future return of the remaining five.
- Top-5 future top-half Hit Rate is secondary/descriptive.
- Date observations receive equal weight. No stacked asset-date pooled correlation is used.
- Circular moving-block bootstrap on the complete canonical decision timeline; block length 40 calendar days; 9,999 repetitions; seed base 20261214. Missing metric dates remain missing inside sampled blocks.
- One-sided positive-effect p-values use the bootstrap distribution recentered at the observed mean under the zero-effect null; report two-sided percentile 95% confidence intervals.
- Confirmatory family: three RS20 metrics (Rank IC, Top5-All, Top5-Bottom5) × H5/H20 = six tests; Holm FWER correction, fixed family size 6.
- Minimum inferential coverage: 800 valid date-level observations for each metric/horizon. Below this, that test is inconclusive, not a pass.
- Primary decision requirements: H5 RS20 Rank IC and H5 Top5-All must each have at least 800 observations, positive mean, lower 95% CI above zero and Holm-adjusted one-sided p < .05. H20 is secondary and cannot rescue a failed H5 primary gate. Top5-Bottom5 is corroborating evidence, not a substitute for either primary gate.
- Annual metrics, RS60 Rank IC, tie rates, coverage and instrument exclusions are descriptive stability diagnostics. Report effect sizes in cumulative log-return units; no arbitrary minimum practical-effect cutoff is invented in this run.

### Why there is no walk-forward model fit

RS20 is a fully deterministic rule with no estimated parameters, training step, threshold selection or model fitting. Every score is computed strictly from prior observations. Therefore, a fitted-model train/test split would add no meaningful protection; chronological forward labels plus date-level block inference are the appropriate test. This does not turn the result into a strategy backtest.

### Explicit exclusions

No Sharpe, Sortino, CAGR, MDD, equity curve, portfolio P&L, turnover, sizing, execution model, costs or portfolio weights. No ML challenger, intra-class branch, feature search, lookback optimization or post-hoc rescue.

### Local execution

- Tests: \`python -m unittest scripts.global_macro_research.tests.test_h1_pooled_rs -v\`
- Experiment: \`python -m scripts.global_macro_research.h1_pooled_rs\`
- Machine-readable outputs: \`data/gm_dataset/h1_pooled_rs/\`
- Human review report: \`docs/research/global_macro_trading/reports/stage1_h1_pooled_rs_report.md\`

Only the default 9,999-repetition run is inferential. A reduced-repetition run is smoke/debug only.


### Inference geometry correction before first run

A final implementation review identified that the canonical decision panel is a daily calendar, while H20 means 20 **usable instrument observations**. For non-crypto markets, 20 usable observations can span materially more than 20 calendar days. A 20-calendar-day bootstrap block could therefore be shorter than the forward-label overlap window. Before any results were observed, the frozen block length was conservatively increased to **40 calendar days**. The minimum inferential sample was increased from 500 to **800 valid date-level observations**, giving at least 20 nominal 40-day blocks at full coverage. This is a pre-run design correction, not a result-driven adjustment. Code, README and run metadata use the corrected values.


### Interpretation limitation: forward-origin test versus untouched holdout

This deterministic rule has no fitted parameters, so each historical decision is evaluated using strictly prior features and subsequent labels. The resulting study is a **historical forward-origin test**, not a separately reserved untouched holdout. The hypothesis itself was selected within the broader research program; the six-test Holm family controls multiplicity inside this frozen RS evaluation, not all prior research choices. Statistical significance must therefore be interpreted conditionally on the research path, not as if the hypothesis had been chosen before any exposure to the dataset.


## 12. Post-run decision: H20 continuation (2026-12-14)

The frozen H1 run has been reviewed. The original confirmatory hierarchy remains intact: H5 was primary and failed; H20 was secondary and passed all three registered statistical gates. The original H5 gate is not retroactively rewritten, and H20 is not relabelled as the original primary endpoint.

The owner has made a forward-looking research decision to continue the pooled inter-class RS20 line using **H20 as the active forecast horizon**:
- H5 is closed for this tested specification.
- H20 is the working horizon for subsequent research.
- The H20 result is a research signal worth advancing, not a production-ready edge or portfolio strategy.
- The next challenger is pooled Ridge / Elastic Net, compared with the simple RS20 baseline on the same H20 target and matched OOS dates.
- The ML challenger must demonstrate incremental OOS value over simple RS20. A better in-sample fit or a result on unmatched dates is insufficient.
- No boosting in the initial challenger. No feature tournament, horizon shopping, post-hoc sign inversion or portfolio metrics at this stage.
- Intra-class RS remains a separate branch and must not be silently merged with pooled inter-class evidence.

This continuation is conditional on the known research limitation: the H1 study is a historical forward-origin test, not an untouched holdout, and Holm correction covers only the registered six-test family. Any later claim of robust predictive or economic value must address this limitation explicitly.


## 13. Intra-class RS20 / H20 Top-1 — frozen implementation scope (2026-12-15)

This is the separate intra-class branch, not a modification or rescue of pooled inter-class RS. H5 is deliberately not included: the pooled ML contour failed incremental lift and adding a second horizon now would expand the registered family without a pre-run rationale. Use H20 only.

### Frozen class map

- Equities: IMOEX, NASDAQ100, SP500 (3 members).
- Crypto: BTC, ETH (2 members; intrinsically pairwise and narrow).
- Commodities: Copper, Brent, Gold (3 members; existing vendor-continuous-series caveat remains).
- Rates/FX comparison: RGBI and CNY/RUB (2 members). This is a deliberately heterogeneous comparator bucket created so both previously singleton series can emit a relative choice. It is not a claim that bond-index and FX returns form a natural or economically homogeneous class. Interpret this group separately and cautiously.

### Frozen rule and evaluation

- Score each instrument by cumulative trailing 20 usable log returns, strictly prior to decision timestamp, respecting existing continuity/PIT constraints.
- On each decision date, require every member of that class to have a valid RS20 feature and canonical H20 forward label. No partial cross-sections, forward fills, synthetic bars or ticker-order tie-breaks.
- Select exactly the highest-RS20 instrument (Top-1) per eligible class/date. If the top score is tied, abstain for that class/date and exclude it from selected-winner inference.
- Primary outcome: selected instrument's H20 cumulative log return minus the equal-weight class mean H20 cumulative log return. This directly measures the incremental relative return of choosing the leader rather than holding the class basket equally.
- Secondary descriptive outcome: Top-1 future-winner hit rate. If future returns tie at the maximum, credit 1/k when the selected leader is one of k tied future winners, otherwise zero.
- Report class-specific inference and temporal diagnostics. Equal-weight averaging of class excesses per date is descriptive pooled support, not a fifth confirmatory test.
- Circular moving-block bootstrap over the complete canonical decision calendar, 40 calendar-day blocks, 9,999 repetitions; four confirmatory class-level positive-effect tests, Holm FWER family size 4; minimum 800 valid class-date observations per class.
- Gate for a class: minimum coverage, positive mean Top-1 excess, lower two-sided 95% CI above zero and Holm-adjusted one-sided p<0.05. Crypto pairwise hit rate and rates_fx results must be interpreted in their narrow/heterogeneous context.
- No H5, alternate lookbacks, class reassignment, feature/model expansion, portfolio metrics, sizing, turnover, execution costs or P&L.

Implementation: `scripts/global_macro_research/h1_intra_class_rs.py`; tests: `scripts/global_macro_research/tests/test_h1_intra_class_rs.py`. Local user execution remains pending.
