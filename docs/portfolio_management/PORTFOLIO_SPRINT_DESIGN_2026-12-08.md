# Portfolio Agent — quantitative hypothesis checks (2026-12-08)

**Status:** User-approved design, 2026-12-08. Ridge OOS artifact audit passed. Current authorized work: implement and run the residual hypothesis test for 1A only. No other hypothesis test or portfolio action is authorized in this step.

## Decision rule

Only hypotheses with a measurable, point-in-time observable and a falsifiable quantitative outcome remain in the sprint. Economic stories without an identifiable variable, sample, outcome and rejection rule are excluded rather than converted into vague monitoring tasks.

The user's accepted items are retained as 1A, 1B, 2A. 1C and 2B remain rejected. CNRU is assessed separately below.

## 1A — Does RS/Ridge agreement add selection information?

**Question.** On dates where historical out-of-sample Ridge H20 predictions and the frozen RS 240/60 ranking coexist, do names ranked in the TOP10 by both methods subsequently outperform names selected by only one method?

**Mechanism.** Agreement between two differently constructed selectors may indicate a stronger common cross-sectional opportunity. The claim is incremental information from agreement, not that either score is an expected return.

**Sample and signal.**
- PIT TOP50 constituents only, at each formation date.
- RS: frozen 240-session relative-strength definition; no window/threshold search.
- Ridge: existing historical OOS H20 predictions only. Never use in-sample fitted predictions or today's refitted model as historical evidence.
- Partition each date into four mutually exclusive groups: RS TOP10 ∩ Ridge TOP10; RS-only TOP10; Ridge-only TOP10; neither.
- If the raw per-security OOS Ridge prediction artifact cannot be located and joined to the historical PIT panel without lookahead, mark 1A blocked and stop. Do not retrain Ridge or substitute in-sample scores.

**Outcome and comparisons.**
- Primary outcome: H20 future relative log return, instrument return minus the same-date eligible cohort median, using the existing Target B definition if it is exactly reproducible from the stored panel.
- Primary contrasts: BOTH minus RS-only, and BOTH minus Ridge-only, calculated date-by-date. Report the intersection sample size and coverage; do not silently compare unequal date sets.
- Secondary: H20 Rank IC and top-decile lift for the four groups; descriptive H5 only if the existing label is available without redefining the experiment.
- Benchmark: the two single-model groups and the date-matched eligible cohort. No synthetic composite score or new ranking is created.

**Inference and controls.**
- Use paired date-level contrasts with HAC/Newey–West and circular block bootstrap. Preserve the full market-session calendar and account for overlapping H20 outcomes and signal history.
- Chronological folds only; report every fold and broad period. No random row split.
- Control descriptively for cohort size and missing outcomes. Do not add a large regression specification or a new factor model in this first pass.

**Pass / reject.**
- Support requires BOTH to beat each single-model group on the primary H20 contrast, with positive dependence-aware uncertainty bounds, directionally consistent chronological folds, and adequate coverage.
- Reject incremental value if the intersection fails to beat either single-model group, the effect is concentrated in one period, or it disappears under matched-date coverage.
- Inconclusive if OOS predictions or adequate intersection coverage are unavailable.

**Hard boundary.** Ridge OOS history currently ends 2024-10-10 and is stale relative to today's signal. This test can establish historical incremental information only; it cannot validate current 2026 performance or recalibrate Ridge.

## 1B — Does rank movement add information beyond current rank?

**Question.** Among securities with comparable current RS 240/60 ranks, does a recent improvement in rank identify stronger subsequent relative returns than the current rank alone?

**Mechanism.** A security moving up the cross-section may be experiencing a broadening/improving demand or price trend not fully captured by its current rank level. This is a narrow test of rank movement, not a search across ranking variants.

**Sample and signal.**
- Same daily PIT TOP50 panel and frozen RS 240/60 definition.
- Rank displacement = rank at t−5 sessions minus rank at t; positive values mean improvement. Use one fixed 5-session change only.
- Main comparison: within the same current-rank band, compare improving, stable and deteriorating names. Predefine bands as current TOP10, ranks 11–25, and 26–50; exclude unavailable ranks rather than backfilling.
- TOP10 entry/exit and five-session TOP10 persistence are descriptive transition diagnostics, not separate optimization targets.

**Outcome and benchmark.**
- Primary outcome: H20 future relative log return against the same-date PIT cohort median.
- Secondary outcome: H5 future relative log return, reported separately and not used to select the preferred horizon.
- Compare rank-movement groups against the current-rank-only baseline. Estimate the incremental effect of rank displacement after conditioning on current rank band; do not build a new predictive model.

**Inference and controls.**
- Date-level paired contrasts; HAC/block bootstrap with overlapping outcomes handled.
- Chronological folds and broad-period stability.
- Report turnover/transition frequency and coverage. No trading PnL claim: execution costs and portfolio construction are outside this first selector-information test.

**Pass / reject.**
- Support requires improving ranks to outperform stable/deteriorating ranks within current-rank bands, with a positive dependence-aware primary H20 contrast and consistent direction across folds.
- Reject if movement adds no information after current rank is held comparable, or if the effect is driven only by boundary churn / missingness.
- Inconclusive if rank histories cannot be reconstructed point-in-time.

**Scope restraint.** No alternative displacement windows, thresholds, score transformations, or Ridge-rank variants in this pass. If this one defined mechanism fails, close it rather than slicing the data again.

## 2A — Does the PIT TOP50 market panel mean-revert after broad selloffs?

**Question.** After an unusually weak broad-market move, does the same point-in-time TOP50 panel exhibit a statistically and economically distinct forward return distribution versus ordinary and continuing-weakness states?

