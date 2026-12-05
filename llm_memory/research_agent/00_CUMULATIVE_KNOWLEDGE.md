# Cumulative Research Knowledge

Last updated: 2026-12-04

This is the concise, current cross-cycle knowledge base, not a transcript. Replace superseded conclusions instead of accumulating versions.

## Stable methodological principles

- Start from a research question and estimand, not a convenient feature or fashionable model.
- Distinguish descriptive structure, data quality, statistical association, predictive generalization, causal claims, and downstream economic utility.
- A statistically significant association is not automatically robust, useful, causal, or out-of-sample predictive.
- Preserve temporal availability, point-in-time universe membership, and instrument identity. Test leakage, lookahead, survivorship/selection bias, missingness, and provenance.
- Treat dependent observations and finite-sample uncertainty explicitly.
- Feature and hypothesis discovery should be grounded in statistics, probability, information theory, economics, and time-series analysis. Do not disguise trader-style indicators as statistical methods.
- A candidate is not accepted solely because it is common, easy to calculate, statistically significant, or has high in-sample performance.
- Fix test families, horizons, outcomes, controls, and decision criteria before inspecting experiment results.
- Do not revisit closed experiments without explicit request or concrete new evidence.
- Keep user-reported, code-inspected, runtime-verified, and hypothesized claims distinct.

## Completed research

### EDA2 — CLOSED

All seven descriptive EDA2 blocks are complete and interpreted. Consolidated report:
`docs/research/eda2/results/compilation/EDA2_RESULTS_COMPILATION.md`

Key reusable findings:
- Pooled returns are heavy-tailed; individual instruments and historical periods are heterogeneous.
- Signed-return autocorrelation is weak, while absolute and squared returns show stronger temporal dependence.
- Cross-sectional dependence is positive on average but materially heterogeneous across instrument pairs.
- Cross-sectional dispersion is temporally dependent; breadth sign share itself is not similarly persistent.
- Rolling scale varies through time within instruments; cross-period rank stability is partial rather than constant.
- PIT TOP50 ranks move relatively slowly within the universe, while composition changes more often in later periods; membership exit must not be treated as an observed rank.
- Trading activity is highly concentrated, especially by Volume. Value is more economically interpretable for cross-instrument concentration.
- Same-day activity-conditioned return distributions are descriptive only. They do not establish future predictive value.
- PIT universe composition, unequal histories, missing observations, and selection effects must be controlled in subsequent studies.

Do not reopen completed EDA2 blocks without explicit request or concrete material error.

### Log returns

Daily log return (r_t = \ln(P_t/P_{t-1})) is additive over consecutive periods and scale-normalized, but does not guarantee stationarity.

### Rolling Statistical Moments

Closed on 2026-11-25. Do not reopen without explicit request or concrete new evidence.

## STAGE 05 — Hypothesis Research

The user approved exactly two categories of economic hypotheses:

1. **Risk Control:** preserve capital and improve capital-use efficiency through risk-state information, exposure adaptation, and diversification.
2. **Direct Monetization:** identify reproducible effects that can generate additional net return after implementation costs.

Approved initial pool (approved for research, not empirically validated):

Risk Control:
- RC-001 — volatility-state forecasting for exposure adaptation.
- RC-002 — changing asset dependence and systemic portfolio risk.
- RC-003 — unusual activity as a possible warning of future risk.

Direct Monetization:
- DM-001 — relative-return persistence.
- DM-002 — activity and future relative returns.
- DM-003 — heterogeneity and asset-selection opportunity.
- DM-004 — compensation for bearing risk.

Every hypothesis must explain economic mechanism, expected market behavior, exact economic-value mechanism, information advantage and temporal availability, instruments, horizons, data, candidate variables, confounders, applicability, and predeclared confirmation/rejection criteria.

Economic filter:
- No credible Risk Control or Direct Monetization mechanism → do not include in the main registry.
- Risk Control must beat a meaningful baseline and cannot claim success merely by holding more cash.
- Direct Monetization must demonstrate reproducible net value after commissions, slippage, liquidity and turnover.
- Historical profitability, correlation, or statistical significance alone is insufficient.
- EDA-driven and mechanism-driven hypotheses are both allowed. EDA motivates and constrains but does not prove predictive value.

Canonical documents:
- `docs/research/research_hypothesis/`
- `docs/research/hypothesis_research/PLAN.md`
- `docs/research/hypothesis_research/results/`

## STAGE 06 — DM-001 statistical design (implementation published; no results yet)

- User-approved study: all 12 combinations of formation windows 20/60/120/240 and future horizons 5/20/60, using PIT TOP50 eligibility at formation date.
- Signal is past cumulative log return relative to the same-date PIT cohort median. Future outcome begins at t+1 and spans H consecutive valid source-calendar sessions.
- Full adjusted history is loaded for the union of PIT constituents, including after TOP50 exit. No forward fill or gap bridging.
- Primary evidence: daily Spearman Rank IC and Q5–Q1 future relative-return spread. BH FDR 5% is applied across the combined 24-test primary family (12 Rank IC + 12 Q5–Q1); min-20 sensitivity and 12 controlled regressions are corrected as separate secondary families; HAC lag is max(L,H)-1; circular moving-block bootstrap supplies percentile confidence intervals.
- Quintiles are assigned using the full signal-valid cohort before checking future outcome availability. Coverage and a min-20 cohort sensitivity are reported.
- Staged controls currently available: 60-session beta to an equal-weight PIT TOP50 return proxy, 60-session realized volatility, and log trailing 60-session VALUE. Historical PIT sector and market capitalization are not currently in the data contract.
- Pearson IC and quintile monotonicity are diagnostics, not additional confirmatory tests.
- This is statistical research only. No predictive model, portfolio backtest, transaction-cost simulation, or economic validation.
- Code and design are committed, but local execution and empirical results are pending.

## Research boundaries

