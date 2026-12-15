# Portfolio Agent — Quantitative Research Knowledge Base

**Created:** 2026-12-16  
**Purpose:** reusable knowledge from completed quantitative research, not a live signal feed.  
**Authority:** Research Agent → approved Quant Tools → Portfolio Agent.  
**Scope:** Russian-equity PIT TOP50 research and Global Macro Tool research are separate tracks. Findings must retain their original universe, sample, target, horizon, validation method and limitations.

This file exists so Portfolio Agent knows not only how the Research Agent works, but what the completed studies actually found. It is a synthesis for downstream interpretation. The canonical reports and Research Agent's own state remain authoritative if this document is stale or a detail is disputed.

## 1. How to use this knowledge

### Evidence labels

- **Supported under tested specification:** the predeclared statistical or model-comparison gate passed. This does not automatically imply a profitable strategy or a live trading signal.
- **Conditionally survived / limited:** some evidence passed, but important validation, applicability, baseline or stability questions remain.
- **Killed:** the tested specification failed its predeclared gate. Do not revive it through a nearby metric, a different horizon or a post-hoc story. A genuinely different hypothesis requires a new Research Agent design.
- **Descriptive only:** data structure is documented, but no predictive, causal or trading claim has been tested.
- **In development / not yet tested:** design or priority exists, but no result may be inferred.

### Mandatory interpretation rules

1. A ranking result is not an absolute-return forecast.
2. A volatility estimate or state classifier is not a directional forecast.
3. Statistical significance is not economic value, tradability, capacity or net profitability.
4. A backtest result applies only to its exact universe, signal, holding, rebalance, execution, corporate-action, cash and cost assumptions.
5. A killed result applies to its tested specification, not every possible economic relationship in that domain.
6. Evidence from Russian equities cannot be transferred to the Global Macro universe, and Global Macro evidence cannot be transferred to Russian single stocks, without a new test.
7. Historical research knowledge is a prior for interpretation, never a replacement for the current tool output.
8. Portfolio Agent does not edit research code, quant-signal code, frozen designs or Research Agent journals to make the findings easier to use.

## 2. Russian-equity research track

### 2.1 PIT TOP50 EDA2: market structure

**Status: descriptive only.** Main sample: 2005-01-11 to 2026-11-26; 196,663 daily log-return observations, 201 securities and 5,489 dates. The universe is a point-in-time TOP50 selected by trailing 60-session traded value, with lagged ranking. These findings describe this liquidity-selected panel, not the entire Russian equity market.

Key facts:

- Returns are heavy-tailed. Pooled excess kurtosis was 106.861; pooled standard deviation 2.596%, with 1st/99th percentiles −6.690% / +7.034%.
- Signed-return autocorrelation is weak relative to scale persistence: median ACF of returns was 0.0294 at lag 1, 0.0053 at lag 5 and 0.0090 at lag 20.
- Absolute-return ACF was 0.2533 / 0.1295 / 0.0702 at lags 1/5/20; squared-return ACF was 0.1915 / 0.0590 / 0.0234. In the longest eligible continuous segment of 96 securities, 96.9–97.9% of absolute-return Ljung–Box tests and 85.4–88.5% of squared-return tests remained BH-significant, versus 33.3–37.5% for signed returns.
- Cross-sectional dependence is material: among 5,390 estimable pairs, mean/median Pearson correlation was 0.2465/0.2395 and Spearman 0.2587/0.2531. Pair samples differ; the strict full-correlation spectral subset was empty, so no spectral decomposition result exists.
- Cross-sectional dispersion is persistent: cross-sectional standard-deviation ACF was 0.492/0.316/0.226 at lags 1/5/20. This is a property of the dispersion series, not proof that breadth predicts returns.
- The PIT TOP50 is concentrated by traded value: median TOP5 share 70.05%, TOP10 84.40%. Results are materially influenced by the most liquid names.
- Universe composition and rank mobility evolve. The share of sessions with a composition change rose from 3.4% in 2005–2012 to 15.8% in 2013–2019 and 23.2% in 2020–2026. PIT membership must be respected; today's universe cannot be projected backward.

**What this teaches PM:** volatility/scale, cross-sectional dispersion and common movement are persistent structures worth monitoring. It does not establish a market-direction signal, a breadth timing rule, causal links or a portfolio strategy. A high current breadth or dispersion reading must not be assigned predictive value solely because its series is autocorrelated.

### 2.2 DM-001: relative-return persistence

**Status: preliminary in-sample statistical support, with applicability limits.**

