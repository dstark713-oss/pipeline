# Current Research State

**Last consolidated:** 2026-12-15 (intra-class RS result reviewed)  
**Primary program:** Global Macro Tool  
**Repository:** `dstark713-oss/pipeline`, branch `main`

This file is the compact operational checkpoint. Detailed history belongs in [JOURNAL.md](../../docs/research/global_macro_trading/JOURNAL.md); frozen methods and full results remain in their linked design/report files. Historical entries in the former version of this checkpoint were duplicated and sometimes contradicted later decisions; they have been consolidated here, not erased from the journal or evidence reports.

## Current decision and next work

- **Stage 0 / data foundation:** closed. First-cycle data acquisition, processing, point-in-time decision panel and common research protocol are accepted.
- **Stage 4 EDA:** closed as descriptive research only. It is not predictive validation, causal identification or strategy evidence.
- **Stage 1:** active hypothesis testing.
- **Immediate active line:** H1 pooled inter-class simple Relative Strength, with RS20 lookback and **H20 forecast horizon**.
- **H5:** failed its predeclared primary gate. It is closed for this specification.
- **H20:** passed all three registered statistical metrics after Holm correction. The user has decided to continue research from H20. Treat it as a working research signal, not a production strategy or independently validated edge.
- **Pooled ML contour (LogReg + Ridge): CLOSED / KILLED as incremental challengers.** Both user-run H20 OOS reports were reviewed on 900 matched dates; neither showed incremental ranking value over simple RS20. Combined Holm-adjusted p-values are 1.0 for all four confirmatory tests. Consolidated result: [stage1_h1_pooled_ml_comparison.md](../../docs/research/global_macro_trading/reports/stage1_h1_pooled_ml_comparison.md). Do not post-hoc tune or expand model families to rehabilitate this contour.
- **Intra-class RS20 / H20 Top-1: reviewed, only rates_fx passed.** User-run full frozen report reviewed: equities, crypto and commodities fail their class-level Holm gates; heterogeneous RGBI+CNY/RUB passes (n=4,587, mean selected-leader excess +0.00881234 log-return per H20 label, 95% CI [+0.00436455,+0.013815], Holm p=0.004). This is a relative-choice result inside a deliberately heterogeneous two-name group, not standalone alpha, a natural sector effect or executable strategy. Full report: [stage1_h1_intra_class_rs_report.md](../../docs/research/global_macro_trading/reports/stage1_h1_intra_class_rs_report.md). Branch result is reviewed; no follow-up robustness/portfolio experiment has been approved.
- **No portfolio metrics or sizing yet** for this RS study. No Sharpe, CAGR, MDD, equity curve, turnover, costs, P&L or allocation claims.

## H1 pooled inter-class RS — reviewed result

Report: [stage1_h1_pooled_rs_report.md](../../docs/research/global_macro_trading/reports/stage1_h1_pooled_rs_report.md)  
Frozen design: [stage1_h1_relative_strength_design.md](../../docs/research/global_macro_trading/reports/stage1_h1_relative_strength_design.md)  
Implementation: `scripts/global_macro_research/h1_pooled_rs.py`  
Tests: `scripts/global_macro_research/tests/test_h1_pooled_rs.py`

Frozen rule:
- Fixed ten-instrument pool: IMOEX, BTC, ETH, Nasdaq 100, S&P 500, Copper, Brent, Gold, RGBI, CNY/RUB.
- RS20 is the primary trailing feature; RS60 is descriptive only.
- Strict-prior point-in-time features, maximum source age three calendar days, complete ten-name feature/target cross-sections.
- H5 and H20 labels come from the canonical decision panel's `forward_targets`; no local reconstruction.
- Date-level Spearman Rank IC, Top5-All and Top5-Bottom5 spreads; cutoff ties are excluded from Top-5 spread metrics.
- Circular moving-block bootstrap over the full decision calendar, 40 calendar-day blocks, 9,999 repetitions; Holm family size six; minimum 800 eligible dates.
- No fitted model and no portfolio simulation.

Observed report values:

| Metric | H5 | H20 |
|---|---:|---:|
| Rank IC | 0.02005 | 0.06438 |
| Rank IC Holm p | 0.1112 | 0.0412 |
| Top5 − All10 | 0.001293 | 0.005483 |
| Top5 − All10 Holm p | 0.0858 | 0.0276 |
| Top5 − Bottom5 | 0.002586 | 0.010966 |
| Top5 − Bottom5 Holm p | 0.0858 | 0.0276 |
| Eligible dates | 2,813 | 2,732 |