- Stage 05 forms and prioritizes falsifiable economic hypotheses; Stage 06 designs the formal research methodology.
- No experiment begins before its research design is approved.
- No automatic promotion from hypothesis to validated effect or model.
- Preserve PIT membership, missingness, provenance, and temporal validation.
- No live trading, automatic execution, or portfolio allocation decisions are produced by the Research Agent.
- Raw datasets, SQLite, Parquet, caches, and bulky row-level outputs remain outside GitHub.


## STAGE 06 — DM-001 first run and applicability review (2026-12-01)

- User-run DM-001 outputs were pushed in commit `c7939c73927591a7184b9ced2b0a3310daf80a67`; Research Agent inspected the code and compact outputs but did not independently rerun the local database.
- The predeclared joint full-sample criterion (positive Rank IC and positive Q5–Q1 spread, each BH q < 0.05 across the combined 24-test family) passes 7/12 combinations: 20/20; 120/5, 120/20, 120/60; 240/5, 240/20, 240/60.
- The strongest region is 240-session formation across horizons 5/20/60. It is positive in all three broad diagnostic periods, but the Q5–Q1 magnitude declines over time. 120-session results weaken in 2020–2026; 60-session formation is unsupported by the joint full-sample gate; 20-session results are mixed.
- Available daily controls (beta60 proxy, realized volatility60, log trailing VALUE) retain positive signal coefficients in all twelve combinations. Historical PIT sector and capitalization controls are absent.
- Mean future-outcome coverage is 92.8%–99.5%, but coverage by signal quintile has not been measured. Missing future prices may be informative, including through delisting/terminal events.
- Current classification: preliminary in-sample statistical association, concentrated in long formation windows; DM-001 remains `in_research`. No OOS predictive validation, causal mechanism, alpha, or economic value has been established.
- Canonical review: `docs/research/hypothesis_research/results/dm001/DM001_FALSIFICATION_REVIEW_01.md`.
- Do not proceed to the next hypothesis until applicability checks are reviewed. Priority checks: future-price attrition by quintile/period; dependence on PIT TOP50/trailing VALUE selection; historical sector/size/common-factor exposures where reliable; temporal effect-size decay; predeclared inference sensitivity.
- Statistical result spreads are cross-sectional future relative-return differences, not portfolio returns. Never promote them to net profitability.


## DM-001 falsification scope and implementation (2026-12-01)

Current approved pass: F1, F2, F5 only.
- F1 examines outcome coverage by signal quintile/decile, formation/horizon, and broad period; distinguishes missing source rows from selected rows with invalid adjusted Close; checks price resumption in the next 20 source-calendar sessions; cross-tabulates observed outcomes with PIT membership at horizon end. No imputation or invented terminal returns.
- F2 stratifies the PIT TOP50 cohort by trailing VALUE rank bands 1–10, 11–25, and 26–50. It does not use sectors or manual ticker labels. Daily within-band Spearman IC and signal-percentile slope are summarized with HAC; BH applies jointly across 72 secondary tests.
- F5 reruns inference on the original daily metric series only: HAC bandwidths and circular block-bootstrap lengths at 1.0x, 1.5x, and 2.0x base; 2,000 bootstrap repetitions by default; calendar NaNs retained; BH recalculated across 24 primary tests separately for each HAC bandwidth.

F3 is deferred: no reliable historical PIT sector/capitalization source; manual classification of hundreds of historical tickers is prohibited. F4 is deferred: three broad periods have already been reviewed; rolling temporal estimates are conditional on a concrete unresolved question from F1/F2/F5. F6 is not in this pass.

Implementation:
- `scripts/experiments/dm001/falsifications/common.py`
- `f1_future_attrition.py`
- `f2_pit_selection.py`
- `f5_inference_sensitivity.py`
- `run_falsifications.py` is the single entry point.

Code is published, not locally executed. Machine data stay under `data/interim/dm001/falsifications/`; human interpretation under `docs/research/hypothesis_research/results/dm001/falsifications/`.


## STAGE 06 — DM-001 paused; RC-001 next (2026-12-01)

- The user chose to stop further DM-001 investigation after the primary result and the limited F1/F2/F5 applicability pass. This is an operational pause, not a statistical acceptance or rejection.
- F1 human report: Q1/Q5 coverage gaps are modest; for 240/60 Q5 coverage is 93.464% versus Q1 94.081% (-0.617 percentage points). Differential attrition is not an obvious trivial explanation, but missing-at-random and terminal-return bias are not ruled out.
- F2 human report covers only 240/60: positive BH-significant association in PIT trailing-VALUE ranks 1–10 and 11–25; lower ranks 26–50 are positive but not significant at 5%. No conclusion across all 12 combinations is warranted.
- F5 human report shows 16/24 significant tests at each HAC bandwidth (1x/1.5x/2x). The same test identities and bootstrap interval stability cannot be verified because detailed machine outputs are not in the GitHub tree.
- The compact human report is committed; `data/interim/dm001/falsifications/` machine outputs were not found on GitHub. No independent local run was performed.
- Do not reopen F1/F2/F5 or initiate F3/F4 without explicit user request or materially new evidence.
- Next active hypothesis: RC-001 volatility-state forecasting. After its stage decision, proceed to DM-002 activity and future relative returns. No RC-001 code is authorized until its research design is approved.


## RC-001 Part 1 — implementation (2026-12-01)

Approved and implemented statistical-association stage. Cross-sectional daily Spearman between log past RV (20/60/120 sessions) and log future RV (5/20/60), with PIT formation-date constituents, full adjacent-return windows, descriptive past-RV quintile outcomes, period summaries, BH family of nine, HAC lag-19 date-series inference, and circular-block-bootstrap 95% intervals (2,000 reps, 20-session blocks). This is only a regularity test, not predictive-model validation, drawdown/exposure or economic value. Code/design published; local execution and empirical results remain pending.


### RC-001 Part 1 calendar-preserving inference fix (2026-12-01)
The first run revealed compression of missing daily IC dates before inference. Script corrected: HAC lag covariance uses calendar spacing with missing-date positions retained, and circular block bootstrap resamples 20-session calendar blocks preserving missing observations. Descriptive point estimates/quintile tables are unchanged, but CI/p-values/BH require rerun. Scope unchanged. Agent has not locally run the panel.


