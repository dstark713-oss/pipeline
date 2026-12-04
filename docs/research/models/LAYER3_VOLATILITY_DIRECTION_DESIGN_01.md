# Layer 3 — Volatility Direction Forecasting Design 01

**Status:** revised research design proposal; no implementation approved or started  
**Date:** 2026-12-04  
**Repository:** dstark713-oss/pipeline  
**Preconditions:** frozen RS 240/60 TOP10 selector; Layer 2 B retained as static volatility-suppression baseline.

## 1. Research question

Can information available at rebalance time forecast the direction of an instrument's own realized-volatility change over the next 60 sessions and improve risk-adjusted capital efficiency relative to frozen equal-weight RS TOP10, beyond matched no-skill direction controls? Layer 2 B is not a primary portfolio benchmark: its lower drawdown is largely explained by reduced average exposure and its return-risk trade-off did not establish capital efficiency.

EDA2 is explicitly used as a bounded source of feature hypotheses; EDA findings themselves are descriptive and do not establish predictive power.

## 2. Target and action mapping

At rebalance timestamp t:
- Current RV: realized volatility from the 60 adjacent valid daily returns ending at t.
- Future RV: realized volatility over the next 60 source-calendar sessions, starting at t+1, with the same return construction and annualization convention.
- Continuous target: y = log(Future_RV60 / Current_RV60).

Primary directional label is sign(y): rising versus falling RV. Let p be calibrated probability of rising RV: act upward when p ≥ 0.55, act downward when p ≤ 0.45, and abstain in between. The confidence-margin sensitivity uses 0.60/0.40. Abstention leaves Layer 2 weight unchanged. Thresholds must not be tuned on the test period.

At each portfolio rebalance:
- Forecast rising RV → move one quintile more conservative (one step up in RV rank, clipped at Q5).
- Forecast falling RV → move one quintile less conservative (one step down, clipped at Q1).
- Abstain, unavailable feature/label, or model not yet eligible → retain static Layer 2 quintile.
- Model never emits a direct allocation.

The quintile-to-weight map remains frozen at Q1=10%, Q2=7.5%, Q3=5%, Q4=2.5%, Q5=0%, residual cash earning zero.

## 3. EDA2-derived feature pool

EDA2 findings are a feature-generation rationale, not evidence that a feature predicts future RV. Features are grouped into predeclared blocks, with a compact core and controlled incremental ablations.

### Core: own-volatility state and persistence
- RV20, RV60, RV120, RV240.
- Robust scale counterparts: rolling unscaled MAD20/60/120/240.
- Log ratios RV20/RV60 and RV60/RV120.
- Change in log RV60 versus the preceding non-overlapping 60-session window; analogous short-scale change.
- Rolling absolute-return and squared-return autocorrelation at lags 1 and 5 (lag 20 retained as sensitivity, not core).

Rationale: EDA2 found pronounced positive persistence in absolute returns (median ACF1 0.253, ACF5 0.130, ACF20 0.070) and squared returns (ACF1 0.192), while signed-return autocorrelation was small. It also found that scale varies through time within instruments. These are direct candidates for forecasting RV-state transition.

### Block A: tail and downside shape
- Rolling share of returns with |r|>2% and |r|>5% over 60/120 sessions.
- Rolling downside semivolatility over 60/120 sessions.
- Rolling skewness and excess kurtosis over 120 sessions, only as a regularized secondary block.

Rationale: pooled returns are heavy-tailed (Fisher excess kurtosis ~106.9) and mildly negatively skewed (-0.328); extreme-return frequencies are material. These pooled statistics motivate measuring an instrument's recent tail state, but pooled EDA does not prove individual predictive utility. Tail features are excluded from core to avoid overfitting.

### Block B: market-wide dispersion and breadth state
Computed point-in-time from available PIT TOP50 cross-section:
- Cross-sectional std, MAD and IQR of daily returns, with trailing 20/60-session summaries.
- Cross-sectional q05/q95 spread and robust tail spread.
- Positive/negative-return share (breadth), trailing 20/60 summaries.
- Median cross-sectional own-RV state (robust market volatility proxy).

Rationale: cross-sectional dispersion measures show substantial temporal persistence (std ACF1 0.492, MAD ACF1 0.552, IQR ACF1 0.535; at lag 20 remain ~0.22–0.32). Breadth shares have near-zero ACF, so breadth is included only as contemporaneous level/context and not justified as a persistent standalone signal.