Gate rule: positive mean, lower 95% CI above zero, Holm-adjusted one-sided p < .05 and at least 800 observations. H5 fails. H20 passes all three metrics:
- Rank IC 95% CI [0.01021, 0.11960].
- Top5-All 95% CI [0.001482, 0.009493].
- Top5-Bottom5 95% CI [0.003092, 0.019185].

**Interpretation:** H20 is a statistically supported continuation candidate under the frozen historical forward-origin evaluation. It is not an untouched holdout. Holm correction covers the registered six-test family, not the entire prior research path. The result is not a portfolio backtest and does not establish executable P&L.

The original design declared H5 primary and H20 secondary, with H20 unable to rescue H5. That original gate remains unchanged in the historical record. The subsequent owner decision is a forward-looking scope change: H5 is closed; H20 becomes the active horizon for subsequent research. Do not rewrite the original test hierarchy or present H20 as if it had been the original primary.

Runtime provenance: the user ran the local experiment and committed the generated report. The assistant reviewed the committed report and code; it did not independently run the local SQLite experiment or local unit tests. The pandas DataFrame column/method collision was fixed in commit `c554dd5`; the annual-summary test fixture was fixed in `26829fe`. The report was pushed in a subsequent commit. Do not infer CI success from these commits.

## Other completed Stage 1 findings

- **H3-A pooled Logistic Regression:** Conditionally Survived as a binary volatility-direction/state signal. It is not directional alpha and not a validated risk-sizing module. Full results: [H3-A report](../../docs/research/global_macro_trading/reports/stage1_h3_a_logreg_report.md).
- **H3-B continuous volatility:** pooled GARCH is not supported as a universal model. HAR-RV was Killed under the frozen direct EWMA comparison. EWMA(0.94) remains a pragmatic working estimator/benchmark, not a proven winner or validated sizing module. Full results: [H3-B report](../../docs/research/global_macro_trading/reports/stage1_h3_b_volatility_report.md) and [EWMA/HAR comparison](../../docs/research/global_macro_trading/reports/stage1_h3_b_ewma_har_comparison.md).
- **C1 external associations into IMOEX/RGBI:** closed Not Survived under the tested linear incremental-prediction specification. Do not revive through feature fishing.
- **H4-A CNY/RUB Momentum-20 and LinReg-slope-60:** both failed the frozen H20 incremental OOS criteria.
- **H4-A2 CNY/RUB signed-return dependence:** initial asymptotic Ljung–Box significance did not survive the conditional sign-randomization sensitivity. No general claim that all serial dependence is absent.
- **H4-A3 CNY/RUB bounded ARIMA:** Killed under the frozen ARIMA(p,0,q), p/q≤1, monthly expanding-WF specification. No post-hoc sign inversion, higher-order expansion or further CNY/RUB fishing.
- Do not reopen C1/H4 or repeat broad data audits without a concrete, narrow methodological defect.

## Global Macro Tool architecture

- Fixed tradable research universe: IMOEX, BTC, ETH, Nasdaq 100, S&P 500, Copper, Brent, Gold, RGBI and CNY/RUB.
- H-modules produce standardized forecasts, state descriptors or risk estimates.
- Selector evaluates conditional usefulness, redundancy, conflicts, reliability and abstention. It is downstream of H-modules and does not set final asset weights.
- Sizing & Portfolio constructs a joint target allocation for the tool's own persistent **virtual portfolio**.
- Maximum five simultaneous virtual positions; zero to five are allowed.
- Initial Selector challengers: Ridge / Elastic Net. Boosting only after a separate rationale and approval. No PPO/RL or black-box weight prediction as the starting point.
- No broker API, automated order placement or real-account management. Real execution remains with the owner.

## Methodological invariants

- Decision timestamp approximation: 00:05 UTC on date D; features use observations dated strictly before D.
- H means usable observations, not identical calendar days or certified exchange sessions.
- Crypto weekends remain. No synthetic bars, forward fill or zero-return imputation.
- CNYRUBF and IMOEXF are volume-only proxies, not price instruments.
- Brent, Gold and Copper retain `VENDOR_CONTINUOUS_ASSUMPTION`; not verified same-contract futures returns or executable futures P&L.
- Chronological walk-forward where model fitting applies; purge/embargo overlapping labels; compare matched OOS dates.
- Holm FWER for registered confirmatory families; BH FDR for exploratory families; inference must respect serial dependence.
- Raw/processed databases and bulky machine outputs remain local and out of Git.

