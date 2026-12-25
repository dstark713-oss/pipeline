# Selector Stage II — Oracle and Target Design

**Status:** Full Oracle, matched-sample rebuild and descriptive refresh completed. Final paired target-decision runner is implemented; one owner-side run from the saved row-level panel remains. Initial un-matched report is superseded.  
**Parent plan:** `selector_concept_e_integrated.md` (approved 2026-12-24).  
**Stage I:** accepted by the project owner on 2026-12-25.  
**Scope:** define the hindsight Oracle, target candidates, comparison metrics, theoretical rationale, and limits before implementation.

---

## 1. Research question and boundary

Stage II asks two distinct questions:

1. **Selection headroom:** how much cross-sectional opportunity is present in realized future outcomes, if the future were known perfectly?
2. **Target suitability:** which mathematical representation preserves the information relevant to instrument selection without introducing avoidable scale, risk, or interpretation problems?

The Oracle is a hindsight diagnostic. It is not a forecast, trading rule, investable strategy, or evidence that the same selection can be predicted from information available at the decision date.

Predictability is a separate question. It can only be evaluated later through chronological walk-forward forecasts using strictly point-in-time features. Oracle performance must never be reported as model performance. However, **OOS is not required to compare hindsight target definitions inside this Oracle**: paired inference can compare their ex-post expectancy/risk geometry on identical observations. OOS is required later to test whether a model can predict the frozen target.

## 2. Canonical data contract

Use the existing Stage 0 artifact:
- `data/gm_dataset/global_macro_decision_panel.sqlite`
- table `forward_targets`
- key: `decision_date × instrument_id × horizon_observations`

The canonical panel defines:
- decision timestamp: 00:05 UTC on date D;
- features use observations dated strictly before D, under the already accepted first-cycle date-based approximation;
- target anchor: last usable close strictly before D;
- target endpoint: the H-th usable close on or after D;
- H counts usable observations, not certified exchange sessions;
- `target_return` is a simple close-to-close return for price instruments;
- yield instruments use `target_yield_change_bps`, not a price return;
- target status distinguishes `OK`, `VENDOR_CONTINUOUS_ASSUMPTION`, continuity breaks, missing horizons, and volume-only instruments.

Do not recalculate future returns from raw prices if the canonical target row exists. Join on the complete key and preserve target start/end dates, anchor age, interval length, and status.

### 2.1. Tradable selection universe

The primary price-return universe is the ten-instrument H1 cross-section, using the existing canonical instrument IDs from `volatility.data.ASSET_IDS`. This preserves comparability with H1.

Two sample views must always be reported side by side:
- **U10 — H1-comparable:** includes `OK` rows and commodity rows marked `VENDOR_CONTINUOUS_ASSUMPTION`. Vendor-continuous assumptions must remain explicitly flagged.
- **U7 — strict price-series sensitivity:** excludes BRENT_FUT_YAHOO, GOLD_FUT_YAHOO, and COPPER_FUT_YAHOO. This avoids presenting unverified continuous-futures returns as equivalent to verified price-series returns.

Do not mix the three yield-level instruments (US10Y, US5Y, US13W) into the tradable price-return cross-section. Their targets are basis-point changes, not asset returns. They may later be State/Macro inputs, but they are not members of this Oracle's price-return selection universe. CNYRUBF and IMOEXF volume proxies have no price targets and are excluded.

### 2.2. Horizons

- **H20 — primary:** matches the horizon of the retained H1 RS20 source.
- **H5 — secondary:** retained as a horizon sensitivity and challenger comparison.

H1 and H60 are not part of the primary Stage II family. They can be considered only through a separately registered extension.

### 2.3. Unequal elapsed time

H5/H20 count usable observations. They do not represent equal calendar holding periods across crypto, equities, MOEX instruments, and other markets. Every output must therefore retain and summarize `target_interval_calendar_days` by instrument and horizon.

Do not silently describe H20 as a common 20-calendar-day forecast. The Oracle report must show this mismatch and include a calendar-duration sensitivity summary. A calendar-time-matched target is a separate target construction and must not be retrofitted into the canonical H5/H20 labels.

## 3. Target candidates

All price-return targets are built from canonical simple returns. For additive comparisons and consistency with H1's existing convention, also calculate cumulative log return:

`r_log = log(1 + r_simple)`

