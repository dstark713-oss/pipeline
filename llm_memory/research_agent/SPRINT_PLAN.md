# Sprint plan: Stage 4 global macro EDA

**Checkpoint:** 2026-12-10  
**Status:** Processing and commodity roll sensitivity review are closed. Stage 4.1 Edge Discovery remains active for the expanded horizon pass; Risk is not yet authorized.  
**Canonical design:** `docs/research/global_macro_trading/EDA_DESIGN.md`

## Sprint boundary

Implement and run a reproducible exploratory analysis on the accepted processed dataset and decision panel. Do not reopen data coverage, missingness, freshness, calendar or general quality audits unless a concrete defect materially invalidates a calculation.

Raw and processed SQLite databases remain immutable. Machine outputs go under `data/`; human-readable reports go under `docs/research/global_macro_trading/reports/`.

## Approved EDA modules

1. **Edge discovery:** instrument-level candidate predictability, momentum, continuation, mean reversion and directional persistence. Price series use log returns as the primary return representation. Current expanded grid: lookbacks 1,2,3,5,10,20,40,60,120,240; forward horizons 1,5,20,60; return autocorrelation lags 1,2,3,5,10,20,40,60,120,240. Report tradable assets separately from non-tradable markers.
2. **Risk profile:** instrument and market-system risk, including volatility, autocorrelation of absolute and squared log returns, volatility clustering, tails, downside behavior, drawdown depth/duration, regime-dependent risk, stress co-movement and unstable diversification.
3. **Cross-asset relationships:** economically motivated dependencies, asymmetry, nonlinear candidates and stability. Correlations only on exact matching observation intervals.
4. **Lead/lag:** exploratory lags 1, 2, 3, 5, 10 and 20; target horizons 1, 5 and 20; accumulated moves and reverse direction.
5. **Market regimes:** rolling volatility/dependence, broad historical periods, high/low volatility and changing relationship structure.
6. **Hypothesis map:** economic mechanism, predictors, target, direction, horizon, regime, alternative explanation, model family and main risk.

Rates/yields are analyzed as changes in basis points, not log returns. Absolute/squared log returns are risk diagnostics, not substitutes for directional-return analysis. BTC/ETH Monday Friday-to-Sunday weekend returns remain separate from ordinary daily returns. CNYRUBF/IMOEXF remain volume proxies only.

## Commodity series assumption

Brent (BZ=F), Gold (GC=F) and Copper (HG=F) remain in the universe as Yahoo vendor continuous-futures proxies. Use them as predictors and targets where economically relevant under explicit `VENDOR_CONTINUOUS_ASSUMPTION`. Do not describe them as verified same-contract returns or validated executable futures P&L. This limitation is not a reason to exclude them from modeling.

The decision-panel builder now creates their forward targets under `VENDOR_CONTINUOUS_ASSUMPTION` when continuity is intact. Rebuild the panel whenever the horizon grid changes; do not silently reuse a panel without H=60.

## Execution sequence

1. Inspect the existing panel schema and EDA-related code paths only as needed to implement the approved design.
2. Correct return representation and diagnostics: log returns for price series; basis-point changes for yields.
3. Enable commodity forward targets under the explicit vendor continuous-series assumption.
4. Implement the six EDA modules with exact interval alignment and clear distinction between edge discovery and risk characterization.
5. Add focused regression tests for return calculations, interval alignment, commodity target status and volume-proxy exclusion.
6. User runs tests and local analysis; pushes the generated report.
7. Review evidence, identify a small set of falsifiable Stage 5 hypotheses, and close EDA.

## Out of scope

- Repeating Stage 1–3 data audits.
- New downloads or rebuilding the accepted dataset without a concrete material defect.
- Strategy backtests, portfolio optimization, parameter optimization or final ensemble construction.
- Mass significance testing, trading signals or claims that exploratory patterns are validated edges.
- Treating vendor continuous commodity returns as verified contract-level returns.
- Changes to the existing Russian-equities quantitative pipeline.

User runs local scripts/tests. Do not claim runtime success without observed logs or pushed artifacts.

## 2026-12-10 — Active work package: Stage 4.1 Edge Discovery

The user explicitly chose sequential research modules: finish and review Edge Discovery before starting the separate Risk module. Computational work inside the active module should be aggressively vectorized/parallelized; module boundaries and conclusions must remain separate.

Implemented on main:
- `scripts/global_macro_research/edge_discovery.py`
- `scripts/global_macro_research/tests/test_edge_discovery.py`
- Decision-panel commodity forward targets now use `VENDOR_CONTINUOUS_ASSUMPTION` when continuity is intact; the regression test was updated.
- Trailing momentum calculations use vectorized NumPy arrays and as-of search, not repeated Python scans.

Scope of Stage 4.1:
1. Price-series log-return autocorrelation at lags 1, 2, 3, 5, 10, 20, 40, 60, 120, 240.
2. Yield-change autocorrelation in bps.
3. Per-instrument trailing cumulative log move / yield change over 1, 2, 3, 5, 10, 20, 40, 60, 120, 240 observations versus same-instrument forward horizons 1, 5, 20, 60.
4. Pearson/Spearman association plus sign continuation/reversal rates, with N always reported; no p-values or significance claims.
5. BTC/ETH Monday Friday-to-Sunday return tested as a separate predictor.
6. Commodity targets included only with explicit `VENDOR_CONTINUOUS_ASSUMPTION`; volume proxies excluded.

No risk statistics, cross-asset correlations, cross-instrument lead/lag, regime analysis, or strategy tests in this work package.

