# Three-Level Model Research Architecture — Design 01

**Status:** approved implementation specification  
**Approved:** 2026-12-04  
**Scope:** research architecture and Level 1 stock-picking experiment. Implementation is authorized in staged, independently runnable modules after this specification.

## 1. Research foundation

EDA2 is complete. It is the fixed descriptive research foundation for this stage. Do not repeat EDA2, rebuild the panel, or start a generic data-quality audit. Use its reports, aggregates, and established PIT TOP50 daily panel as the source for candidate model tasks and features.

The purpose of this stage is to identify economically meaningful prediction targets, horizons, and candidate feature families from existing evidence, then test them with models. Do not begin with a predetermined model family, technical indicator list, or trading heuristic.

No moving-average signals, chart patterns, candle patterns, or trader folklore are permitted.

## 2. Three-level architecture

### Level 1 — Stock Picking

**Purpose:** estimate the future relative attractiveness of each security in the point-in-time (PIT) cohort available at the prediction date.

The output is a cross-sectional ranking or score. It does not determine the overall market exposure.

#### 2.1 Candidate targets

Evaluate three primary formulations:

**A. Future relative return (continuous)**

For security i, formation date t, and horizon h:

Y_A(i,t,h) = R(i,t+1:t+h) - median_j(R(j,t+1:t+h))

The median is calculated across the eligible securities in the same formation-date PIT cohort, using the same future horizon. This asks whether the security outperforms its contemporaneous cohort.

**B. Future cross-sectional rank (ordinal/continuous percentile)**

Rank each security by its future cumulative return within the same formation-date PIT cohort, then use its percentile rank as the target. Fix rank direction explicitly so a better future outcome always maps to a higher target score.

This is a rank-oriented alternative to predicting return magnitude and may be less sensitive to extreme future returns.

**C. Future TOP20% membership (binary)**

Y_C(i,t,h) = 1 when the security's future return ranks in the top 20% of its formation-date PIT cohort, otherwise 0.

This directly tests the ability to identify future leaders and is aligned with a concentrated selection task.

A future-above-median binary target may be retained as a diagnostic formulation, but it is not a primary target in the first experiment.

#### 2.2 Horizons

Initial horizon matrix: **5, 20, and 60 trading sessions**.

- 5 sessions: short horizon.
- 20 sessions: approximately one month.
- 60 sessions: approximately one quarter.

Do not assume the longest horizon is best. Evaluate each horizon as a separate prediction task. A 120-session horizon is deferred from the initial matrix and may be considered later only with an explicit reason.

Feature lookback windows and target horizons are separate dimensions. A 20-session target may use information calculated over multiple historical windows, provided every feature is available at formation time.

#### 2.3 Candidate feature families

Use EDA2 and prior research outputs to define candidate families. These are research families, not a mandatory feature checklist:

1. **Past returns and relative position:** trailing returns, cross-sectional ranks, rank changes, persistence and reversals. DM-001 is relevant prior evidence, but it is not assumed to be a validated alpha.
2. **Trading activity:** Value-based activity relative to each security's own history, changes and persistence in activity, and cross-sectional activity position. DM-002 is an existing approved research line; its empirical results must be reviewed before treating activity as useful.
3. **Cross-security structure:** a security's behavior relative to common panel movement and relevant co-movement structure.
4. **Cross-sectional context:** panel dispersion and other EDA-supported state variables, used only where there is a plausible interaction with individual selection.
5. **PIT membership and rank dynamics:** membership history, time in cohort, rank displacement, and changes in cohort position, without using future membership.
6. **Price movement magnitude and directional composition:** historical absolute movement scale, cumulative/average movement magnitude, positive-versus-negative movement composition, directional return relative to total movement magnitude, and changes in these properties across historical windows.

The sixth family tests whether movement scale contains useful information when interpreted jointly with direction and other security characteristics. Example hypothesis: a security with wide price movements and positive directional composition may have a different future relative-return distribution from a security with similarly wide movements but negative or balanced directional composition. This is an interaction hypothesis for the models, especially gradient boosting; it is not a presumption that volatility predicts returns.

Do not automatically add every EDA statistic as a feature. Each family must have a plausible information mechanism and a falsifiable incremental-value test. Do not use volatility as a standalone selection score, exposure veto, or sizing rule. The movement-magnitude family must be evaluated for incremental information and interactions with direction, not promoted merely because its features are statistically variable.

#### 2.4 Baselines

Compare candidate models against:

- Frozen RS 240/60 TOP10 as a historical research benchmark, not a mandatory portfolio component.
- Random TOP10 selection from the same PIT cohort.
- Equal-weight exposure to the full eligible PIT cohort (PIT TOP50).

The RS benchmark remains frozen. Do not reopen its parameter search as part of this design.

#### 2.5 Evaluation

For the economic portfolio comparison, use **TOP10 and TOP50 only**:

- **Model TOP10:** the ten highest-ranked securities from the formation-date PIT TOP50, equal-weighted.
- **Model TOP50:** the full formation-date PIT TOP50, equal-weighted. This is the broad-universe reference, not a second model-selected portfolio with invented weighting rules.
- Do not add TOP20 to the initial experiment.
- Compare against frozen RS 240/60 TOP10 and random TOP10 from the same PIT cohort, using matched formation dates and holding/rebalance conventions.

The purpose is to test whether model ranking creates useful concentration in TOP10 and whether the full eligible panel remains the relevant broad reference. No extra portfolio weighting scheme is introduced at this stage.

Separate evidence into three gates:

- **Statistical:** Rank IC / rank correlation, target-appropriate loss and classification metrics, uncertainty intervals, and correction for multiple comparisons where applicable.
- **Predictive:** expanding or rolling temporal validation, strict point-in-time features, matured labels only, purge/embargo appropriate to overlapping horizons, and stability across chronological periods.
- **Economic:** selected-portfolio results against the stated baselines, turnover, liquidity, costs, slippage, and capacity where data permit.