## Evidence language

- **Proposed:** idea only.
- **Approved:** design/implementation authorization granted.
- **Committed:** code or documentation exists in Git.
- **User-run:** user reports local execution or commits generated outputs.
- **Reviewed:** assistant inspected artifacts, without reproducing execution.
- **Runtime-verified:** actual execution output was observed.
- A commit is never proof that tests or local experiments passed.

## Canonical navigation

- Program index: [Global Macro README](../../docs/research/global_macro_trading/README.md)
- Protocol: [Stage 0 research protocol](../../docs/research/global_macro_trading/STAGE_0_RESEARCH_PROTOCOL.md)
- Process: [PROCESS.md](../../docs/research/global_macro_trading/PROCESS.md)
- Workflow: [WORKFLOW.md](../../docs/research/global_macro_trading/WORKFLOW.md)
- Architecture: [ARCHITECTURE.md](../../docs/research/global_macro_trading/ARCHITECTURE.md)
- Journal: [JOURNAL.md](../../docs/research/global_macro_trading/JOURNAL.md)
- Roadmap: [Stage 5 roadmap](../../docs/research/global_macro_trading/reports/eda/stage5_research_roadmap.md)
- Research Agent role: [CONTEXT.md](CONTEXT.md)
- Reusable Russian-equity findings: [KNOWLEDGE.md](KNOWLEDGE.md)

## Separate portfolio and legacy tracks

Portfolio decisions, real-account context and execution governance belong to `llm_memory/portfolio_agent/`; do not copy them into this research checkpoint. Earlier Russian-equity TOP50/RS and fundamental research remain separate tracks. Their findings are not Global Macro evidence.


## H1 pooled Logistic Regression H20 — implementation committed, run pending

Approved specification and implementation:
- Design: [stage1_h1_pooled_ml_design.md](../../docs/research/global_macro_trading/reports/stage1_h1_pooled_ml_design.md), section 13.
- Code: scripts/global_macro_research/h1_pooled_logreg.py.
- Tests: scripts/global_macro_research/tests/test_h1_pooled_logreg.py.
- README run instructions: scripts/global_macro_research/README.md.

Frozen parameters:
- Features RS20_rank and RS60_rank, ascending average percentile rank (average_rank - 1) / 9.
- Binary H20 future top-five label; dates tied at the realized fifth/sixth cutoff are excluded from training and LogLoss/Brier, but remain eligible for ranking evaluation.
- Primary L2 Logistic Regression C=10; solver lbfgs; fit_intercept=True; class_weight=None; max_iter=1000; tol=1e-8.
- StandardScaler fit on training rows only.
- Monthly expanding WF; at least five calendar years and 800 eligible training dates (cross-sections, not rows); all ten H20 target intervals must mature strictly before the OOS month.
- C=1 is a same-fold descriptive sensitivity control, not a challenger or Selector input.
- Paired bootstrap vs simple RS20: full canonical calendar, block 40 calendar days, 9,999 repetitions, seed base 20261215. Holm family size four remains pending Ridge.

Commit sequence:
- Model implementation: f8363a8.
- Synthetic tests: 806c05f.
- Exclude tied score cutoffs from selection diagnostics: 02918b5.
- Add C=1 sensitivity control: b5c5d7e.
- Fix complete cross-section validation: c9134c4.
- Add top-five hit-rate and class diagnostics: 1606bc3.
- Wire class diagnostics into report: 17d7359.
- Extend tests for class diagnostics: 825f086.
- Freeze approved design: 12739d1.
- Record exact bootstrap seeds in metadata: 3faf85f.
- Align design status with committed implementation: 1e08be4.
- README run instructions and class diagnostics output: 644aa8d.

Runtime status: assistant has not run local tests or the user's SQLite experiment. Do not treat commits as runtime verification.


### 2026-12-15 — pooled LogReg unit-test fixture correction