Signal: past cumulative log return relative to the same-date PIT cohort median. Outcomes: future relative return over H5/H20/H60. Primary metrics: daily Spearman Rank IC and Q5–Q1 spread. BH correction across a combined 24-test primary family. Seven of twelve formation/horizon combinations passed the joint gate.

Main pattern:
- Formation 240 sessions was strongest and most consistent: Rank IC / Q5–Q1 were 0.0444 / 0.464% at H5, 0.0713 / 1.852% at H20, and 0.1074 / 5.297% at H60; all three combinations passed the joint gate.
- Formation 120 sessions passed at H5/H20/H60; formation 20 passed only at H20; formation 60 did not pass the joint gate.
- The Q5–Q1 values are average cross-sectional future relative-return spreads over the stated horizon, not compounded or annualized portfolio returns.
- The signal coefficients remained positive and BH-significant after controls for beta60 proxy, RV60 and log trailing VALUE, but historical PIT sector/capitalization controls were unavailable.
- The 240/60 result was not uniformly distributed across liquidity ranks: F2 results showed significant rank IC/slope in PIT VALUE ranks 1–10 and 11–25, but not in ranks 26–50 after the joint secondary-family correction.
- F1 found future-outcome coverage broadly similar across signal quintiles, with modest differences; missing outcomes were not imputed. F3 (sector/capitalization controls) and F4 (rolling temporal dynamics) were deferred, not completed.

**PM interpretation:** relative strength has evidence as a cross-sectional ranking feature, especially at long formation windows. It is not a universal momentum law, an absolute market forecast, causal alpha or proof of net profitability. Treat liquidity-rank dependence and temporal stability as material limitations.

### 2.3 RS 240/60 selector

**Status: positive historical selector evidence versus matched random, but not a ready strategy.**

Frozen rule: within the PIT TOP50 cohort, select the ten highest 240-session cumulative log-return scores relative to the same-date cohort median; evaluate next 60 source-calendar sessions against matched random TOP10.

Falsification report:
- Mean RS advantage: 0.013574 log-return units per 60-session outcome (135.74 bp); 95% circular block-bootstrap interval [0.005340, 0.020736]; HAC p=0.000501.
- Median date advantage 0.012744; positive-date share 63.3%.
- Critical temporal caveat: mean advantage was 0.01436 in 2005–2012 and 0.01903 in 2013–2019, but only 0.00593 in 2020–2026, where the HAC p-value was 0.407. The full-sample result therefore does not establish stable advantage in the latest broad period.
- The selector is limited to the liquidity-selected PIT TOP50. Adjusted prices are not dividend-reinvested total returns. No live costs, taxes, capacity or executable P&L are established.

**PM interpretation:** RS 240/60 is a credible historical selector benchmark, not an instruction to hold TOP10 or allocate equal weights. Its full-sample significance must not hide the recent-period weakening.

### 2.4 Target B + Ridge H20

**Status: supported as an incremental cross-sectional selector versus frozen RS under the tested OOS inference; portfolio evidence is promising but materially risky and implementation-limited.**

Selector inference:
- Target B + Ridge H20 mean Top-10 lift delta versus RS: 0.016532; HAC 95% CI [0.007933, 0.025130]; raw p=0.000167706; Holm p=0.00301871 across 18 selector comparisons.
- Positive pooled result in all four walk-forward folds and positive leave-one-fold-out estimates.
- Other target/algorithm combinations and the conditional feature-family contribution family did not pass their gates.

Direct historical portfolio path at 10 bps per side:
- Ridge TOP10 CAGR 17.59%, annualized volatility 17.37%, Sharpe 1.0203, MDD −31.61%.
- Frozen RS TOP10 CAGR 15.76%, volatility 19.68%, Sharpe 0.8426, MDD −35.31%.
- PIT TOP50 equal-weight comparator CAGR 7.12%, volatility 14.88%, Sharpe 0.5371, MDD −31.83%.
- Ridge annualized turnover was about 7.09x. The simulated path had execution constraints, blocked execution days and locked exit periods; costs are sensitivity assumptions, not broker-verified costs.
- At 50 bps per side Ridge CAGR fell to 14.31%, while MDD remained about −32%.
- Reported price series do not reinvest cash dividends. Market impact, taxes, true order-book capacity and intraday drawdown/liquidation are not modeled.