### Block C: common-movement state
- Rolling 60/120-session correlation or beta of each instrument to a PIT TOP50 equal-weight return proxy.
- Rolling cross-sectional average pairwise correlation, computed only from trailing data and with a fixed minimum overlap.

Rationale: EDA2 found mean/median pairwise dependence around 0.25, with heterogeneous and occasionally negative pairs. The original full-history pairwise matrix is descriptive only; it cannot be used as a feature. Only trailing, date-available estimates may enter the model. This block is secondary because EDA did not establish time-varying correlation predictiveness.

### Block D: liquidity/activity state
- Log daily Value relative to the instrument's trailing 60-session median.
- Robust activity surprise: (log(Value_t) − trailing median log(Value)) / (1.4826 × trailing MAD), with zero/nonfinite MAD handled as unavailable.
- Trailing Value60 rank within PIT TOP50 and recent rank change.
- PIT TOP50 Value concentration: top-5 share and HHI, lagged and trailing summaries.
- Volume features are secondary only; monetary Value is preferred for cross-instrument comparison.

Rationale: EDA2 found substantial and time-varying Value concentration (median top-5 share ~70%, HHI ~0.166) and strong contemporaneous conditional differences by Value tercile. Those are not forward effects. Activity block is exploratory and must earn incremental OOS score improvement; it is not promoted because same-day conditional returns looked different.

### Block E: PIT rank and membership dynamics
- Current Value rank within PIT TOP50.
- 20/60-session rank displacement and rank-group transition history.
- Current continuous-membership age and recent entry/exit status, with explicit missing/entry indicators.

Rationale: ranks are highly persistent for continuously included names (Spearman ~0.93 at lag 60), but membership turnover increased materially across periods. Rank and Value60 are mechanically related; they must not be interpreted as independent effects. Include this block only as incremental contextual test, not as presumed causal driver.

### Feature discipline
- No arbitrary indicators, feature mining, or full-sample feature importance.
- Features are timestamped strictly at t or earlier; all rolling transformations use trailing data only.
- Feature families are tested through predeclared block ablations: Core; Core+A; Core+B; Core+C; Core+D; Core+E; then one combined EDA-augmented pool only if individual blocks show stable value. Use a hierarchical gate: first compare each family against Core on identical OOS folds; apply Holm correction across the five family-ablation comparisons. Only families passing this gate may enter the single combined augmented model. Do not select individual columns by test-period performance.
- Scaling, imputation, winsorization, thresholds and feature selection are fitted within each training fold only.
- Correlated features are expected; linear model uses regularization. Nonlinear candidate is capacity-limited (shallow Gradient Boosting, minimum leaf constraints) because effective temporal sample is small.

## 4. Training universe and evaluation sample

Train on historical eligible PIT TOP50 instrument-date observations with matured 60-session targets, but score economic portfolio only on frozen RS TOP10 holdings at each Layer 2 rebalance. This allows learning from broader eligible cross-section without changing portfolio selector.

No future TOP50 membership is required for outcome availability: use the instrument's subsequent valid price history under existing panel convention, and report attrition/missing-target rates by predicted class and period. Never convert unavailable outcomes to zero RV.

The rebalance calendar remains Layer 2's actual 60-session schedule. Forecast must be available after close t; portfolio returns begin t+1. Report exact number of rebalance dates, cross-sectional rows, selected TOP10 evaluation rows, unique instruments and matured labels. Historical Layer 2 recorded 70 rebalances and 18 missed-signal dates; implementation must preserve and report gaps rather than fabricate forecasts.

## 5. Models and baselines

- Baseline B0: training-fold directional prevalence probability (no-skill climatology).
- Baseline B1: simple own-RV persistence/change heuristic, fixed before test evaluation.
- Model A: regularized Logistic Regression on frozen feature pool.
- Model B: shallow Gradient Boosting classifier on same permitted pool.

No broad hyperparameter search. Any small capacity settings are predeclared and held fixed. Linear vs nonlinear comparison is paired on identical walk-forward dates and rows.

## 6. Chronological validation and leakage control

- Expanding-window walk-forward; never random row splitting.
- Each test rebalance date uses only labels whose entire 60-session forward window has matured before training cutoff.
- Purge at least 60 source-calendar sessions at fold boundaries; retain 60-session embargo for overlapping outcomes.
- Preserve full cross-sections by date. No security/date row from future period can influence transforms or fit.
- Minimum training history and fold schedule fixed before results are inspected. If early folds cannot support stable fitting, delay first OOS prediction rather than weaken controls after seeing outcomes.
- Refit only at scheduled rebalance cadence; no intraperiod retraining.

