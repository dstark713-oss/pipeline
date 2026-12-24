# Stage 4 — EDA design

**Status:** executed and closed on 2026-12-10/11. This document records the approved design for the completed descriptive Stage 4 EDA pass; it is retained as the historical specification, not an open task.

## Purpose

Find economically meaningful structures and candidate sources of predictive edge, while independently characterizing the risks of the instruments and the cross-asset system. EDA is exploratory: it does not establish statistical significance, validate a strategy, or demonstrate executable P&L.

Data coverage, missingness, freshness, source history, calendar quality and processing correctness belong to Stages 1–3. They are not recurring EDA modules. Do not reopen the completed data audit without a concrete defect that materially affects the analysis.

## Module 1. Edge discovery: instrument-level behavior

Question: where might there be a repeatable, economically interpretable source of predictability?

Study:
- Log returns for price series: r_t = ln(P_t / P_{t-1}).
- Autocorrelation of log returns across relevant lags.
- Momentum, continuation and mean-reversion candidates.
- Short- and long-horizon cumulative moves and directional persistence/reversal.
- Predictability candidates at horizons relevant to the research program.
- Yield/rate series are analyzed as changes in basis points, not log returns.
- Simple returns may be retained as a supplementary representation where useful for economic interpretation or comparison with existing calculations.

Keep the focus on directional or magnitude predictability. Do not let volatility characterization and general risk statistics consume this module.

## Module 2. Risk profile: instruments and market system

Question: what can go wrong even if a candidate edge exists?

Instrument-level analysis:
- Volatility across short and long horizons; changes in volatility.
- Autocorrelation of absolute and squared log returns for price series.
- Volatility clustering and persistence.
- Distribution tails, skewness, kurtosis and extreme moves.
- Downside behavior: frequency, magnitude and persistence of negative moves; sequences of adverse moves.
- Historical drawdown depth and duration as path characteristics.
- Changes in risk across market regimes.

Cross-asset/systemic risk analysis:
- Co-movement during extreme market moves.
- Correlation increases or breakdowns under stress.
- Concentration of exposures and unstable diversification relationships.
- Whether risk relationships differ between positive and negative market conditions.

For rates/yields, use basis-point changes and corresponding absolute/squared change diagnostics rather than log returns.

This module characterizes instrument and market-system risk. It does not calculate VaR or expected drawdown for a future strategy that has not yet been defined, and it does not substitute for the later portfolio backtest and risk controls.

## Module 3. Cross-asset relationships

Study economically motivated blocks:
- Global risk assets: S&P 500, Nasdaq 100, BTC, ETH and VIX.
- Monetary/financial conditions: US Treasury yields, DXY and related rate markers.
- Commodities: Brent, Gold and Copper.
- Russian market: IMOEX, RGBI and CNY/RUB.

Analyze:
- Return/change correlations and their stability.
- Positive/negative asymmetry.
- Nonlinear relationships and interaction candidates.
- Relationships across regimes and during stress.

Only compare correlations over exactly matching observation intervals. Full-sample correlations are descriptive, not predictive evidence.

## Module 4. Lead/lag relationships

Explore candidate lags of 1, 2, 3, 5, 10 and 20 observations, and target horizons of 1, 5 and 20 observations.

Check:
- Directional lead/lag candidates between economically related markets.
- Accumulated moves over the selected lag windows.
- Reverse-direction relationships.
- Whether a relationship is concentrated in particular regimes.

This is exploratory mapping, not mass significance testing or final feature selection.

## Module 5. Market regimes and time variation

Study:
- Rolling volatility and rolling cross-asset relationships.
- Broad historical periods and changes in market structure.
- High- and low-volatility conditions.
- Asymmetry between rising and falling markets.
- Stability and failure of candidate relationships over time.

Do not turn regime boundaries into optimized trading thresholds at this stage.

## Module 6. Hypothesis map

For each candidate, record:
- Economic mechanism.
- Predictor(s) and target instrument.
- Expected direction.
- Forecast horizon.
- Conditions/regime in which it should operate.
- Alternative explanations and possible confounders.
- Candidate model family.
- Main risk and the evidence still needed to test it.

The output is a ranked backlog of explicit, falsifiable Stage 5 hypotheses, not a list of presumed edges.

## Return conventions

- Price series: log returns are the primary return representation for univariate autocorrelation and comparable return-based diagnostics.
- Yield/rate series: first differences in basis points.
- Absolute and squared log returns are volatility/risk diagnostics, not substitutes for directional-return analysis.
- Preserve exact interval start/end dates. Do not compare asynchronous or stale intervals as if they were synchronized.
- BTC/ETH Monday Friday-to-Sunday weekend returns remain a separate feature and must not be merged into ordinary daily returns.