**PM interpretation:** this is meaningful evidence that the tested Ridge selector improved the historical TOP10 path relative to the tested RS implementation. It is not proof of future outperformance, a portfolio allocation rule or an acceptable live risk profile by itself. A roughly 32% historical MDD is material. Keep selector evidence separate from sizing, regime and execution decisions.

### 2.5 Level 2 Breadth × Dispersion regime study

**Status: not supported under the tested specification.**

The four-regime Breadth × Dispersion classification did not show different future mean returns at H5/H20/H60 after Holm correction. This does not prove that no regime information exists; it means this classifier did not establish the proposed conditional-return effect. Do not use the four states as a validated return forecast or a standalone market regime gate.

### 2.6 Panel-direction ML and Trend × Volatility Gate

**Status: closed / killed under tested specifications.**

- Panel-direction ML: 36 predeclared candidates, 98,124 OOS prediction rows. None beat the fold-specific matured-training prevalence baseline under the frozen Brier Skill inference gate. Better diagnostic scores against weaker baselines do not rescue the result.
- Trend × Volatility Gate: positive point estimates were statistically imprecise and unstable across chronological periods. Do not revive through new thresholds, HMM/PCA or post-hoc rule combinations without a new approved hypothesis.

### 2.7 RC-001 and RV60 portfolio sizing

**Status: strong cross-sectional volatility-ranking association; portfolio sizing value limited.**

RC-001 Part 1 found strong positive association between past relative-volatility ranking and future relative volatility across tested formation/horizon combinations. This is evidence for ranking future relative risk, not for return direction.

Part 2 portfolio diagnostics:
- Excluding high-RV names and leaving the freed capital in zero-yield cash reduced realized volatility and made drawdowns less deep in several configurations.
- The effect is largely an exposure/cash effect. In the H20 example, the 20% exclusion/cash variant increased CAGR from 3.34% to 4.68% while reducing volatility from 25.85% to 18.81% and MDD from −79.91% to −68.30%; the 40% exclusion/cash variant had CAGR 3.62%, volatility 13.02%, MDD −52.07%. These are gross historical diagnostics with zero-yield cash, no costs or slippage, and terminal-delisting proxy assumptions.
- The later RV60 sizing review found the overlay reduced volatility by about 16.7 percentage points and made MDD about 28 points less deep versus equal weight, but invested only about 41% of capital on average. CAGR fell 2.37 pp and Sharpe/Calmar deteriorated.
- Against 250 randomized assignments of the same weight multiset, the RV sizing rule's CAGR and Sharpe were typical; MDD was not better than the random-assignment distribution. Its volatility was lower than all 250 random assignments.

**PM interpretation:** RV ranking can be a targeted volatility-suppression mechanism. It has not demonstrated improved Sharpe, CAGR, capital efficiency or a superior general-purpose sizing rule. Do not convert RC-001 into automatic risk parity or position sizing. Separate lower realized volatility caused by holding more cash from true selection/weighting skill.

### 2.8 Data-quality exclusion

The research journal records an unadjusted T reverse-split issue. T-specific return and drawdown metrics affected by that series are invalid and quarantined from investment conclusions until the Research Agent/owner explicitly reopens the issue. This incident does not invalidate unrelated tickers. Do not reuse stale T backtest figures as evidence.

## 3. Global Macro research track

### 3.1 Global Macro EDA

**Status: descriptive only.** The EDA atlas covers the ten tradable research instruments and context markers, with processed daily histories ending 2026-12-01 in the published snapshot.

Findings:
- Heavy tails and skew are widespread. Thirteen series had excess kurtosis above 3; several had substantial skew, including RGBI and CNY/RUB.
- Absolute-return dependence is much stronger than signed-return dependence in many series. Eleven series were flagged for absolute-return dependence at selected lags.
- Rolling volatility varies materially through time; 29 rolling-volatility summaries had coefficient of variation above 0.5.
- Pearson/Spearman divergences and exploratory lead-lag patterns motivate specific conditional hypotheses, but the EDA itself has no p-values, multiple-testing correction, causal inference, fitted models, validated signals or backtests.
- State cutoffs in the EDA atlas are full-sample descriptive thresholds, not deployable point-in-time state rules.
- Brent, Copper and Gold retain vendor-continuous-series assumptions; results are not verified same-contract futures returns or executable futures P&L.

**PM interpretation:** heavy tails, volatility states and temporal instability are real design constraints. Descriptive cross-asset correlations and lead-lag maps must not be turned into live causal narratives or directional signals.

### 3.2 Stage 1 — H1 pooled simple Relative Strength

**Status: supported under the frozen H1 specification at H20; H5 failed.**

