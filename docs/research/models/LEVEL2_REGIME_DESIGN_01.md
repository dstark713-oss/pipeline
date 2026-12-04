# Level 2 — Breadth × Dispersion Regime Research

**Status:** approved design and implementation, 2026-12-04. Empirical execution pending the user's local run.  
**Parent:** Level 1 Stage 5 selector inference.  
**Scope:** quantitative panel regime only. No macroeconomic indicators, fundamentals, trader technical indicators, selector changes, sizing, or portfolio test.

## 1. Research question

Does the relative predictive ranking quality of the frozen **Target B + Ridge H20** selector versus the frozen **RS 240/60** benchmark change across predeclared states of the PIT TOP50 cross-section?

The endpoint is not a return forecast or portfolio P&L. For each OOS formation date:

\[
\Delta_t =
Top10Lift^{Ridge}_{t} - Top10Lift^{RS}_{t}
\]

Both selectors must be evaluated on the same formation date and the same Stage 4 complete-case candidate cohort. Positive values favor Ridge.

Only wf1–wf4 are confirmatory. final_lockbox is excluded because its period was already inspected during the Level 1 baseline review.

## 2. Frozen regime classifier

The regime describes the cross-sectional state of the PIT panel. It is not a trading signal.

### Breadth

For each date, calculate the share of PIT TOP50 constituents with positive and negative adjacent-session adjusted returns:

\[
BreadthRaw_t = PositiveShare_t - NegativeShare_t
\]

Smooth it with a trailing 20-session arithmetic mean:

\[
B_t = Mean_{20}(BreadthRaw_t)
\]

B_t > 0 is positive breadth; otherwise breadth is non-positive.

### Dispersion

For each date, calculate cross-sectional MAD around the daily median return:

\[
MAD_t = Median_i\left(|r_{i,t} - Median_j(r_{j,t})|\right)
\]

Smooth with a trailing 20-session median:

\[
D_t = Median_{20}(MAD_t)
\]

The high/low threshold is the median of the previous 240 valid smoothed-dispersion observations:

\[
D^*_t = Median(D_{t-240}, \ldots, D_{t-1})
\]

The current observation is strictly excluded. D_t > D*_t is high dispersion; otherwise low dispersion.

### Four states

1. Positive breadth / high dispersion.
2. Positive breadth / low dispersion.
3. Non-positive breadth / high dispersion.
4. Non-positive breadth / low dispersion.

No state is assigned during warm-up or when required inputs are unavailable. All returns use adjacent sessions on the existing source calendar. The existing adjusted-price SQLite database is read-only; the PIT panel and database are not rebuilt or modified.

No threshold is tuned against selector outcomes.

## 3. Primary inference

Fit the date-level factorial regression:

\[
\Delta_t = \alpha + \beta_B B^{(binary)}_t
+ \beta_D D^{(binary)}_t
+ \beta_I(B^{(binary)}_t D^{(binary)}_t) + \epsilon_t
\]

The primary omnibus null is:

\[
H_0: \beta_B = \beta_D = \beta_I = 0
\]

Use a joint HAC/Newey–West Wald test with Bartlett kernel and lag 299. This is the single primary heterogeneity test (3 degrees of freedom).

### Predeclared contrasts

Report three interpretable contrasts with Holm correction across this family:

- Breadth effect: average positive-breadth selector advantage minus average non-positive-breadth advantage.
- Dispersion effect: average high-dispersion advantage minus average low-dispersion advantage.
- Interaction: difference-in-differences between breadth and dispersion effects.

Contrasts are secondary and should be interpreted only when the omnibus heterogeneity test and minimum sample gate pass.

### Conditional regime estimates

For each of the four states, report:
- number of OOS dates;
- mean and median paired delta;
- HAC 95% confidence interval and raw p-value;
- Holm-adjusted p-value across four regime mean tests;
- counts by OOS fold.

The conditional mean HAC estimator retains the full chronological OOS sequence and uses a regime indicator in the influence series. It does not compress non-contiguous dates into an artificial consecutive sample.

Do not infer that two regimes differ merely because one regime's mean is significant and another's is not. Use the predeclared contrasts.

### Minimum sample gate

A regime is eligible for inferential interpretation only if it has:
- at least 100 OOS dates overall;
- at least 20 OOS dates in each of wf1–wf4.

If any cell fails, retain descriptive estimates but do not make confirmatory claims from the regime breakdown.

## 4. Block-bootstrap sensitivity

Moving-block bootstrap is performed separately within each OOS fold:
- block lengths: 120, 240 and 300 sessions;
- 1,000 replications per block length;
- resample paired rows containing both regime labels and selector delta;
- blocks never cross fold boundaries;
- calculate four conditional regime means and the three predeclared contrasts.

Report percentile 95% intervals, bootstrap means, share of estimates at or below zero, and approximate effective block counts. The effective count is a warning about the limited number of independent chunks, not a new sample-size claim.

## 5. Engineering

One experiment module and one CLI runner. Reuse:
- data/processed/top50/top50_panel.parquet;
- the existing adjusted-price SQLite database through the current read-only loader;
- data/interim/stock_picking/models/daily_model_metrics.parquet from Stage 4.

Do not rerun Stage 1–5, rebuild EDA2, rebuild PIT TOP50, or write to SQLite.

Implementation:
- scripts/experiments/stock_picking/level2_regime.py
- scripts/experiments/stock_picking/cli/run_level2_regime.py
- scripts/experiments/stock_picking/tests/test_level2_regime.py

Local machine outputs under data/interim/stock_picking/regime/:
- level2_regime_daily.parquet
- level2_regime_oos.parquet
- level2_regime_estimates.parquet
- level2_regime_contrasts.parquet
- level2_regime_bootstrap.parquet
- level2_regime_inference.json

Human report: docs/research/models/results/stock_picking/LEVEL2_REGIME_REVIEW.md. Commit the report only after the user runs the experiment and the empirical results are reviewed. Do not commit machine Parquets.

### QA / fail-closed rules

- Formation date is unique in the paired OOS data.
- Ridge and RS have identical OOS date sets and fold IDs; otherwise stop.
- Only Target B, H20, Ridge combined_all, and external frozen_rs_240_60 are selected.
- Only wf1–wf4 enter inference.
- Every OOS formation date must have a warmed-up regime label.
- Threshold is strictly historical and excludes the current date.
- All four regime cells must exist for factorial inference and bootstrap.
- Bootstrap seed is fixed at 20261204.
- Missing or invalid values stop the run; no silent inner-join shrinkage or imputation.
- Existing source files are read-only.

## 6. Interpretation boundary and sequence

A significant omnibus result supports heterogeneity in Ridge-versus-RS relative ranking advantage across the four predeclared panel states. It does not establish a causal effect, a profitable regime, or a trading rule.

A non-significant result means this classifier did not explain a statistically detectable change in relative selector quality. It does not prove that all market states are equivalent.

Research sequence remains frozen:
1. Level 1 selector.
2. Level 2 regime.
3. Level 3 sizing.
4. Portfolio test only after the first three layers are researched and frozen.

No sizing or portfolio evaluation is part of this stage.