**Mechanism.** Broad liquidation or temporary risk-premium overshoot may create short-horizon reversal. The competing explanation is continuation: a sharp fall may signal deteriorating information and further losses. The test must distinguish these mechanisms rather than assume a rebound.

**Panel construction.**
- Use only the existing adjusted daily return panel and PIT TOP50 membership.
- Construct a daily equal-weight panel return from securities eligible at the start of that session, with explicit minimum cross-sectional coverage fixed before execution. Do not use today's TOP50 retrospectively.
- Formation state: trailing 5-session and 20-session cumulative panel returns. Define an extreme selloff as the bottom decile of the expanding historical distribution available at t; use a minimum warm-up history. No full-sample quantile thresholds.
- Keep 5-session and 20-session formation states as two predeclared state definitions, not a grid of many windows.

**Outcome and comparisons.**
- Primary horizon: forward 5-session panel return after the 5-session selloff state.
- Secondary horizon: forward 20-session panel return after the 20-session selloff state.
- Compare extreme-selloff observations with (a) the unconditional distribution and (b) non-extreme negative-return observations, to separate reversal from ordinary drift.
- Report mean, median, probability of positive return, lower-tail quantiles and downside frequency. Report continuation and rebound outcomes separately.
- This is a market-state test, not yet a tradable strategy or evidence of excess return over SBMM; SBMM is not present in the equity panel and must not be synthetically fabricated.

**Inference and controls.**
- Use event episodes with a predeclared cooldown so one prolonged selloff is not counted as many independent events; also report full daily conditional estimates with HAC/block bootstrap.
- Preserve calendar gaps and changing PIT membership. Report event count, cohort coverage and subperiod results.
- Sensitivity is limited to the predeclared expanding bottom-decile threshold and the two stated horizons. No threshold fishing.

**Pass / reject.**
- Support a rebound mechanism only if the conditional forward distribution is better than both comparison groups, including a positive primary return contrast with dependence-aware uncertainty and no single-period domination.
- Reject if the extreme-selloff state does not outperform ordinary negative states, or if apparent rebound is explained by coverage/composition changes.
- Inconclusive if independent event count or cross-sectional coverage is insufficient.

## CNRU — tender-offer success probability

**Quantitative disposition: exclude from the quantitative hypothesis sprint.**

The known offer mechanics permit deterministic arithmetic: the minimum is 50% plus one share; the two disclosed new holders together own 43.38%, leaving 6.62 percentage points to be tendered by other holders if both participate. Existing work also calculates the break-even success probability under three failure-price scenarios.

But these facts do not identify the probability that either large holder will tender. There is one live event, no disclosed binding tender commitments in the reviewed public evidence, and no defensible historical reference sample of comparable offers with comparable ownership/terms from which to estimate a calibrated probability. A scenario table is not a probability model.

Therefore:
- Do not fit a statistical model, assign a success probability, or treat board recommendation as a proxy for tender commitment.
- Do not spend the sprint on a pseudo-quantitative event score.
- Keep CNRU only as a factual event-monitor item. Reopen quantitative assessment only if new public share-count/commitment data create a measurable threshold variable. If such data never appear, the event hypothesis is discarded from research.

## 1C and 2B

Remain rejected by the user's decision. Do not revive them under renamed specifications.

## Tool gate and execution order

**No new tool, model, data vendor or Ridge retraining is required for the proposed checks.** Use existing PIT TOP50 adjusted panel and existing historical research artifacts.

1. Historical per-security OOS Ridge prediction audit: **PASS**, user-run report committed at `docs/portfolio_management/ridge_oos_audit_2026-12-08.md`.
   - 88,880 Ridge H20 OOS rows, 1,904 signal dates, 116 securities, wf1–wf4, 2016-01-13 through 2024-10-10.
   - No duplicate prediction keys, no rows outside declared test windows, and 0 missing exact-date RS joins. The 23,611 final_lockbox rows remain excluded.
2. Current task: run the residual 1A hypothesis test using `python scripts/portfolio/test_ridge_1a.py`.
   - Unit tests: `python -m unittest scripts.portfolio.test_ridge_1a_unit -v`.
   - Output: `docs/portfolio_management/ridge_1a_hypothesis_test_2026-12-08.md`.
   - The runner reconstructs Target B percentiles and verifies them against Stage 4 labels; the primary economic outcome is H20 relative log return against the full valid PIT TOP50 cohort median.
   - Both selectors are ranked inside the common complete-case OOS cohort. The test reports BOTH, RS-only, Ridge-only and neither, with the two predeclared paired contrasts.
   - Inference uses Newey–West with 20-session lags and circular 20-session block bootstrap separately within each chronological fold.
3. User runs the unit tests and hypothesis runner, then pushes the Markdown result for review. Do not start 2A or 1B before reviewing the 1A result. Do not use final_lockbox as OOS evidence.
4. No Ridge retraining, refit or model changes are part of this test. If the run is blocked by data/schema mismatches, diagnose only the minimum issue within `scripts/portfolio/` and `docs/portfolio_management/`; do not expand scope.

No completed RS validation is rerun. No current Ridge model/folds/features/OOS are modified. No portfolio backtest, position sizing or allocation is part of these tests. The normal sprint target is approximately two hours; if a check cannot be completed and interpreted within that budget, report the blocker and stop rather than expand the pipeline.

## Approval boundary

The design is approved. The current execution gate is limited to the historical Ridge OOS prediction audit for 1A. The user will run/push the audit result for review before any residual 1A test. 2A and 1B remain approved hypotheses but are not part of this current run. Any portfolio construction or sizing remains a separate user-approval gate.
