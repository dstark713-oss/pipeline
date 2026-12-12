# Claude C1 — daily cross-market association design

**Status:** approved design; extended implementation committed, local unit tests and SQLite run pending.  
**Scope:** Stage 1, item 2. This is a narrow daily-data association study, not a full cross-market network, causal identification, or the Stage 2 economic-relations program.

## Research question

Do the latest available daily changes in selected external markets show a stable time-series association with subsequent returns of IMOEX or RGBI?

The study first observes the data relationship without fitting a predictive model or inventing a threshold rule. Ridge is a later Stage B question, not part of this experiment.

## Predefined pairs and features

| Target | External predictor | Predictor definition |
|---|---|---|
| IMOEX | S&P 500 | Latest available daily log return |
| IMOEX | VIX | Latest available daily log change in VIX |
| RGBI | CNY/RUB | Latest available daily log return |

Nasdaq 100 is excluded from the primary family. It may replace S&P 500 only in a separately declared robustness check, not be added to the base predictor set. Oil and Copper remain in the separately approved Stage 2/user H5 work; they are not added ad hoc to C1.

For decision date D, every feature must come from an observation dated strictly before D. Use the latest available observation for each predictor and retain its source date and calendar age. No intraday interpretation is permitted. No arbitrary stale-observation cutoff is introduced after seeing the results.

## Targets and horizons

For target instrument j and horizon H:

\[
Y_{j,t,H}=\sum_{k=1}^{H} r_{j,t+k}
\]

where returns are consecutive usable daily log returns after decision date D. H1 and H5 are primary; H20 is secondary. A target is invalid if its forward path crosses a continuity break or contains an invalid return.

Repeated decision dates that point to the same target close are deduplicated, retaining the first decision state after a new target close. The observation unit is a target-instrument time series, not a cross-sectional asset ranking.

## Stage A — association, no ML

Primary statistic: time-series Spearman rank correlation between each external predictor and the corresponding future cumulative target return.

Primary confirmatory family contains exactly six tests:

1. S&P 500 → IMOEX, H1
2. S&P 500 → IMOEX, H5
3. VIX → IMOEX, H1
4. VIX → IMOEX, H5
5. CNY/RUB → RGBI, H1
6. CNY/RUB → RGBI, H5

Report rho, sample size, dates, 95% percentile circular moving-block bootstrap interval, raw two-sided p-value from the centered bootstrap distribution (bootstrap rho minus observed rho, plus-one correction), and Holm-adjusted p-value. Use 9,999 bootstrap repetitions, 40 consecutive target observations per circular block, base seed 29; each test uses deterministic seed = base seed + horizon + predictor-ID length. The six-test family size remains six if a test is unavailable.

H20 is secondary and descriptive; it does not enter the six-test confirmatory family.

No direction is imposed in advance. Tests are two-sided. No thresholds, bins, cutoffs, or trading rules are optimized. Conditional-group tables may be added only as descriptive diagnostics and must not become a second unadjusted confirmatory family.

## Temporal stability

For each pair/horizon, report calendar-year association estimates where sample size permits, expanding-prefix estimates by year, and the latest rolling five-year estimate. These are stability diagnostics, not additional independent hypothesis tests. A full-sample correlation is descriptive evidence and must not be described as proof of out-of-sample predictive value.

## Inference and interpretation

Future H5/H20 labels overlap in time. They are retained for the association estimate; uncertainty is estimated by resampling contiguous 40-observation time blocks, not IID rows. The report must disclose the overlap and bootstrap resolution. No causal claim is allowed.

A Spearman result detects monotonic association only. A weak/zero Spearman estimate does not rule out non-monotonic dependence. Conversely, a nonzero association does not establish incremental value beyond the target's own history.

## Own-history diagnostics (non-confirmatory)

For context, calculate simple time-series Spearman ICs between the target instrument's own latest daily return and trailing cumulative returns over 5 and 20 observations, versus future H1/H5/H20 returns. These are descriptive diagnostics only: no p-value family, no model fit, no threshold selection, and no claim of incremental information. The implementation writes them separately to own_history_diagnostics.csv. They help distinguish an external association from ordinary own-series persistence but do not replace Stage B's matched OOS comparison.

## Stage B — separate later gate

Only after Stage A is reviewed may the project specify the Ridge comparison:
- own-history-only Ridge;
- extended Ridge with the predefined external predictors;
- simple zero and historical-mean baselines;
- chronological OOS evaluation, identical matched rows, and purging of training targets whose forward interval overlaps the test boundary.

Stage B is not authorized by a positive in-sample association alone. Its exact features, training protocol, metrics, and decision thresholds require a separate frozen design.

## Data feasibility boundary

Use the existing processed SQLite database and canonical decision panel. Load only the five relevant series (IMOEX, RGBI, S&P 500, VIX, CNY/RUB) for this hypothesis-specific check. Verify the processing version and decision-panel fingerprint using the existing loaders. Do not repeat the general dataset audit.