## RC-001 Part 2.1 — missingness diagnostic (2026-12-01)

- Part 2 outputs are incomplete in every variant and have fewer realized than scheduled rebalance dates. A bounded diagnostic was approved before performance interpretation.
- Source inspection found that `top50_panel.parquet` is PIT-membership-limited: it is built by joining PIT membership with daily bars. Securities outside TOP50 have no panel row even if they continue trading. Part 2 currently derives holding-period returns from this panel, so post-exit returns can be incorrectly marked missing.
- New diagnostic compares invalid held-security returns with the full `adjusted_daily_bars` SQLite source using the panel builder's TQBR/EQBR and adjusted-price selection rules.
- It reports scheduled signal dates, panel members/available bars/valid RV counts, missing current/previous source bars, valid source returns hidden by PIT panel boundaries, panel/source inconsistencies, and security-level contributors.
- It does not impute returns, repair portfolio paths, or calculate alternative performance metrics. User execution and empirical cause counts are pending.


## RC-001 Part 2 source-contract correction (2026-12-01)

- PIT TOP50 controls only formation-date eligibility.
- Full `adjusted_daily_bars` history supplies the 60-session formation RV and all holding-period returns, including after a held security exits TOP50.
- Source board/price priority mirrors the TOP50 builder: valid adjusted OHLC first, then TQBR, then EQBR.
- 2004 warm-up is retained for first 2005 formation windows; simulation begins on the PIT panel's first date.
- Genuine missing adjacent source prices remain invalid; no forward fill, gap bridging, or ex-post renormalization.
- Previous Part 2 performance results and Part 2.1 missingness report are pre-fix diagnostics only. Corrected full-data run and interpretation are pending.


## RC-001 Part 2 price marking and buy-and-hold correction (2026-12-02)

- Portfolio valuation carries the last valid adjusted close through sessions without a valid bar; marked return is zero on those sessions.
- When a bar resumes, the return captures the full move from the last observed close.
- Terminal disappearance proxy: last valid bar followed by at least 60 market sessions without a later valid bar before sample end; position marked to zero on the 60th missing session. This is not an authoritative delisting feed and may misclassify long unresolved suspensions.
- Missing rebalance signal preserves existing positions; before the first valid signal the portfolio remains in cash.
- Simulation tracks position market values/quantities, so weights drift within holding periods and reset only at rebalances.
- Turnover uses actual pre-rebalance weights including cash.
- Daily output records stale-price and inferred-delisting exposure.
- Synthetic tests added for price pauses/resumption, zero-recovery terminal disappearance, buy-and-hold drift, and missing-signal retention.
- Code is published; no run on local SQLite/Parquet data has been performed. Corrected user run remains pending.


## STAGE 06 — RC-001 Parts 1 and 2 reviewed; DM-002 handoff (2026-12-02)

### RC-001 Part 1
- Corrected calendar-preserving run: all nine past-RV/future-RV window combinations have positive mean daily cross-sectional Spearman ICs (~0.337–0.496), bootstrap confidence intervals above zero, and significant BH-adjusted p-values.
- Strong monotonic descriptive quintile ordering. For 60/60, top-future-RV-quintile frequency increases from 6.54% in past-RV Q1 to 47.57% in Q5.
- Evidence supports a strong cross-sectional relative-volatility ranking regularity. It does not yet establish a calibrated absolute forecast or model performance.

### RC-001 Part 2
- Corrected user-run report: all 27 portfolio variants have complete paths and 100% valid-day coverage.
- At H=20, baseline: CAGR 3.34%, vol 25.85%, MDD -79.91%; exclude highest-RV 20%, released capital in zero-yield cash: CAGR 4.68%, vol 18.81%, MDD -68.30%; exclude 40% into cash: CAGR 3.62%, vol 13.02%, MDD -52.07%.
- At H=60, baseline CAGR 2.02%, MDD -78.00%; exclude 20% into cash: CAGR 3.72%, MDD -66.50%.
- At H=5, 20% exclusion into cash reduces risk but also lowers CAGR. Redistribution does not show comparable drawdown improvement.
- Historical comparative support for risk filtering exists, strongest at H=20/60 with cash treatment. The metrics are not statistically compared, are gross of costs, use zero-yield cash, and do not validate a live allocation rule.
- The report's 171 inferred delistings rely on a 60-session no-later-quote proxy, not an official delisting source.

### Research-cycle decision
The user chose to complete DM-002, third in the first-priority sequence, before transitioning to model research. Do not automatically expand into the other approved hypotheses after DM-002.

DM-002 question: does unusual activity relative to an instrument's own history contain incremental information about future cross-sectional relative returns, beyond past relative returns and relevant volatility/size-liquidity controls?

Design proposal to prepare (not yet approved):
- PIT TOP50 formation universe.
- Value primary activity measure; raw Volume secondary diagnostic.
- Within-instrument historical normalization, likely robust median/MAD.
- Candidate horizons 5/20/60; two-sided primary test.
- Daily cross-sectional Spearman Rank IC and Q5-Q1 future relative-return spread.
- Incremental tests conditional on DM-001 past-relative-return signal and relevant volatility/size-liquidity controls.
- Calendar-aware HAC/block bootstrap and predeclared BH correction.
- No ML, portfolio simulation, parameter/threshold optimization, or trading rules.

Current state: waiting for formal DM-002 design proposal and user approval. Only after approval may implementation begin.


## DM-002 Part 1 — approved design and implementation (2026-12-02)

The user approved the DM-002 concept without modifications and authorized implementation of Part 1.