User-run unit tests exposed an invalid synthetic fixture in test_rank_ic_retained_when_score_cutoff_tied: it supplied raw rank scores 0..9 to evaluate(), while evaluate() also calculates LogLoss/Brier and therefore correctly expects probability predictions in [0,1]. Production predictions come from predict_proba and were not implicated by this traceback. The fixture now uses probabilities in [0,1] while preserving an exact tie at the predicted fifth/sixth score cutoff. Test fix commit: c370799a1cc54f5e64a552c27c28782fe19421d0. Awaiting user rerun; no local execution claimed.


### 2026-12-15 — Second pooled LogReg test-fixture correction

The first fixture correction still failed its intended assertion: the test did not reliably establish the exact score tie after panel construction/reordering. Replaced positional .loc mutation with an explicit instrument-ID-to-probability mapping, then added precondition assertions on the exact ASSET_IDS-ordered vector: cutoff_tie must be true and all values must lie in [0,1]. This isolates fixture construction from incidental DataFrame row order and directly verifies the condition the evaluator receives. Commit: bbffbfc963740c95d965a8db9ca28f8d1d7e80e6. Awaiting rerun; no local execution claimed.


### H1 pooled Ridge H20 — implementation committed, runtime pending (2026-12-15)

User authorized implementation after reviewing pooled LogReg, whose interim OOS comparison showed negative Rank IC delta and effectively zero Top5-All delta versus RS20. Implemented the frozen Ridge challenger:
- code: `scripts/global_macro_research/h1_pooled_ridge.py`
- tests: `scripts/global_macro_research/tests/test_h1_pooled_ridge.py`
- fixed alpha=1, predictors RS20_rank / RS60_rank, continuous H20 realized-return percentile-rank target, average ties retained;
- monthly expanding WF, five calendar years + 800 eligible decision dates, strict label-maturity purge;
- train-only scaling of X and y, inverse-transform OOS prediction;
- paired Rank IC and Top5-All comparison vs frozen simple RS20; full-calendar circular MBB block 40, 9,999 reps; combined Holm family size four pending final three-way review.

Commands:
`python -m unittest scripts.global_macro_research.tests.test_h1_pooled_ridge -v`
`python -m scripts.global_macro_research.h1_pooled_ridge`

Commits: script `f7492f78b70f7e1679032640720c6663143a5c67`; tests `7b46bd9e55c42ce76237d498eb7d01cf3cd8e8ef`. Assistant has not run local tests or SQLite. Wait for user test and report before three-way comparison/final Holm.



## H1 pooled ML contour — final reviewed result (2026-12-15)

- LogReg H20 and Ridge H20 were user-run and reports committed; assistant reviewed report artifacts, not local runtime.
- Both used 900 matched OOS dates versus frozen simple RS20.
- LogReg delta Rank IC -0.00457912 (95% CI [-0.00929629, -0.000744314]); Top5-All +0.00000793816 (CI [-0.000148608, +0.000155361]).
- Ridge delta Rank IC -0.00514478 (CI [-0.011437, +0.000895812]); Top5-All +0.0000609963 (CI [-0.000275416, +0.000520796]).
- Combined Holm family of four positive-improvement tests: adjusted p=1.0 for every test. Neither model meets advancement gate. Pooled ML contour closed; no post-hoc model/feature/parameter fishing. Simple RS20/H20 remains a research candidate only. Intra-class RS20/H20 Top-1 is now implemented and committed; its local tests and SQLite run are pending.


## Intra-class RS20 H20 — implementation committed, run pending (2026-12-15)

- Code: `scripts/global_macro_research/h1_intra_class_rs.py`; tests: `scripts/global_macro_research/tests/test_h1_intra_class_rs.py`.
- Frozen groups: equities (IMOEX/Nasdaq100/S&P500), crypto (BTC/ETH), commodities (Copper/Brent/Gold), rates_fx (RGBI/CNYRUB). The latter is a deliberate heterogeneous two-name comparison, not a natural asset class.
- RS20 score, H20 target only; top-1 selection within each group. H5 not added after pooled ML failure. Top-score ties abstain, no ticker-order tie-break.
- Primary class metric selected leader H20 cumulative log return minus equal-weight class mean; four class tests, circular MBB 40 calendar days, 9,999 reps, Holm family 4; min 800 class-date observations. Pairwise crypto hit diagnostics descriptive.
- Local tests and SQLite run not executed by assistant. Await user results/report review.