Ten-instrument Global Macro universe. The primary confirmatory family was RS20 × (Rank IC, Top5-All, Top5-Bottom5) × (H5,H20), Holm FWER family size six.

- H5: none of the three metrics passed the gate.
- H20: all three passed:
  - Rank IC mean 0.06438, 95% CI [0.01021, 0.11960], Holm p=0.0412.
  - Top5 minus All10 mean 0.005483, 95% CI [0.001482, 0.009493], Holm p=0.0276.
  - Top5 minus Bottom5 mean 0.010966, 95% CI [0.003092, 0.019185], Holm p=0.0276.

This is a forward-origin ranking-rule test, not a portfolio backtest, fitted model or executable P&L. No CAGR, Sharpe, MDD, turnover, sizing or costs were calculated. H20 evidence does not imply H5 usefulness.

### 3.3 Stage 1 — H1 intra-class Relative Strength

**Status: only the deliberately constructed rates_fx pair group passed; equities and crypto failed.**

H20 only, four-class Holm family:
- equities: mean 0.001268, 95% CI [−0.002204, 0.004679], Holm p=0.3678; failed.
- crypto: mean 0.006651, 95% CI [−0.000755, 0.014631], Holm p=0.1488; failed.
- rates_fx: mean 0.008812, 95% CI [0.004365, 0.013815], Holm p=0.0040; passed.

The rates_fx group consists of RGBI and CNY/RUB as a two-member relative-choice pair. It is heterogeneous and exploratory, not a natural asset class. Crypto has only two instruments, making its pairwise selection narrow. No portfolio metrics or costs were calculated. Do not generalize the rates_fx result to all rates/FX assets.

### 3.4 H1 pooled ML challengers

**Status: closed / killed as incremental challengers versus simple RS20 under the frozen H20 comparison.**

Pooled Logistic Regression and Ridge did not improve both primary ranking metrics. Rank IC deltas were negative for both; all Top5-All confidence intervals crossed zero; Holm-adjusted p-values were 1.0. Logistic proper-scoring diagnostics were slightly better than a constant prevalence baseline, but this did not translate into incremental ranking value. Simple pooled RS20 remains the research candidate; ML challengers are not rescued by probability metrics or post-hoc tuning.

### 3.5 H3-A volatility-state classification

**Status in Research Agent CURRENT_STATE: SURVIVED (conditionally).**

Pooled Logistic Regression classified whether future cumulative realized variance over H5/H20 exceeded the comparable past window. It uses own-history magnitude/volatility features, monthly walk-forward fitting and instrument identity. The report shows useful OOS association and classification diagnostics across instruments, but:
- the experiment had no explicit benchmark baseline by design;
- its circular-shift p-value tests forecast/class temporal association, not superiority over a competing baseline;
- initial PIT market-state stratification and neutral-zone robustness were not tested;
- it is not a directional return forecast, completed market-regime model, portfolio test or validated Risk Module.

**PM interpretation:** this is a conditional volatility-state information source, not a bull/bear market predictor. Use only with its original target/horizon and the current Research Agent status.

### 3.6 H3-B volatility estimation

**Research Agent CURRENT_STATE identifies EWMA(0.94) volatility estimation as SURVIVED and pooled GARCH/HAR challengers as KILLED under the tested research comparison.**

The target is cumulative future close-to-close squared log returns over H5/H20, not intraday realized volatility. In the OOS report, pooled expanding-window QLIKE was:
- H5: EWMA 0.5989, HAR 0.6033, GARCH 0.8047.
- H20: EWMA 0.4673, HAR 0.4385, GARCH 0.6829.

However, the separate direct EWMA-vs-HAR comparison did not establish a statistically significant winner:
- H5 delta EWMA−HAR −0.00441, 95% CI [−0.04443, +0.03063], Holm p=0.8171.
- H20 delta +0.02888, 95% CI [−0.00770, +0.06568], Holm p=0.2436.

Nineteen of 144 unique GARCH optimizer fits failed (13.2%). No H3-B result is a portfolio return test, risk-budget rule or demonstrated MDD/survival improvement.

**PM interpretation:** preserve the Research Agent's official status, but do not claim EWMA is decisively superior to HAR on the direct paired test or treat either as a ready Risk Module.

### 3.7 Stage 1 — H4 CNY/RUB direction/trend

**Status: tested H4 direction/trend specifications KILLED.**