### Frozen statistical scope
- Formation universe is PIT TOP50 membership at date t. Future membership is not used.
- Load full adjusted history for the union of PIT constituents, including post-exit prices.
- Daily VALUE is aggregated additively across TQBR/EQBR. Adjusted close follows complete adjusted OHLC, then TQBR, then EQBR priority.
- Primary activity surprise is log(VALUE) relative to the preceding 60-session median and 1.4826 × MAD. Require at least 40 valid positive historical observations; exclude current date. Current non-positive VALUE, insufficient history, and zero/non-finite MAD produce missing signal.
- Future horizons 5/20/60; forward outcomes require adjacent log returns for every session t+1...t+H.
- Future relative return subtracts the matched outcome median in the activity-signal cohort.
- Controls: relative past returns 20/60/120/240, RV60, log mean VALUE60 using only dates before t.
- Daily cross-sectional OLS estimates activity's incremental coefficient. Predictors are standardized within date. Common complete-case feature cohort for regression; univariate IC/quintile analysis uses the wider activity-signal cohort.
- Primary mean coefficient inference: calendar-aware HAC lag H−1, no compression of missing dates, at least 30 valid daily estimates, BH across three horizons.
- Supporting Rank IC and Q5−Q1 have separate three-horizon BH families. Three broad periods are descriptive diagnostics.
- Raw VOLUME and 120-session activity normalization are deferred. No ML, portfolio simulation, threshold search, or trading rules.

### Code paths
- Design: docs/research/hypothesis_research/designs/DM002_PART1_DESIGN.md
- Package: scripts/experiments/dm002/part1/
- User run: python -m scripts.experiments.dm002.part1.run
- Synthetic tests: python -m unittest discover -s scripts/experiments/dm002/part1/tests -v

### Execution boundary
The implementation is published, but tests and the full-data experiment have not been executed by the assistant. User-side execution and pushed outputs are required before empirical interpretation. No claim of test success or empirical support is recorded.


## Model research transition — 2026-12-03

The first research cycle has been reviewed and the user approved transition to model research.

### Evidence status
- **DM-001:** preliminary in-sample cross-sectional relative-return association, concentrated in long formation windows. Paused by user decision; not validated out of sample, causal, alpha or economic value.
- **RC-001:** Part 1 shows strong cross-sectional past/future realized-volatility ranking association (nine positive BH-significant combinations; mean IC ~0.337–0.496). This is not yet a calibrated absolute forecast. Part 2 offers historical comparative support for excluding high-RV names and retaining released capital in zero-yield cash at selected horizons, but results are gross, not statistically compared, and not a live rule.
- **DM-002:** primary VALUE-surprise specification shows no convincing incremental activity information. Conditional beta, Rank IC and Q5-Q1 are insignificant for H=5/20/60. Exclude activity surprise from the initial core model features. Period sign reversal is descriptive only.

### Three-version model architecture process
The user approved the assistant's independent proposal as one of three independent versions. Canonical file:
`docs/research/models/MODEL_RESEARCH_ASSISTANT_PROPOSAL_V1.md`

Do not treat it as the default foundation. Claude must receive an independent task prompt that does not reveal this proposal; the user also prepares a separate version. Compare only after all three are ready. Either rebuild a consolidated architecture from the strongest elements or retain the three proposals with explicit priorities and reasons.

The assistant proposal separates:
- Relative Opportunity / Relative Strength (first priority).
- Risk State (first priority).
- Market Regime (second priority).
- Cross-Market Transmission (second priority).
- Capital Allocation (deferred downstream).

Proposed sequence: baseline A/B capabilities; incremental C/D context; combine only validated components and then perform separate economic validation. Candidate model ladder: simple baselines, OLS/Ridge/Elastic Net, then Gradient Boosting/Random Forest challengers. Validation requires chronological walk-forward, purge/embargo for overlapping outcomes, training-only transformations, PIT integrity, calendar-aware inference, baseline comparisons, coverage and temporal stability.

These are proposal elements, not final decisions. Target definitions, horizons, model count, split schedule, and integration strategy remain open until the three-version comparison and formal design approval.


## First-generation model architecture and RS selector test (2026-12-03)

The user-approved architecture is preserved in `docs/research/models/MODEL_RESEARCH_ARCHITECTURE_V1.md`. It is selector-first and staged:

1. Simple RS 240/60 selects TOP10; it only needs to be modestly better than random, not a standalone alpha source.
2. If RS survives, realized-volatility quintile controls sizing from 10% (Q1) to 0% (Q5), intermediate schedule monotonic, remainder cash.
3. If the first two layers survive, linear and nonlinear models forecast only the direction of change in each instrument's own realized volatility; sizing quintile shifts by one.
4. Last, Gradient Boosting with Decision Tree control provides a binary pass/veto; veto sets allocation to zero.

No dependent layer is built if its upstream prerequisite fails. Macro, cross-market, regime, GARCH, drawdown forecasts, and portfolio optimization are not first-pass requirements.

The proposed RS falsification design is `docs/research/models/RS_SELECTOR_FALSIFICATION_DESIGN_01.md` (awaiting user approval). It reuses DM-001's 240-session relative-return signal and 60-session forward relative-return target, selecting TOP10. Primary comparison is repeated equal-weight random TOP10 portfolios from the exact same date-specific PIT eligible cohort. Use calendar-aware dependence correction/block bootstrap for overlapping 60-session outcomes (block length at least 60 sessions). Diagnostics include equal-weight eligible cohort, bottom-10 and shuffled-score placebos, chronological stability, name concentration, and coverage asymmetry.

The success bar is deliberately modest: a small but credible positive selection advantage over random, not exceptional absolute returns or alpha. A positive but imprecise result is inconclusive; absence of credible positive advantage stops the RS branch. Historical evaluation is not fully independent because 240/60 was selected after inspecting prior results. Dividend/total-return coverage and terminal missing-outcome policy must be documented before implementation. No implementation is authorized until the user approves the design.


## RS selector falsification implementation (2026-12-03)

The user approved the RS 240/60 TOP10 falsification construction and explicitly authorized implementation, with a priority on runtime speed without sacrificing validity.

Canonical implementation:
- scripts/experiments/rs_selector/01_rs_selector_falsification.py
- scripts/experiments/rs_selector/tests/test_rs_selector_falsification.py
- scripts/experiments/rs_selector/README.md
- Design: docs/research/models/RS_SELECTOR_FALSIFICATION_DESIGN_01.md