The single implementation entry point builds the targeted panel, checks strict-prior feature dates and target continuity, computes Stage A statistics, and writes compact outputs/report in one pass. No broad audit sprint and no model training are part of this run.


## Implementation entry point

- Script: `scripts/global_macro_research/c1_association.py`
- Pure-function tests: `scripts/global_macro_research/tests/test_c1_association.py`
- Run instructions: `scripts/global_macro_research/README.md`
- Default local output directory: `data/gm_dataset/c1_association/`
- Generated report: `docs/research/global_macro_trading/reports/stage1_c1_association_report.md`

The implementation is committed but not yet run against the user's local SQLite databases. A reduced-repetition smoke run is for plumbing only; preregistered inference requires the default 9,999 repetitions.


## Stage A stability extension — predeclared historical regime diagnostics (2026-12-13)

The user raised a specific economic concern: a strong full-history association between US technology/AI-era markets and IMOEX may be an artifact of older history and may have weakened or disappeared after Russia's 2022 regime break. This is a hypothesis to test, not an accepted explanation.

### Highest-priority diagnostic: calendar-year stability

For every predefined external pair and H1/H5/H20, report each calendar year's N and Spearman rho. Display the sequence chronologically and explicitly flag years with insufficient observations. The main question is whether the sign and magnitude persist, not whether every individual year has a small p-value. Add uncertainty intervals only where the within-year sample supports them; do not treat annual estimates as independent replications.

### Fixed historical cut points

Report pre/post association estimates and the difference in rho around these dates, with the exact cutoff convention documented:
- 2022-01-01: calendar post-2021 split;
- 2022-02-24: Russia's full-scale invasion / major geopolitical regime break;
- 2022-11-30: public ChatGPT launch, a more defensible start marker for the generative-AI adoption shock than GPT-4o;
- 2024-05-13: GPT-4o announcement;
- 2026-06-30: Claude Sonnet 5 launch.

The 2022-01-01 and 2022-02-24 splits are related diagnostics, not independent causal experiments. The AI launch dates are exploratory event boundaries. They must not be interpreted as identifying an AI-caused market effect. Sonnet 5 has a short post-event sample and is likely underpowered; show N and label the estimate accordingly rather than forcing a significance conclusion.

### Bootstrap and missing-observation robustness

The existing bootstrap currently receives arrays after invalid rows have been removed. This can make a nominal 40-row block bridge calendar gaps. Correct this before interpreting its intervals: resample contiguous positions on the full ordered target-observation timeline while retaining the original missingness mask, and calculate each replicate's Spearman rho on the valid pairs within the sampled blocks. Report the effective valid N distribution across replicates.

Repeat the fixed-boundary and full-sample inference with block lengths 20, 40 and 60. The 40-observation result remains primary; 20/60 are sensitivity checks, not a basis for selecting the most favorable result. Keep the six-test Holm family fixed for the primary H1/H5 full-sample tests. Regime-split and annual results are exploratory diagnostics and must be clearly separated from confirmatory claims.

### Interpretation gate

A historical association is not evidence that AI caused it. The relevant finding for C1 is whether the external-to-Russian-market association is stable, attenuates, reverses, or disappears across regimes. Economic interpretation must consider 2022 market segmentation, sanctions/capital controls, index composition, oil/FX/rates and domestic policy as competing explanations. Do not add these variables to C1 post hoc; they belong to separately approved hypotheses.

No Ridge or nonlinear model is authorized by this extension. Stage B remains deferred until the Stage A stability results are reviewed.


## Implemented output contract (2026-12-13)

The implementation now writes:
- association_results.csv: full-sample estimates, primary Holm family, predictor-age median/p90/max, bootstrap valid count and effective-N distribution;
- temporal_stability.csv: calendar-year estimates for every pair/horizon (including low-N years), expanding prefixes and latest rolling five-year diagnostics;
- regime_stability.csv: pre/post estimates and post-minus-pre rho differences at all five frozen cutoffs, with block lengths 20/40/60;
- bootstrap_sensitivity.csv: full-sample estimates for block lengths 20/40/60;
- own_history_diagnostics.csv, c1_panel.csv, and run_metadata.json.

For bootstrap inference, blocks are sampled from the complete ordered target timeline within the relevant full sample or regime. The original validity mask is applied after block sampling. For pre-cutoff regimes, the timeline includes all decision rows before the cutoff, while a row is valid only if its complete forward target interval ends strictly before the cutoff. For post-cutoff regimes, the timeline includes decision rows on/after the cutoff. Invalid rows are retained as masked positions, not removed before resampling.

The report displays the annual estimates directly and flags annual N below 30. The post-minus-pre event comparisons are exploratory, use independent within-regime block resampling, and are not causal estimates. No Stage B model is run.

**Implementation status:** code, tests, and run instructions are committed. This is not evidence that local tests or the user's SQLite experiment have passed; those remain pending a user-side run.