CNY/RUB Momentum-20, LinReg slope-60, conditional sign-dependence and bounded ARIMA specifications did not establish the predeclared directional/return-prediction edge. For LinReg slope-60, H20 incremental MSE versus expanding mean was positive (worse), with Holm p=0.35; versus zero baseline MSE gain was also negative with Holm p=0.7257. Signed-return autocorrelation diagnostics do not establish predictive usefulness or a tradable edge.

### 3.8 Stage 2 — cross-market economic relationships

**Status: Batches 1–4 KILLED under their frozen specifications.**

- Batch 1: US rates → NASDAQ/S&P/BTC return prediction and cross-market realized-volatility transmission. The added features did not improve OOS prediction by the required practical/statistical criteria.
- Batch 2: oil-shock type / Brent×FX relationships for IMOEX and CNY/RUB. All three primary tests failed; Holm-adjusted p=1 for each.
- Batch 3: relative reaction speed (NASDAQ100→S&P500, BTC→S&P500, ETH→BTC). All three failed the H5 primary gate and the 1% MDE.
- Batch 4 / P4: IMOEX residual after Brent and CNY/RUB predicting RGBI. KILLED: H5 relative OOS MSE reduction −0.5851%, p=0.8435; H20 is secondary and cannot rescue H5.

**Interpretation:** these findings materially lower prior confidence in broad, simple cross-market return-transmission narratives for the tested pairs/features/horizons. They do not prove that no economic transmission exists or kill unrelated tail-risk, event-risk or factor-decomposition hypotheses.

### 3.9 Stage 2 — P5 pairwise dependence persistence

**Status: one pair survived, six others killed or insufficient.**

P5 tested past 60-observation pairwise correlation versus future H20 pairwise correlation, using seven fixed pairs, non-overlapping blocks, 9,999 circular shifts and Holm correction:
- NASDAQ100/S&P500: slope 0.5993; raw p=0.0003; Holm p=0.0021; SURVIVED.
- BTC/ETH: KILLED, Holm p=0.2824.
- Brent/Copper: KILLED, Holm p=0.1610.
- IMOEX/Brent: INSUFFICIENT due to no eligible non-overlapping blocks.
- IMOEX/CNYRUB: KILLED, Holm p=0.0846.
- IMOEX/RGBI: KILLED, Holm p=0.7134.
- CNYRUB/RGBI: KILLED, Holm p=0.7134.

The survivor is a persistence result for ordinary pairwise dependence. It is not directional prediction, causal transmission, return alpha, an approved factor, or Selector admission. Diagnostic chronology shows substantial weakening: observed slope was 0.518 in the first half versus 0.150 in the second half; correlation between past and future block dependence fell from 0.448 to 0.120. These slices are descriptive diagnostics, not separate tests.

### 3.10 Stage 3 research queue — not yet empirical findings

As of the 2026-12-15 Research Agent checkpoint, the approved order is **C4/C5 → H6 → C9**:
- C4: event/jump-risk feasibility and power gate.
- C5: joint-tail dependence / diversification failure.
- H6: broader shared market-state architecture.
- C9: factor/residual decomposition for NASDAQ100 and BTC.

C4/C5 begin with bounded feasibility/power gates; C9 is conceptually retained but has no frozen technical design. None of these is a survived hypothesis or usable signal yet. P5's NASDAQ100/S&P500 ordinary-correlation persistence does not automatically become C9 factor evidence.

## 4. Cross-track synthesis for Portfolio Agent

The strongest reusable conclusions are:

1. **Relative selection has more support than broad directional forecasting.** Russian-equity RS 240/60 and Target B + Ridge H20 have historical selector evidence; Global Macro RS20/H20 has a supported pooled H20 ranking result. These are separate universes and distinct estimands.
2. **Volatility/scale persistence is much more robustly observed than signed-return persistence.** This is a structural fact, not a free alpha signal.
3. **Risk ranking and risk sizing are different.** RC-001 supports future relative-volatility ranking, but the tested portfolio overlay mainly suppresses volatility through lower exposure and does not demonstrate improved Sharpe/CAGR/MDD versus randomized assignment.
4. **Simple cross-market stories have failed often in the tested Global Macro specifications.** Use lower prior confidence in broad transmission claims unless current evidence is specific and independently supported.
5. **The P5 NASDAQ100/S&P500 result is narrow and weakening over time.** It informs dependence monitoring, not direction or portfolio weights.
6. **Regime classifiers need their own evidence.** Russian Breadth×Dispersion failed to establish return differences. Global Macro H3-A is a conditional volatility-state result, not a return-regime classifier.
7. **Market structure matters.** Heavy tails, volatility clustering, changing PIT membership, high liquidity concentration, correlated names and instrument-specific data quality must shape risk interpretation.
8. **A historical portfolio backtest can look strong and still be unacceptable for live capital.** Ridge H20's historical CAGR/Sharpe advantage coexists with ~32% MDD, high turnover, imperfect execution/cost/dividend modeling and no live guarantee.