Implementation uses a single adjusted-price load, vectorized 240/60 rolling calculations, pre-indexed date-specific PIT cohorts, exact finite-population random-TOP10 expectation and standard error when all future outcomes exist, and vectorized Monte Carlo only for dates with incomplete outcomes. HAC and 60-session circular block bootstrap preserve the source calendar; bootstrap batches bound memory. Diagnostics include bottom-10, equal-weight cohort/random baseline, shuffled-score equivalence to random selection, period stability, coverage asymmetry, name contribution and leave-one-name-out.

The adjusted dataset builder applies specified corporate-action price-scale adjustments but does not reinvest cash dividends. The output is not total return. Missing terminal/future outcomes remain missing and are not assigned zero.

Commits:
- Initial implementation: 00032492121f6866c83786cca80e97b5e19d5c2b
- Tie-break correction: f248cc5e411025e03fe71b038ff03d41fc5f86ff
- Report formatting/dependency correction: 2a81ccd5887f57df4ab56eb4e919f0a4ecc8e0c6
- Synthetic test sample-size correction: 896136b8696146c1f198e760a89a057af23990ce
- Leave-one-name-out diagnostic: 96e4573498b9c87bc5cbe7ff322cc3b99ec16521
- Leave-one-name-out summary hardening: db889441e42d055ba8ad404bb98f05e176dbe293

Execution remains pending. The assistant has not run tests or the experiment on the user's local datasets. Next step is user-side test + experiment execution, then push and review outputs. No downstream layer is authorized until RS evidence is reviewed.


## 2026-12-04 | RS selector long-dependence inference correction

The first user-run RS result was positive (+135.74 bp mean 60-session relative-return advantage), but its inference used HAC lag 59 and 60-session bootstrap blocks. That only covered the forward-outcome overlap and ignored the shared 240-session rolling formation history. The first run is therefore descriptive evidence only; its p-value and confidence interval are not accepted as confirmatory inference.

The user approved implementing the correction. The RS signal and target, PIT cohort, TOP10 selection, random benchmark, and raw daily observations are unchanged. The runner now uses:
- Primary HAC/Newey–West lag 299, corresponding to the 240-session formation plus 60-session forward-outcome information span.
- HAC sensitivity lags 59/119/239/299.
- Primary circular moving-block bootstrap length 300; sensitivity blocks 60/120/240/300.
- Chronological-period HAC summaries at all four lags.
- Fixed-offset 60-session sampled-origin diagnostic with HAC lag 4, because its 240-session formation windows still overlap across four sampled lags.
- A positive primary verdict requires both HAC p<0.05 at lag 299 and a positive lower bound of the 300-session block-bootstrap 95% interval.

New machine output: inference_sensitivity.csv. The design, README, runner and synthetic tests were updated. The corrected full-data run has not yet been executed by the assistant or the user. User must pull, run tests and rerun the experiment, then push updated outputs. Do not start volatility sizing / Layer 2 before reviewing the corrected inference. No new selector, feature, horizon, or parameter search was introduced.


## 2026-12-04 | Second RS inference review: HAC missing-date normalization

After the user pushed the 299-lag / 300-block rerun, code review found a second issue in the HAC implementation. The lag-j term averaged products only over available lagged pairs, then divided the long-run variance by the number of valid observations. With missing calendar dates this does not use a consistent denominator. The corrected estimator uses the sum of valid centered lagged products divided by the valid sample size, so the final variance of the sample mean has the appropriate normalization. The circular block-bootstrap code is unchanged by this defect.

Committed correction: HAC pair-product sum / n_valid; added a synthetic unit test with an explicit hand-calculated expected standard error. Updated README and design. The pushed report is marked provisional: its HAC SE/p-values must be recalculated; its 300-session bootstrap interval is unaffected by this specific code correction but the joint pass gate remains open. Latest user action: pull main, run the RS tests and full experiment, then push regenerated report and CSVs. No Layer 2 until review. Assistant has not run the local test suite or user's full data.


## 2026-12-04 — RS selector frozen; Layer 2 design proposed

- RS 240/60 TOP10 passed the agreed historical matched-random statistical gate and is now frozen by user decision. No further RS parameter mining or routine diagnostics.
- Main estimate: +135.7 bp mean 60-session forward relative-return advantage; HAC lag 299 p=0.000501; 300-session block-bootstrap 95% CI +53.4 to +207.4 bp. Coverage did not favor RS. Latest period weakened; name concentration is not fully ruled out.
- Interpret only as historical selector evidence in the liquidity-selected PIT TOP50 universe. Not a tradable alpha claim. No cash-dividend reinvestment, costs, slippage, capacity or live execution included; 240/60 selected after prior inspection.
- Layer 2 proposal: hold same RS TOP10; compare equal 10% weights with RV60 quintile weights Q1–Q5 = 10/7.5/5/2.5/0%, residual cash; add a randomized within-date weight-assignment control preserving cash share and weight multiset.
- Proposal document: `docs/research/models/LAYER2_RV_SIZING_FALSIFICATION_DESIGN_01.md`. It is not approved for implementation. Resolve rebalance offset, missing-RV handling and return/risk pass criterion before coding.
- ML remains deferred: first test simple RV sizing; only then consider own-volatility direction forecasting, followed later by a binary ML veto.
- Research Agent context is maintained in `pipeline`, not `biz`. Do not modify other agents' context or instructions.

## Layer 2 RV60 sizing — implementation checkpoint (2026-12-04)

RS 240/60 TOP10 is frozen. The approved next experiment tests incremental RV60 sizing without changing selector membership.

A: same RS TOP10 at 10% each. B: full-PIT TOP50 RV60 quintile weights Q1–Q5 = 10/7.5/5/2.5/0%, with residual cash. C: random permutations of B's exact date-specific weight multiset across the same ten names. Rebalance after the first valid RS TOP10 date and every 60 source sessions thereafter; hold quantities between rebalances. RV60 uses strict adjacent returns through the signal close. Missing RV60 retains 10% baseline weight and is flagged.

User decision: do not pre-fix a numeric risk/return compromise. Review actual risk-profile changes after the run and decide from evidence; this is exploratory, not confirmatory.