User handoff commands:
```powershell
python -m unittest scripts.global_macro_research.tests.test_build_decision_panel scripts.global_macro_research.tests.test_edge_discovery -v
python -m unittest discover -s scripts/global_macro_research/tests -v
python -m unittest discover -s scripts/global_macro_research/downloads/tests -v
python scripts/global_macro_research/build_decision_panel.py
python scripts/global_macro_research/edge_discovery.py
```

Expected human report: `docs/research/global_macro_trading/reports/edge_discovery.md`. Machine CSVs stay under `data/gm_dataset/edge_discovery/` and are not committed. User runs local tests/builds; no runtime success is claimed until logs/report are pushed and reviewed. Do not start Risk until the expanded Stage 4.1 results are reviewed and accepted.



## 2026-12-10 — Edge report review: duplicate interval labels found

The first pushed `edge_discovery.md` is **not accepted as final evidence**. Review found that the momentum association loop counted multiple calendar decision dates that mapped to the same predictor observation interval and the same forward target interval. This is visible in the report itself: US13W momentum rows report N up to 12,737, while the instrument has only 9,224 return observations. The repeated weekend/closed-market labels inflate N and can reweight the association coefficients.

Correction committed:
- `edge_discovery.py` now reads the target's exact start/end close dates and deduplicates each observation by the tuple (predictor start date, predictor end date, target start date, target end date).
- A regression test verifies that repeated calendar labels for the same interval pair are counted once, while genuinely different target intervals remain distinct.
- Commits: implementation `d9f5a4c0e1880c6444e74ee3f0896a9b98192c31`; test `d9f54cd3fd280a78c93950fc70ca1f54215eef3b`; panel-schema field-name alignment `179488f65cae366098a09b136cc694b759d17097`.

The existing report was generated before this correction and its momentum N/correlations/ranking are superseded. Return autocorrelation and instrument inventory are not affected by this specific deduplication issue. User must pull latest main, rerun focused/full tests and regenerate `edge_discovery.md`; review the new report before closing Stage 4.1. Do not start Risk yet. Agent has not run the tests or the analysis locally.


## 2026-12-10 — Stage 4.1 closed; Stage 4.2 Risk authorized

Stage 4.1 report reviewed after interval-pair deduplication and accepted as exploratory descriptive output. Findings and limitations are recorded in `docs/research/global_macro_trading/JOURNAL.md` and `llm_memory/research_agent/CURRENT_STATE.md`. Next active work package: Stage 4.2 Risk, standalone report and calculations. Do not mix risk metrics into the completed Edge report. Do not describe the four candidates as validated edges. No test-suite pass is claimed because no CI run or console log was available.


## 2026-12-10 — Expanded Stage 4.1 own-series edge grid

User clarified the taxonomy: 10 tradable asset series (CNYRUB_TOM, IMOEX, RGBI, S&P 500, Nasdaq 100, BTC, ETH, Brent, Gold, Copper) and five non-tradable markers (VIX, DXY, US10Y, US5Y, US13W). The accepted spot/index research representation is intentional; do not impose a futures-contract requirement or frame this as derivatives arbitrage. Yahoo commodity continuous series remain included under VENDOR_CONTINUOUS_ASSUMPTION. CNYRUBF/IMOEXF remain volume proxies.

The first short-window pass was not sufficient for the user's several-days-to-months horizon. Expanded the own-series grid:
- Lookbacks: 1, 2, 3, 5, 10, 20, 40, 60, 120, 240 observations.
- Forward horizons: 1, 5, 20, 60 observations.
- Return autocorrelation lags: 1, 2, 3, 5, 10, 20, 40, 60, 120, 240.
- Asset and marker findings are explicitly separated in report and CSV.
- Every asset/marker receives a per-instrument report section, including instruments with no qualifying N>=100 candidate.
- BTC/ETH weekend predictor deduplication uses exact Friday-to-Sunday and forward target intervals.
- Decision panel must be rebuilt because H=60 labels are new.

The report must distinguish descriptive association from independent evidence. Adjacent overlapping windows remain dependent even after exact duplicate interval pairs are removed. No p-values, holdout claims, strategy P&L or risk analysis are added to this stage.


## 2026-12-10 — Superseding work package: modular EDA

This supersedes the prior “Stage 4.1 then Stage 4.2 Risk” sequence and the previously outlined five/six-step EDA plan. The own-series momentum/reversal work is closed as a limited screen, not as broad EDA; its findings are not a conclusion that other edge classes are absent.

Next implementation: one modular EDA package under scripts/global_macro_research/eda/, covering the approved descriptive blocks across all accepted instruments, producing per-module outputs and a synthesized data atlas/model-design implications. Machine artifacts: data/gm_dataset/eda/; human reports: docs/research/global_macro_trading/reports/eda/.

EDA describes distributional, temporal, dependence, volatility/risk, cross-asset, lead/lag, regime and conditional properties to inform plausible model families, feature constructions and falsifiable follow-up questions. It is not a momentum-only investigation, broad parameter search, signal ranking, mass significance testing, or strategy validation.

Exclude the information-structure block. Fundamental data are not used as features. Close-time/availability alignment is handled by decision-panel construction, not duplicated in EDA; only reopen if a concrete panel defect is demonstrated. Do not repeat closed Stage 1–3 audits without a material defect. User executes locally; only report success after actual outputs/logs are pushed.


## 2026-12-10 — Implementation handoff

The modular descriptive EDA package is committed on main. Pull and run the focused unittest module, then run `python -m scripts.global_macro_research.eda.run`. Inspect the Data Atlas plus seven machine CSV outputs. Do not treat generated retrospective associations as validated edge; only after user review should a compact falsifiable Stage-5 hypothesis backlog be prepared. No Risk-only stage and no old sequential EDA plan.