## Commodity continuous-series assumption

Brent (BZ=F), Gold (GC=F) and Copper (HG=F) remain in the research universe. The available Yahoo continuous-futures series will be used as predictors and targets where economically relevant, under an explicit **VENDOR_CONTINUOUS_ASSUMPTION**.

This is an accepted modeling assumption, not a claim that the observations are verified same-contract prices. Results involving these series must retain that limitation in their interpretation. Do not exclude the series merely because roll methodology is unvalidated; do not describe their returns as validated same-contract returns or their results as validated executable futures P&L. If a later trading construction depends on actual contract exposure, contract identity and roll reconstruction become a separate gate before predictive validation/backtesting.

CNYRUBF and IMOEXF remain volume proxies only and are not price predictors or price targets.

The decision-panel builder now creates commodity forward targets with status VENDOR_CONTINUOUS_ASSUMPTION when continuity is intact. Rebuild the decision panel after changes to the target-horizon grid; do not silently reuse a panel that lacks the requested horizons.

## Expanded instrument-level edge grid (2026-12-10)

The user clarified the asset taxonomy and accepted research representation:
- Tradable asset series: CNYRUB_TOM, IMOEX, RGBI, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold and Copper.
- Non-tradable markers: VIX, DXY, US10Y, US5Y and US13W.
- Spot/index series are intentionally used as research proxies for the corresponding assets. Do not reject or downgrade a finding merely because the data series is not a futures contract; this program seeks predictive structure, not derivatives arbitrage.
- Brent, Gold and Copper remain Yahoo vendor continuous series under the already accepted assumption.
- CNYRUBF and IMOEXF remain volume-only proxies.

The expanded own-series grid uses lookbacks 1, 2, 3, 5, 10, 20, 40, 60, 120 and 240 usable-observation intervals; forward horizons 1, 5, 20 and 60 usable observations; and return autocorrelation lags 1, 2, 3, 5, 10, 20, 40, 60, 120 and 240. The 1/5/20 short windows remain for continuity with the first pass. Asset and marker results must be shown in separate groups. Marker persistence is not itself a trading edge; marker-to-asset prediction belongs to later cross-asset and lead/lag modules.

For BTC/ETH weekend predictors, deduplicate on exact Friday-to-Sunday predictor interval plus exact forward target interval. For all other predictors, deduplicate on exact predictor start/end and target start/end. Report the count as unique interval pairs, not independent samples; overlapping but non-identical intervals remain dependent.

## Two-pass execution

1. **Exploration:** generate descriptive distributions, dependency maps, lead/lag maps and regime views. Avoid broad parameter searches and significance fishing.
2. **Research selection:** identify a small set of economically defensible candidates, write explicit Stage 5 hypotheses and specify what evidence could falsify each one.

## Out of scope

- Repeating the Stage 1–3 data audit.
- New data downloads or rebuilding the accepted raw/processed dataset without a concrete defect.
- Strategy backtests, portfolio optimization, parameter optimization or final ensemble construction.
- Mass significance testing and trading signals.
- Claims that an exploratory pattern is a validated edge.


## User correction — modular EDA scope (2026-12-10)

The prior staged sequence is withdrawn. The next implementation is a coordinated modular EDA package over the full approved universe, not sequential narrow investigations and not a momentum-centered hypothesis sweep. EDA's deliverable is a descriptive atlas of observed data properties plus explicit implications for model design (plausible model families, feature structures, conditioning variables, and falsifiable questions). A descriptive pattern is not automatically predictive edge.

Modules should cover distributional shape/tails; temporal properties and structural variation; linear, nonlinear and conditional dependence; volatility/risk characteristics; cross-asset relations; lead/lag structure; regimes/time variation; and conditional behavior. Produce module-level machine outputs and reports plus an integrated synthesis.

**Excluded:** the information-structure block. Fundamental data are not used as model features. Close/availability timestamp alignment is expected to be addressed by the decision-panel builder and is not an EDA block; reopen only for a concrete panel defect. Do not repeat closed data-quality audits absent a material defect.

The own-series momentum/reversal screen is closed as a limited screening pass only. It is not full EDA and does not support a conclusion that assets without self-momentum have no edge.

Implementation target was `scripts/global_macro_research/eda/`; human reports belong in `docs/research/global_macro_trading/reports/eda/`; machine outputs belong in `data/gm_dataset/eda/`. The broad EDA implementation and descriptive atlas are complete and closed. This design remains methodology/provenance, not an open implementation task. Do not repeat broad EDA or data-quality audits without a documented material defect.