Implementation: `scripts/experiments/rs_rv_sizing/`. Six synthetic tests passed in the assistant's scratch environment. Full local-data execution remains pending. Portfolio marking reuses RC-001 pause/resumption and 60-session terminal-disappearance proxy. Adjusted prices do not reinvest cash dividends; costs/slippage/capacity are excluded.

No Layer 3/4 ML until Layer 2 results are reviewed.


## Layer 2 RV60 sizing — report aggregation defect (2026-12-04)

The user's full Layer 2 run reached stage 7/7 and failed while aggregating randomized-control metric summaries. Root cause: path_complete is boolean, but generic .agg() applied interpolated 5th/95th quantiles; NumPy cannot subtract booleans. This is a report-writer/type-selection defect, not evidence of failed portfolio simulation.

Fixed in run.py commit 9c8a3b2693d02800e3b1abf9ff06200d7f403b68: percentile summaries filter to numeric non-boolean columns; boolean metrics are written separately as true_count/n/true_share. Rerun the corrected package to regenerate a consistent artifact set. Assistant has not run the local test suite or full SQLite/Parquet experiment.


## Layer 2 RV60 sizing — empirical review (2026-12-04)

Full-history user-run outputs are pushed and reviewed. Canonical interpretation: `docs/research/models/results/rs_rv_sizing/LAYER2_REVIEW_01.md`.

A equal-weight frozen RS TOP10: CAGR 3.76%, annual vol 27.43%, MDD -74.56%, Sharpe 0.275, Calmar 0.0505. B RV60 sizing: CAGR 1.39%, annual vol 10.70%, MDD -46.57%, Sharpe 0.183, Calmar 0.0299; mean invested 40.88%, mean cash 59.12%. B suppresses volatility materially (-16.73 pp; bootstrap intervals B−A about -20.1 to -13.2 pp) and MDD magnitude (-28.0 pp vs A), but lowers realized CAGR and risk-adjusted ratios. Mean return difference inference is not significant (A−B HAC p=.201; block60/120 CIs include zero), so do not claim a statistically proven return penalty.

Matched random control C permutes the same date-specific B weight multiset across the same RS TOP10 names in 250 full-path draws. B realized vol is below all 250 controls (reported percentile 0.0%), supporting that the actual RV-to-weight mapping specifically reduces variance beyond cash-share/weight-multiset effects. However B CAGR percentile is 50.0%, Sharpe percentile 52.8%, and raw MDD percentile 34.8%; no demonstrated superiority in return, Sharpe or drawdown versus random assignment. B−mean-C daily-return HAC p=.934. These are exploratory finite-draw diagnostics, not confirmatory randomization p-values.

Layer 2 verdict: preserve as a static volatility-suppression baseline, not a validated or generally superior allocation strategy. Proceed to Layer 3 design proposal only: own-RV direction forecasting with one-quintile adjustment, evaluated against static B and no-skill/random direction controls, with emphasis on incremental risk/return efficiency rather than lower vol/cash alone. No implementation until approval; Layer 4 deferred. Gross adjusted prices omit cash dividend reinvestment, costs/slippage/financing/capacity; terminal zero-recovery after 60 source sessions without a later quote is a proxy. Assistant reviewed pushed outputs/code, not local rerun.


## Layer 3 implementation checkpoint (2026-12-04)

User approved implementation with primary economic comparator corrected to pure equal-weight RS TOP10 (10% each). Layer 2 B is not a success benchmark; it is a cash-heavy volatility-suppression baseline whose risk reduction does not establish capital efficiency. Package `scripts/experiments/rs_rv_direction/` separates data, targets, features, models, actions, portfolio, inference and orchestration. Forecast skill uses Brier vs fold prevalence, date-block inference and Holm; portfolio utility compares equal-weight RS against forecast-adjusted quintile sizing and exact datewise randomized permutation of dynamic weight assignments. Code committed; no local test or full dataset run has been executed by assistant.

## AUTHORITATIVE HANDOFF — Level 1 stock-picking pipeline (2026-12-04)

This section supersedes stale next-step statements elsewhere in this cumulative file when they conflict with the current active track. Research Agent context is owned exclusively by pipeline/llm_memory/research_agent/. Never write research-agent context, checkpoints, plans, or findings into biz or another agent's memory. biz is strategic/business context, not the research-agent notebook.

### Current approved track
- Level 1 Stock Picking: define and validate a model that ranks candidate securities / future relative outcomes. Level 2 Market Regime and Level 3 Sizing Orchestrator are separate downstream layers, not to be conflated with Level 1 stages.
- Stage 1 target contract and implementation are committed. User-run build reported 611,109 target rows (203,703 PIT rows × 3 horizons), horizons 5/20/60; status: 569,481 ok, 37,378 missing/invalid close in path, 4,250 horizon out of range. Outputs remain local/ignored.
- Stage 2 feature contract and implementation are committed; user reports the script passed. Ten ranked feature columns: five non-overlapping trailing return blocks (0–5, 5–20, 20–60, 60–120, 120–240), beta120 to lagged-PIT LOO benchmark, residual returns 0–20 and 20–240, sigma60 control, current PIT liquidity rank control. RS 240/60 is a separate reference output, not among the ten combined features.
- Feature choices: activity family excluded from v1 (DM-002 unsupported primary result); cross-sectional market context reserved for Level 2; movement magnitude × direction excluded as redundant; volatility is a control only, not a sizing/veto signal. Current PIT liquidity rank retained as control. All features ranked cross-sectionally within formation-date PIT TOP50. No gap bridging, forward fill, partial windows, or lookahead.
- Stage 3 Temporal Splits & Baselines is approved for implementation. Implement next, with calendar-date grouped splits; expanding train; intermediate OOS blocks; untouched final 10% lockbox; label maturity and purge based on each target horizon (5/20/60), not blindly purging 60 for every horizon. In forward-only walk-forward, do not add redundant blanket embargo on top of interval-overlap purging. Train labels must mature strictly before first test formation date. Keep final holdout unexposed to tuning.
- Baselines: frozen RS 240/60 TOP10; matched date-wise random TOP10 from same PIT cohort (250 reproducible draws); equal-weight PIT TOP50 as portfolio/context baseline. Keep individual-ranking metrics distinct from portfolio-level baselines. Do not treat 250 random draws as 250 independent market histories.
- Reconcile frozen RS protocol against canonical docs before implementation: formation and 60-session rebalance cadence; 240-session signal lookback and 60-session outcome. Preserve PIT cohort and full adjusted source history beyond membership exit.
- Stage 3 implementation should be modular, tested synthetically, and output manifests / compact docs; local full-data execution status must be stated honestly. No monolithic run.py.