Rows with non-finite returns or returns <= -1 are invalid for the log transform and must be excluded with explicit counts. Preserve the original simple return.

### T1 — Binary direction

`T1 = 1[r_log > 0]`

The negative/non-positive class is `r_log <= 0`. Report exact-zero frequency separately. T1 discards return magnitude and cannot distinguish a small gain from a very large gain. It is therefore a direction target, not a complete ranking target.

### T2 — Cross-sectional return quantiles

Primary form: within each decision date and horizon, rank the eligible universe by realized `r_log` and assign three ordinal groups (bottom / middle / top tercile). Also report a five-group sensitivity only if ties and cross-sectional sample size permit stable groups.

Ranks must use average ranks for exact ties. Never break ties by ticker, row order, or instrument ID. If ties prevent a valid split, preserve the tied group and report the resulting class counts; do not force equal bucket sizes.

This cross-sectional formulation directly represents relative selection. It is distinct from per-instrument time-series quantiles, which answer a different question and are not part of the primary Stage II family.

### T3 — Return regression

`T3 = r_log`

This preserves magnitude and ordering in a common proportional-return unit. Report simple-return interpretation alongside log-return statistics. Do not winsorize or clip realized target values in the primary calculation. Robust loss functions may be considered later for model fitting, but they must not silently alter the Oracle labels.

### T4 — Risk-adjusted instrument outcome

T4 remains a family of candidate targets, not one pre-approved formula. Risk estimates must be available as of D and matched by instrument and horizon.

#### T4a — Return per unit of ex-ante volatility

`T4a = r_log / max(sigma_hat_h, epsilon)`

Primary risk estimate candidate: H3-B EWMA horizon volatility, using only the forecast available at D. The implementation must verify exact scale semantics, source date, and availability before using it. The epsilon/floor must be fixed from a documented numerical rule, not selected to improve Oracle results.

This is an individual instrument risk-normalized return. It is not a portfolio Sharpe ratio.

#### T4b — Return per unit of ex-ante downside risk

`T4b = r_log / max(DD_hat_h, epsilon)`

Candidate downside estimators:
- rolling downside deviation from strictly prior returns, with the lookback and horizon scaling frozen before calculation;
- C4 expected shortfall, only as a separate research variant and with its dependency on H3-B disclosed.

A Gaussian ES built from the same EWMA volatility forecast is a constant multiple of sigma at a fixed confidence level. In that case T4b is mathematically a rescaling of T4a and does not provide an independent ranking. This equivalence must be tested and reported rather than mistaken for a second source of information.

#### T4c — Return less a risk penalty

`T4c(lambda) = r_log - lambda * L_hat_h`

`L_hat_h` must be a positive ex-ante loss-risk estimate in the same log-return units and horizon as the target. Lambda is dimensionless. Do not select lambda by maximizing the same historical Oracle outcome.

Report a small, predeclared lambda sensitivity grid as a Pareto profile, not as a search for a single hindsight-optimal lambda. The exact estimator, lambda grid, and floor must be frozen before the inferential run.

## 4. Oracle diagnostics

For every target, horizon, and universe view, report:

- valid cross-section coverage and exclusion reasons, decomposed by instrument and horizon into target validity, H3-B forecast availability, and final T4 eligibility;
- distribution, skew, tail quantiles, and cross-sectional dispersion;
- top-1 and top-3 realized outcome versus the equal-weight cross-sectional mean;
- top-minus-bottom spread where the target defines a ranking;
- fraction of dates where even the best long candidate has a negative realized return;
- fraction of dates where all eligible instruments are negative;
- concentration of the best outcome by instrument and broad asset class;
- target rank agreement between formulations (Spearman/Kendall and pairwise agreement);
- sensitivity to vendor-continuous inclusion and elapsed calendar duration.

T1 is evaluated as a direction target (class prevalence, positive-return coverage, and sign distribution). It must not be presented as a top-instrument ranking because T1 contains no magnitude information.

The hindsight top-1 is mechanically at least as large as the cross-sectional mean. That inequality is not evidence of skill. The gap is a measure of selection headroom. Report it as such, alongside a random-selection/equal-weight reference and the frequency of negative best outcomes. Do not call it an achievable return.

## 5. Dependence and inference

Forward targets overlap across adjacent decision dates. Observations must not be treated as independent daily trials.