No single metric, including AUC or CAGR, is sufficient. Do not claim economic value from in-sample association or predictive scores alone.

### Level 2 — Market Regime

**Purpose:** estimate the future state of the broad market panel. This layer does not rank individual securities.

The first research question is whether the panel as a whole is likely to rise or fall over a future horizon. Keep this target independent of stock picking.

#### 2.6 Candidate targets

Evaluate:

**A. Future panel return (continuous)**

Forecast the future return of a clearly specified broad-panel portfolio over the selected horizon.

**B. Positive future panel return (binary)**

Y_regime(t,h) = 1 when the future broad-panel return over horizon h is positive, otherwise 0.

The panel-return construction must be specified point-in-time and consistently weighted. The initial formulation does **not** compare the panel return with a cash or money-market alternative. That comparison belongs to the portfolio agent's decision process, not the ML target.

Initial horizons: 5, 20, and 60 trading sessions, evaluated separately.

Cross-sectional breadth is not a required target. It may be considered as a candidate feature only if EDA and subsequent tests justify its incremental information. Do not assume that a broad rise or the share of advancing securities is inherently the correct definition of regime.

The layer's output may be a probability and/or continuous return estimate. Converting that output into an exposure decision is the responsibility of Level 3.

### Level 3 — Sizing Orchestrator

**Purpose:** translate outputs from Levels 1 and 2, together with the portfolio agent's fundamental decisions and constraints, into capital allocation.

Initial design is deterministic orchestration, not a third ML model.

Responsibilities:

- receive stock-level attractiveness scores/ranks from Level 1;
- receive the market-regime estimate from Level 2;
- incorporate the fundamental portfolio agent's eligible securities and priorities;
- determine total portfolio exposure and distribute capital;
- enforce portfolio, concentration, liquidity, and other explicit constraints.

The orchestrator must not invent a separate alpha signal, duplicate stock ranking, or mechanically reduce weights because an individual security has lower or higher volatility. Volatility-based sizing is not part of this approved design.

The portfolio agent owns the economic decision about cash versus risky exposure. The ML regime target therefore does not need a cash hurdle embedded in it.

## 3. Shared point-in-time and validation rules

1. At each formation date, freeze the eligible PIT cohort used to define cross-sectional targets.
2. Evaluate future outcomes for that formation cohort. Do not silently remove securities because they later leave TOP50. Use the existing adjusted-price series and compare relative outcomes within the same formation cohort. Do not build a separate dividend-reconstruction or total-return project for this experiment. Document the limitation that adjusted prices do not represent fully reinvested dividend total returns, and handle genuinely unavailable future observations explicitly rather than silently dropping them.
3. Every feature must use information available at or before the formation timestamp.
4. Overlapping future horizons require temporal validation that prevents label leakage across train/test boundaries.
5. Report results by horizon and chronological period. Do not pool incompatible horizons into one headline metric.
6. Keep target discovery and final evaluation distinct. Once a target/model comparison is used for selection, reserve genuinely later data or another predeclared procedure for final confirmation.
7. Do not expand feature search indefinitely. Candidate families must be grounded in EDA or an explicit economic mechanism; family-level incremental tests precede any combined feature pool.
8. Preserve failed experiments and their limitations. Do not rescue a failed hypothesis through unbounded threshold, feature, or model tuning.

## 4. Work sequence

1. **First:** implement and validate the Level 1 stock-picking experiment in staged modules. Do not build a monolithic all-in-one runner.
2. **Second:** design and test Level 2 market-regime targets and candidate features, using the completed EDA foundation.
3. **Third:** design the deterministic Level 3 sizing/orchestration rules after the outputs and limitations of Levels 1 and 2 are known.

The Level 1 implementation plan must separate data/target construction, feature construction, temporal split generation, baseline evaluation, model training, statistical inference, and economic portfolio evaluation. Each stage must have its own focused entry point or command, persisted intermediate outputs, and validation tests. A small orchestration entry point may run the stages after their individual correctness has been established, but the normal workflow must not require rerunning the full experiment after every change.

The design authorizes staged Level 1 implementation. It does not authorize silently expanding scope into Level 2 or Level 3.

## 5. Explicit exclusions

- Re-running EDA2.
- Moving averages, technical indicators, chart/candle patterns, and trader folklore.
- Volatility-direction forecasting as a stock-picking or exposure-veto signal.
- Volatility-based portfolio sizing as a default risk mechanism.
- Cash/money-market excess-return hurdle embedded in the Level 2 ML target.
- Treating breadth as a mandatory regime target.
- TOP20 portfolio-size evaluation in the initial Level 1 experiment.
- Building a dividend-reconstruction / total-return data project for this relative-ranking experiment.
- Treating RS as a mandatory production picker.
- Building a third ML model for sizing before deterministic orchestration has been evaluated.


## 6. User-approved execution order clarification (2026-12-04)

The three levels and the economic portfolio test are sequential gates, not parallel workstreams:

1. Complete and validate the Level 1 stock selector.
2. Research and validate Level 2 market regime using the selector as an input/context where justified; do not run a portfolio test.
3. Research and freeze Level 3 sizing/orchestration after Levels 1 and 2; do not run the full portfolio test.
4. Only after Levels 1–3 are researched and frozen may a separate portfolio evaluation be designed and explicitly approved.

This clarification supersedes any reading of the Level 1 economic-evaluation section as authorization to run a portfolio test immediately after Stage 5. Stage 5 is selector inference only. The user explicitly rejected portfolio testing before regime and sizing research.