### Current next action
Implement approved Level 1 Stage 3 temporal split manifest and baseline artifacts, after recording its design. Do not start a new hypothesis or revive rejected volatility/activity sizing.


## AUTHORITATIVE HANDOFF — Level 1 Stage 4 (2026-12-04)

This section supersedes prior "next action" text that says to design Stage 4 or prohibits model training. The user approved implementation and it is now committed.

Stage 4 canonical design: docs/research/models/LEVEL1_STAGE4_MODEL_TRAINING_DESIGN_01.md.

- Goal: test whether information families add value inside predictive models. Standalone feature IC is diagnostic only and never a feature admission gate.
- Tasks: A relative future return, B future cross-sectional percentile, C future TOP20 membership; horizons 5/20/60, all separate.
- Current Stage2 feature groups: past_returns (five blocks), cross_security (beta120 and two residual blocks), risk_control (sigma60), pit_liquidity (current PIT rank). Frozen RS 240/60 rank is not an ML input.
- Activity surprise remains excluded after DM-002 primary null. Richer PIT history, explicit panel context and movement-magnitude/directional features are deferred because they are not in the existing Stage2 artifact; do not add them post hoc.
- Model ladder: Ridge/regularized logistic and shallow histogram gradient boosting; no broad model or hyperparameter tournament.
- Include a constant no-skill baseline and score the frozen RS 240/60 rank as an external reference on the same complete-case dates. RS is never an ML input and is not a feature-level pass/fail hurdle.
- Persist paired date-level deltas for combined ML vs frozen RS, full vs family-ablation, and pairwise family models vs the better single-family model. Positive deltas always favor the richer specification.
- Order: family-only -> combined ten-feature model -> leave-one-family-out ablation -> six two-family nonlinear interaction tests.
- Same complete-case cohort across specifications, no imputation; fold-specific training only; horizon-specific target maturity from Stage3 windows.
- Metrics per formation date: A/B Spearman and top-10 target lift; C AP, ROC-AUC, log loss and top-10 precision.
- No standalone IC screening, significance claim, portfolio-path simulation or Level2/Level3 work in Stage4.
- Stage3 final 10% has already been inspected for baseline results. Treat it as a frozen model evaluation block, not untouched confirmation.
- User-local test/run pending. Commands and exact output paths are in research-agent/05_NEXT_STEPS.md.


## 2026-12-04 — EDA2 market-scale review (working research context)

Claude's read-only audit of existing EDA2 and Level2 artifacts found the strongest lead in persistent cross-sectional dispersion / movement scale, not directional breadth:
- Cross-sectional MAD ACF 0.55/0.47/0.32 at lags 1/5/20; std ACF 0.49/0.32/0.23.
- Median per-security absolute-return ACF 0.253 at lag 1; 97% reported BH-significant.
- Daily breadth ACF approximately zero (-0.012 to +0.019 over lags 1–20).
- Pooled median pairwise correlation ~0.24–0.25 is not evidence of dynamic systemic dependence.
- Level2 Breadth × Dispersion test of subsequent PIT TOP50 mean returns is null after correction (omnibus Holm p~0.92; pairwise none pass). It did not test future scale, tail risk, dynamic correlation or selector quality.

Interpretation: persistent scale is a credible object for further research, but neither a discrete Stress/Normal regime nor a predictive market-state classifier has been demonstrated. Continuous volatility clustering remains a plausible explanation. MAD dispersion must not be equated automatically with systemic risk. RC-001 Part 1 is cross-sectional instrument ranking, not panel-level stress forecasting.

Working hypothesis: investigate a continuous Market Risk State based on movement scale; treat systemic dependence as a separate dimension. Next research question: does current panel scale predict future panel scale versus simple baselines? Then examine time-varying dependence. Only consider discrete labels if evidence warrants them. No code, new calculations, or implementation approved by this review.

Caveats: Claude's review was read-only; EDA2 blocks 1,2,5–7 were available only through the compilation. Level2 report lacks run metadata, so figures are accepted as written but execution provenance remains unverified. `06_LEVEL2_REGIME_IMPLEMENTATION.md` is stale relative to design 01. RC001 Part 2 diagnostic is superseded due to PIT-limited price source; do not rely on its CAGR/MDD figures absent corrected run.


## 2026-12-04 — Level 2 direction proposal: binary equal-weight panel direction

The user chose a simpler alternative to the Market Risk State proposal for the next research step: train a model to predict whether the equal-weight PIT TOP50 panel will have a positive or non-positive forward return. Horizons 5/20/60 are separate candidate tasks. If a robust OOS signal exists, test a strict 100% / 0% exposure rule (up / non-up); if not, close the direction-prediction branch and move to portfolio evaluation of the supported Level 1 RS Ridge selector. This is a proposed research path, not evidence that the target is predictable or that binary allocation is economically useful.

Methodological requirements: chronological walk-forward, horizon-specific label maturity and overlap purging, PIT integrity, training-only transformations, constant-prevalence and simple-model baselines, probability metrics/calibration as well as directional metrics, predeclared P(up)>0.5 action threshold, and explicit treatment of cash return, costs, execution timing and panel missingness. No implementation or run authorized today; user plans to build tomorrow after design is frozen.

The previous Market Risk State / MAD persistence idea is superseded as the immediate Level 2 direction, but remains historical research context, not a validated regime model.



## AUTHORITATIVE UPDATE — Panel-direction model feature governance (2026-12-05)

This supersedes the earlier panel-direction proposal's implicit emphasis on momentum and its suggestion that boosting is only a challenger.