- Preserve the full chronological decision calendar, including missing dates.
- Use date-level metrics for cross-sectional comparisons.
- Use moving-block bootstrap confidence intervals for aggregate Oracle diagnostics.
- The block length must be at least sufficient to cover the mechanical overlap of the target horizon; H20 must use a block length that covers the longest relevant calendar overlap, with the frozen choice documented before the inferential run.
- Include a non-overlapping-origin sensitivity to expose the effect of overlapping target windows.
- Do not use random row-wise train/test splits.
- Track every target variant, horizon, universe, risk estimator, lambda, metric, and sensitivity in the experiment registry. Multiple-testing treatment must cover the full registered family, not only the final reported winner.

The Oracle itself is descriptive hindsight. Statistical significance of an Oracle spread does not establish that the spread is forecastable.

### 4.1. T3 descriptive output and coverage decomposition

T3 is reported as the realized regression target distribution, not ranked using its own realized value. The report includes count, mean, median, standard deviation, central and tail quantiles, extrema, positive share, and simple-return interpretation. Rows with accepted target status but simple return <= -1 are counted separately because log return is undefined; they are not silently clipped.

Coverage has three separate stages and denominators:
- target coverage = valid price-return targets / all registered panel rows;
- H3-B forecast availability = matched expanding OOS forecasts available, regardless of target validity;
- T4 eligibility = valid price-return targets AND matched H3-B forecast / valid price-return targets.

The instrument-level table also reports valid targets without H3-B, H3-B forecasts outside valid targets, vendor-assumption rows, and realized calendar duration. A calendar-year table exposes warm-up or time-clustered availability; a target-status table identifies the source-side exclusions. U10/U7 overlap is intentional; their totals must not be added together as if they were disjoint samples.

The fast descriptive refresh reads the saved row-level panel and regenerates only coverage and T3 distribution, preserving already rebuilt matched score diagnostics and bootstrap inference. It does not reload SQLite or rerun H3-B. Run:

```bash
python -m scripts.global_macro_research.selector.oracle --refresh-descriptive
```

If matched-sample score diagnostics themselves need to be rebuilt, use `--rebuild-matched`; that path also refreshes coverage and T3 before writing the report.

### 5.0. Artifact location contract

- Machine-readable outputs (CSV row panels, diagnostics, JSON manifest) belong under `data/gm_dataset/selector_oracle/`.
- Human-readable Markdown reports belong under `docs/research/global_macro_trading/reports/selector/`.
- The Oracle writer validates this boundary and rejects Markdown paths under `data/`.
- The run manifest records the repository-relative Markdown report path.

### 5.1. Matched-sample comparison contract

Every score is evaluated only on the date/instrument rows where that score and the canonical target are both valid. For each score/date, recompute the hindsight benchmark as the maximum realized return within that exact available cross-section. Report:
- valid dates and mean eligible instruments per date;
- selected top-1 return and matched cross-section mean;
- matched hindsight top-1 and matched hindsight headroom;
- selection regret (matched hindsight top-1 minus score-selected top-1);
- moving-block intervals for selected spread, matched headroom and regret;
- non-overlapping-origin versions of the same quantities.

This makes the matched hindsight top-1 an actual upper bound for the candidate on the same observations. A candidate top-1 exceeding that benchmark is a data or implementation defect. Scores with different coverage must not be ranked against one another using unmatched aggregates.

T4b Gaussian ES is a constant positive rescaling of the same H3-B EWMA sigma used by T4a. It is not a separate ranking candidate and is excluded from independent score comparisons and bootstrap inference. Its value may remain in the row-level panel for traceability.

Distinguish two negative-outcome diagnostics: whether the score-selected top-1 is negative, and whether every eligible candidate is negative. These are not equivalent.

## 6. Gross returns, costs, and execution boundary

The canonical decision panel contains no execution price, spread, slippage, market impact, or fill model. Therefore:
- primary Stage II labels are gross research returns;
- do not call them net returns or executable PnL;
- do not invent a single cost haircut;
- a later cost sensitivity must use explicit low/base/high scenarios, separately identify fees, spread, slippage, market impact, and failed/partial fills where relevant, and disclose that it is a scenario model rather than observed execution.

Until that cost model exists, T4 labels are gross-return risk-adjusted research targets. Any formula using `R_net` remains pending the cost layer and must not be falsely represented as implemented.