### How these findings enter daily PM compilation

- Current tool outputs determine current candidates and ranks. Historical research evidence informs how much evidential weight to give the type of signal, not which ticker to buy.
- Do not turn RS/Ridge rank into allocation weight. Do not use a fixed selector intersection or equal-weight basket.
- Do not infer broad market direction from volatility clustering, correlation persistence, descriptive EDA or one surviving pair.
- Use RV evidence to understand concentration and possible risk suppression, not as an automatic sizing formula.
- Use H3-A/H3-B only within their exact volatility-state/forecast targets and with current status from Research Agent.
- Negative results are active knowledge: they reduce confidence in the tested mechanism and prevent repeated narrative resurrection.
- Keep Research Agent status, Quant Tool output, historical evidence and Portfolio Agent's own conditional judgement visibly separate.
- A new hypothesis, changed target, new horizon or broader transfer requires a Research Agent test, not a PM reinterpretation.

## 5. Canonical source index

### Research Agent state and reusable knowledge
- `llm_memory/research_agent/CURRENT_STATE.md`
- `llm_memory/research_agent/KNOWLEDGE.md`
- `llm_memory/research_agent/CONTEXT.md`

### Russian-equity PIT TOP50 research
- `docs/research/RESEARCH_JOURNAL.md`
- `docs/research/eda2/results/compilation/EDA2_RESULTS_COMPILATION.md`
- `docs/research/hypothesis_research/results/dm001/DM001_RESEARCH_REPORT.md`
- `docs/research/hypothesis_research/results/dm001/falsifications/DM001_FALSIFICATION_REPORT.md`
- `docs/research/hypothesis_research/results/dm002/DM002_PART1_REPORT.md`
- `docs/research/hypothesis_research/results/rc001/RC001_PART1_REPORT.md`
- `docs/research/hypothesis_research/results/rc001/RC001_PART2_REPORT.md`
- `docs/research/models/results/rs_selector/RS_SELECTOR_FALSIFICATION_REPORT.md`
- `docs/research/models/results/stock_picking/LEVEL1_STAGE5_INFERENCE_REVIEW.md`
- `docs/research/models/results/stock_picking/RIDGE_H20_PORTFOLIO_TEST_REPORT.md`
- `docs/research/models/results/rs_rv_sizing/LAYER2_REVIEW_01.md`
- `docs/research/models/results/stock_picking/LEVEL2_REGIME_REVIEW.md`

### Global Macro research
- `docs/research/global_macro_trading/reports/eda/eda_atlas.md`
- `docs/research/global_macro_trading/reports/eda/eda_for_review.md`
- `docs/research/global_macro_trading/reports/eda/stage5_hypothesis_map.md`
- `docs/research/global_macro_trading/reports/eda/stage5_research_roadmap.md`
- `docs/research/global_macro_trading/reports/stage1_h1_pooled_rs_report.md`
- `docs/research/global_macro_trading/reports/stage1_h1_intra_class_rs_report.md`
- `docs/research/global_macro_trading/reports/stage1_h1_pooled_ml_comparison.md`
- `docs/research/global_macro_trading/reports/stage1_h3_a_logreg_report.md`
- `docs/research/global_macro_trading/reports/stage1_h3_b_volatility_report.md`
- `docs/research/global_macro_trading/reports/stage1_h3_b_ewma_har_comparison.md`
- `docs/research/global_macro_trading/reports/stage1_h4_a_trend_report.md`
- `docs/research/global_macro_trading/reports/stage2_batch2_primary_inference.md`
- `docs/research/global_macro_trading/reports/stage2_batch3_results.md`
- `docs/research/global_macro_trading/reports/stage2_batch4_p4_results.md`
- `docs/research/global_macro_trading/reports/stage2_p5_results.md`
- `docs/research/global_macro_trading/reports/stage2_p5_diagnostics.md`
- `docs/research/global_macro_trading/reports/stage3_priority_decision_2026-12-15.md`

**Update discipline:** revise this synthesis when Research Agent changes the canonical status or adds a completed result. Do not treat this file as more authoritative than the underlying report or current Research Agent state.