## 7. Forecast diagnostics and statistical inference

AUC is reported only as secondary ranking diagnostic. It is not a pass criterion.

### Primary predictive score

- **Brier score** for probability of rising RV, compared against B0 prevalence-only forecast on same OOS rows.
- Primary effect: paired OOS Brier skill improvement (B0 score minus model score; positive is better).
- Inference: date-block circular bootstrap, resampling whole rebalance-date cross-sections to preserve contemporaneous cross-asset dependence; block length 5 rebalance dates (~300 source sessions), sensitivity 2 and 4 rebalance dates. Report 95% CI and one-sided p-value for improvement.
- Apply Holm correction across predeclared primary model-vs-B0 comparisons (Logistic and Gradient Boosting). GB-vs-Logistic is a separate secondary paired comparison.

### Secondary predictive evidence

- Log loss vs B0.
- Balanced accuracy and directional hit rate.
- OOS Spearman correlation between predicted probability and continuous y.
- Calibration intercept/slope and reliability bins, with bin counts.
- Coverage/abstention rate and class prevalence.
- Score stability across chronological periods and folds.
- Matched block-permutation / circular-shift null preserving cross-section and temporal structure, as robustness check on apparent predictive skill.

No independent-IID binomial p-value is used for hit rate because observations are temporally and cross-sectionally dependent. No feature-level p-values are used to cherry-pick a winner.

## 8. Portfolio utility and controls

Primary portfolio comparison: dynamic Layer 3 versus frozen equal-weight RS TOP10 (10% per selected name) on identical dates, holdings, marks and costs convention. Static Layer 2 B may be emitted as contextual diagnostic only; it is not a success benchmark or gate.

Report:
- CAGR and terminal wealth;
- annualized volatility and maximum drawdown;
- Sharpe (zero risk-free, consistent with Layer 2 report) and Calmar;
- mean invested/cash weights;
- turnover and weight-change frequency;
- concentration and period contributions.

Inference:
- paired circular block bootstrap of daily portfolio-return differences and risk/efficiency metrics, block lengths 60/120/240 source sessions;
- report CIs for ΔSharpe, ΔCAGR, Δvolatility and ΔMDD, not only point estimates;
- matched random-direction controls preserve each date's adjustment count, abstention rate and adjustment distribution, so model cannot win merely by changing weights more often or holding more cash;
- retain always-more-conservative adjustment as diagnostic exposure-reduction control, not primary null.

A forecast model is not economically useful merely because it lowers volatility or MDD. A persuasive result should improve risk-adjusted efficiency versus pure equal-weight RS and outperform matched no-skill allocation controls without its result being explained by lower average exposure alone.

## 9. Decision gates

Layer 3 advances only if:
1. At least one candidate demonstrates statistically supported OOS Brier improvement versus B0 after predeclared multiplicity correction, with consistent direction across reasonable block-length sensitivities.
2. Calibration and coverage are adequate; apparent skill is not confined to one period or a few names.
3. Dynamic sizing shows credible incremental risk/return efficiency versus pure equal-weight RS.
4. Dynamic allocation beats matched random-direction controls; gain is not merely an exposure/cash effect.
5. Result survives fixed feature-family and temporal robustness checks.

If predictive score improves but portfolio utility does not, classify as forecast information without demonstrated portfolio value. If portfolio volatility falls but Brier skill/control superiority fails, classify as exposure reduction, not forecasting success. If neither gate passes, stop Layer 3; do not rescue it with feature or threshold mining.

## 10. Scope exclusions

- No Layer 4 veto.
- No macro/cross-market features.
- No GARCH or separate volatility-model bakeoff.
- No portfolio optimizer or direct ML weights.
- No broad feature search, hyperparameter sweep, target-horizon search or rebalance-frequency search.
- No live execution claims.

## 11. Implementation artifacts after design approval

- `scripts/experiments/rs_rv_direction/`
- Synthetic tests for target alignment, point-in-time feature availability, fold purging, abstention, weight shifting and matched controls.
- OOS predictions, score diagnostics, feature-family ablations, portfolio paths, inference summaries and report under `docs/research/models/results/rs_rv_direction/`.

No code is included in this design commit.