## 7. Theory and literature rationale

### 7.1. Ranking is not the same objective as point prediction

A regression model trained with squared error estimates a conditional mean. Sorting its outputs does not guarantee that the model optimizes relative ordering, which is the central objective in cross-sectional selection. Pairwise/listwise learning-to-rank methods explicitly target ordering. This supports retaining T2 as a distinct candidate and later testing ranking-specific losses rather than assuming T3 regression is sufficient.

Reference: Poh, Lim, Zohren & Roberts (2021), *Building Cross-Sectional Systematic Strategies by Learning to Rank*, Journal of Financial Data Science 3(2), 70–86. https://doi.org/10.3905/jfds.2021.1.060

### 7.2. Quantiles preserve distributional information that a mean can hide

Two instruments can have similar conditional means but very different downside and upside tails. Quantile targets and quantile forecasts can represent location and tail differences that a single mean target suppresses. Quantile forecasts should later be evaluated with proper scoring rules such as pinball loss and checked for calibration, not selected by in-sample fit.

Reference: Gneiting et al. (2023), *Model Diagnostics and Forecast Evaluation for Quantiles*, Annual Review of Statistics and Its Application 10, 597–621. https://doi.org/10.1146/annurev-statistics-032921-020240

### 7.3. Volatility scaling is a risk transformation, not a free alpha source

Scaling returns by ex-ante volatility changes the ranking and exposure assigned to instruments. It can stabilize risk and reduce tail exposure, but its effect on Sharpe and returns is asset-class dependent. T4a therefore tests a distinct economic objective; it must not be assumed superior to raw return ranking.

Reference: CFA Institute Journal Review (2019), *The Impact of Volatility Targeting*. https://rpc.cfainstitute.org/research/cfa-digest/2019/07/dig-v49-7-2

### 7.4. Downside risk is not interchangeable with total volatility

Downside risk measures can behave differently from symmetric volatility, but the result depends on the estimator and distribution. If the downside measure is only a constant multiple of the same Gaussian volatility forecast, it creates no new ranking information. T4b must demonstrate that its downside estimator adds something beyond T4a.

Reference: Wang & Yan (2021), *Downside risk and the performance of volatility-managed portfolios*, Journal of Banking & Finance 131, 106198. https://doi.org/10.1016/j.jbankfin.2021.106198

### 7.5. More sophisticated optimization can lose to estimation error

A target that looks economically elegant does not guarantee robust out-of-sample benefit. Estimation error can overwhelm theoretical gains, and simple equal-weight benchmarks are mandatory. This is one reason the Oracle is only a target diagnostic and later model comparisons must use strict WF.

Reference: DeMiguel, Garlappi & Uppal (2009), *Optimal Versus Naive Diversification: How Inefficient is the 1/N Portfolio Strategy?*, Review of Financial Studies 22(5), 1915–1953. https://doi.org/10.1093/rfs/hhm075

### 7.6. Selection across many variants creates its own overfitting

The full target family, universe variants, risk estimators, and lambda choices form a multiple-testing family. CSCV/PBO can diagnose selection overfitting among comparable configurations, but it does not replace temporal WF for forecasting.

Reference: Bailey, Borwein, López de Prado & Zhu (2017), *The Probability of Backtest Overfitting*, Journal of Computational Finance 20(4), 39–69. https://doi.org/10.21314/JCF.2016.322

## 8. Required implementation outputs

The Oracle implementation should produce:

1. A row-level target panel with the full join key, source target status, target dates, elapsed calendar days, U10/U7 membership, T1–T4 values, and risk-estimator provenance.
2. Coverage and exclusion diagnostics by instrument, horizon, and universe.
3. Date-level Oracle diagnostics and rank-agreement tables.
4. Block-bootstrap inference and non-overlapping-origin sensitivity.
5. A machine-readable run manifest containing code version, input metadata/fingerprint, parameters, target definitions, and experiment-family registry.
6. A concise Markdown report separating:
   - hindsight selection headroom;
   - target distribution properties;
   - risk-normalization behavior;
   - data and horizon limitations;
   - theoretical interpretation;
   - what remains unproven about predictability.

No Selector architecture, feature admission, or model fitting is authorized by this Stage II design.


## 9. Initial implementation mapping

The first implementation is in `scripts/global_macro_research/selector/oracle.py` and is intentionally an Oracle diagnostic, not a Selector or forecast model.