- Feature universe: not EDA-only. EDA-derived candidates are included where relevant, while principled candidates may also be proposed from mathematical/statistical structure or explicit mechanisms. EDA is evidence, not an exhaustive catalogue of possible predictors.
- Equal treatment: no feature family has an automatic privilege. Momentum is neither banned nor presumed useful; it must be justified and evaluated as one candidate, with no appeal to trader folklore.
- Provenance: every feature/family must state rationale and source class (EDA evidence, mathematical/statistical structure, or explicit economic/mechanistic hypothesis). Avoid uncontrolled feature fishing; freeze candidate pool and evaluation plan before outcome inspection and account for multiplicity/selection.
- Model candidates: regularized logistic and a bounded gradient-boosting model are co-equal primary candidates, not champion/challenger. Same information set, temporal folds, baselines, metrics and inference gate.
- Statistical gate precedes economic evaluation. No standalone classifier economic backtest. If gate passes, test full orchestrated system: Level-1 RS Ridge selector signal gated by panel-direction exposure 100%/0%, with execution timing, turnover, cash yield and costs, and comparison against whole-system baselines.
- If statistical gate fails, close direction branch and proceed to portfolio evaluation of supported RS Ridge selector; do not invent replacement regimes.
- This governance does not yet freeze an actual feature pool or authorize implementation.


## Active project — Panel Direction tool (2026-12-06)

Purpose: provide a statistically validated direction forecast to the portfolio agent, not a standalone trading strategy or execution system.

Approved research contract:
- Target: sign of forward equal-weight return of the formation-date PIT TOP50 cohort, fixed at signal date, horizons 5/20/60 as separate tasks.
- Adjusted prices only. Dividend reinvestment / total-return incompleteness is an explicit limitation.
- Feature pool: R(0,5), R(5,20), R(20,60), R(60,120), DD240, B20, S_xs, V60, V20/60, DownShare60, QS20, rho60. B20/DD240/DownShare60/QS20/rho60 are challengers; rho60 must pass synthetic estimator validation.
- Feature space is EDA-informed but not EDA-exclusive. No family has privilege; no trader folklore; each feature has an explicit definition and rationale.
- Regularized Logistic Regression and Gradient Boosting are co-equal primary candidates.
- Chronological walk-forward, horizon-specific label maturity/purge, train-only transformations, Brier Skill primary metric, log loss/calibration and directional diagnostics; dependence-aware inference and multiplicity correction.
- Statistical gate before any economic evaluation. If it passes, economics are tested only on the complete frozen RS Ridge TOP10 × panel-direction × exposure orchestrator.
- If no statistically robust signal, close this branch and proceed to portfolio evaluation of the supported RS Ridge selector.
- No shadow-prospective phase: this is a tool for the portfolio agent, not a standalone trading model.
- Near the end of implementation, before freezing the final tool output contract, build runtime monitoring for input health, feature drift, prediction drift, matured-label performance/calibration degradation, stale artifacts and overall tool health. Distinguish unavailable evidence from observed degradation.
- Assistant authors and commits code. User runs locally after git pull, pushes human-readable reports, and Research Agent reviews those docs. Raw machine outputs remain local.
- Do not repeat the broad dataset inventory. Fix concrete data bugs if they arise.

Stage 1/2 code is published under `scripts/experiments/panel_direction/`; user-run and report review are pending.


## Panel-direction Stage 5 — final result (2026-12-06)

The frozen panel-direction model family produced 98,124 OOS predictions across 36 model/specification/horizon comparisons. None cleared the predeclared statistical gate. All Holm-adjusted primary p-values were 1.0; the best Brier Skill was only +0.00075 (Logistic Regression, Core+B20, H=5), with a negative HAC lower bound, raw p=0.46535 and improvement in only 2/5 folds. All other candidates had negative Brier Skill. The branch is closed; do not tune or expand it post hoc. This is a null result for the frozen design, not proof that all market-direction information is impossible.

The approved fallback is portfolio evaluation of the supported Level 1 Target B + Ridge H=20 selector. Design that evaluation separately before any run; include realistic execution timing, turnover, transaction costs, cash yield and appropriate benchmarks. No portfolio result is established by the selector's ranking inference alone.

The Stage 5 report initially listed HAC sensitivity lags as 59/119/239 due to a duplicate primary lag in metadata. The frozen design's actual sensitivities are 119/239, with primary lag 59. Code and regression test were corrected in commits ff642ab247994d0f8743147b1cde7dbc519c7e25 and 158564a550b928674b8fb423cd45f803d7df613b. Primary test statistics and gate outcome are unchanged; regenerate the report after pulling the fix.


## 2026-12-06 — Trend × Volatility Gate
One final regime hypothesis is approved for statistical testing only: Risk-on iff trailing 20-session compounded daily PIT panel return is positive and Stage 1/2 V20/V60 is at or below its prior-756-session 80th percentile. Test H=20 forward return of the fixed formation-date PIT TOP50 cohort. Use HAC lag 59, circular block bootstrap 60/120/240, four chronological stability periods and leave-one-period-out checks. No portfolio test or trading rule is included. See `docs/research/models/TREND_VOLATILITY_GATE_DESIGN_01.md`. The panel-direction ML branch remains closed.


## Trend × Volatility Gate — final result (2026-12-06)

The frozen H20 conditional-return test did not establish a Risk-on advantage. Risk-on n=1,007; Risk-off n=1,119; mean difference +0.00616950, but HAC(59) 95% CI [-0.00860159, +0.02094060] and one-sided p=0.20649981. Circular block-bootstrap 95% intervals for block lengths 60/120/240 all cross zero. The first chronological period had no usable observations, the second was underpopulated (34/19), the third-period difference was negative, and the fourth was positive. Leaving out the fourth period makes the aggregate difference negative (-0.00140664). The predeclared statistical gate fails. Close this exact rule; do not rescue it with HMM/PCA, alternate thresholds, or post-hoc period selection. This does not prove all possible regime information is useless. Keep Target B + Ridge H20 as an analytical selector; next design a separate Ridge-only portfolio evaluation with execution, turnover, costs, cash yield, benchmarks and risk metrics before any simulation.