Run from repository root:

```bash
python -m scripts.global_macro_research.selector.oracle
```

The runner reads the canonical `forward_targets` table and the existing H3-B `oos_predictions.csv`. It selects only `EWMA_0_94`, `expanding`, `forecast_status == OK` rows for T4. It does not refit or reimplement EWMA. If H3-B OOS forecasts are unavailable, the run stops rather than manufacturing a risk estimate.

The initial T4 implementation is deliberately narrow:
- T4a uses `r_log / sqrt(forecast_rv)`, where `forecast_rv` is the H3-B cumulative horizon variance forecast.
- T4b uses Gaussian lower-tail ES at 5%, calculated from that same sigma. It is not a separate empirical downside estimator; because it is a fixed positive multiple of sigma, its ranking must duplicate T4a. This is a mathematical diagnostic, not independent evidence.
- T4c uses `r_log - lambda * sigma` over the predeclared lambda grid. It is a gross-return risk penalty, not net return and not an execution model.

The output includes separate T1/T2 diagnostics and a T3 descriptive distribution:
- T1: positive-return fraction, non-positive fraction, and exact-zero count.
- T2: realized return spread between top and bottom cross-sectional terciles, with average-rank tie handling. Ties are not broken by instrument identifier.
- T3: descriptive distribution of realized log and simple returns, including tail quantiles and invalid `r_simple <= -1` counts. This is not a regression forecast evaluation.

Moving-block lengths and non-overlapping origin spacing use the upper-tail observed calendar duration of each target horizon, rather than assuming H5/H20 equal calendar days. These remain diagnostics; they do not establish forecastability.

Tests are in `scripts/global_macro_research/tests/test_selector_oracle.py`. The implementation and tests must be run against the user's local SQLite and H3-B artifacts before any empirical conclusions are recorded.


## 10. Final paired target decision

The final Stage II pass is implemented as a single command:

```bash
python -m scripts.global_macro_research.selector.oracle --finalize-stage-ii
```

It reads only `data/gm_dataset/selector_oracle/oracle_target_panel.csv`; no SQLite reload, H3-B recomputation, full Oracle rebuild, or OOS model fit occurs.

### Common-sample comparison

- Common eligibility: valid canonical price target AND matched H3-B expanding EWMA forecast.
- Separate cells: U10/U7 × H5/H20.
- Reference: T2 realized-return top tercile on the exact common cross-section, with average-rank tie handling.
- Candidates: T4a and T4c(lambda = 0.25, 0.5, 1, 2), each selecting an equal-weight top tercile by its risk-transformed score.
- Per-date outcomes: mean gross log return of the selected basket, negative-basket frequency, 5% lower-tail expected shortfall, downside deviation and worst date.
- Inference: paired circular moving-block bootstrap on the date-level basket outcomes. Candidate-minus-T2 differences are reported with 95% intervals and p-values. Holm correction is applied across the complete T4 candidate family spanning all four robustness cells, separately for each endpoint.

### Frozen decision rule

T2 remains the primary ranking target because its realized top tercile is a hindsight ceiling, not an achievable model. A T4 score is retained as a risk overlay only if 5% lower-tail ES improves significantly after Holm correction in **every** U10/U7 × H5/H20 cell and no cell shows a statistically significant expectancy deterioration. Otherwise no T4 score is promoted as the default overlay. Lack of a significant expectancy decline is only a screening condition, not a formal non-inferiority/equivalence result. T3 remains a continuous return-magnitude auxiliary target; T1 remains a direction auxiliary label. T4b is excluded because it duplicates T4a's ranking.

This deliberately favors a stable target definition over selecting a lambda from one favorable cell. The T2 reference is itself hindsight and is not an achievable strategy. The comparison closes target-definition choice at the Oracle level; it does not prove that any model can forecast T2/T3/T1 or that a strategy is profitable after costs.

Machine outputs:
- `data/gm_dataset/selector_oracle/oracle_target_decision_summary.csv`
- `data/gm_dataset/selector_oracle/oracle_target_paired_inference.csv`

Human-readable interpretation is appended to:
- `docs/research/global_macro_trading/reports/selector/selector_stage_ii_oracle_report.md`

The command is idempotent: rerunning it replaces the generated `## 9. Final target decision` section rather than duplicating it.
