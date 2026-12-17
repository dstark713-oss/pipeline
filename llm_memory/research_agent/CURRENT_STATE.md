# Current Research State

**Last consolidated:** 2026-12-17  
**Primary program:** Global Macro Tool  
**Repository:** `dstark713-oss/pipeline`, branch `main`

This is the compact operational checkpoint. Detailed history belongs in [JOURNAL.md](../../docs/research/global_macro_trading/JOURNAL.md); frozen methods and full results remain in their linked design/report files. Historical detail is not duplicated here.

## Current decision and next work

**Stage 2 / Batch 1–5 is closed.** Batch 1–4: all tested relationships KILLED. P5: 1 SURVIVED (NASDAQ100/S&P500), 5 KILLED, 1 INSUFFICIENT. P5 diagnostic audit PASS. The survivor is a historical dependence finding, not alpha or automatic Selector admission. Superseding Stage 3 order is **C4 Marginal Tail Risk → H6 → C9**. C4 Marginal Tail Risk is FROZEN / OWNER APPROVED for all ten tradable instruments (H5/H20, VaR 5% primary, ES secondary). Approved models: EWMA-Gaussian, Gaussian GARCH(1,1), pooled Student-t GARCH(1,1) with shared nu>2, per-asset/horizon Quantile Regression with three fixed own-history features, and per-asset/horizon POT-GPD with the 90th-percentile train-only threshold. All POT threshold/parameters and all predictor transforms are train-only; target-end purge is mandatory. C4.0–C4.3 implementation stages are accepted (C4.3 focused tests user-reported PASS). C4.4 OOS comparison and inference protocol is FROZEN / OWNER APPROVED. Runner, scoring, bootstrap, calibration, support gates and deterministic readiness checks are now committed; focused user-run tests and readiness PASS are pending. OOS remains blocked until those checks pass and the runner is reviewed. C5 is deferred without a scientific verdict: no joint-tail design, pair map or compute. See [C4 Marginal Tail Risk design](../../docs/research/global_macro_trading/designs/stage3_c4_marginal_tail_risk_design.md). H2 is closed (Ridge and Logistic Regression on RS were already KILLED; no Boosting rerun). C7 is deprioritized, not scientifically KILLED. C9 is conceptually agreed only; technical design is not frozen. See [Stage 3 priority decision](../../docs/research/global_macro_trading/reports/stage3_priority_decision_2026-12-15.md).

- P4 frozen design: IMOEX residual after Brent and CNY/RUB only, tested against future RGBI; S&P 500 excluded. User-run report: [stage2_batch4_p4_results.md](../../docs/research/global_macro_trading/reports/stage2_batch4_p4_results.md). Result **KILLED**: H5 OOS N=2644, relative MSE reduction=-0.5851%, MDE 1% FAIL, paired block-bootstrap one-sided p=0.8435. H20 +0.6963% is secondary and cannot rescue H5.
- Batch 5 / P5: **CLOSED**. Seven approved pairs; past-60 vs future-H20 dependence; non-overlapping 80-observation blocks; 9,999 circular shifts (seed 29); Holm FWER 5%. Result: 1 SURVIVED (NASDAQ100/S&P500), 5 KILLED, 1 INSUFFICIENT. Diagnostic audit PASS. Full reports: `stage2_p5_results.md` and `stage2_p5_diagnostics.md`.

## Stage 3 / C4 execution status

- C4 Marginal Tail Risk design: FROZEN / OWNER APPROVED; all five model specifications and the 90% POT threshold approved.
- C4.0 code committed: `scripts/global_macro_research/stage3_c4_common.py`, `scripts/global_macro_research/stage3_c4_data_gate.py`; focused synthetic tests: `scripts/global_macro_research/tests/test_stage3_c4_data_gate.py`.
- C4.0 gate is read-only. It builds PIT H5/H20 cumulative-return targets, causal H3-B EWMA scales, monthly train-only 90th-percentile support counts, and target-overlap cluster diagnostics. It does not fit models or run OOS.
- User-run C4.0 Data Gate report is committed and reviewed: PASS across ten instruments × H5/H20 structural coverage. C4.1 baseline adapters (`stage3_c4_baselines.py`) and synthetic tests are committed; user reported all focused tests passed, so C4.1 is accepted. C4.2 pooled Student-t GARCH (`stage3_c4_student_t.py`) and synthetic tests are committed and accepted after the user reported all focused tests passed on 2026-12-17. The implementation preserves H3-B pooled initialization/variance recursion, estimates one shared nu>2, uses standardized unit-variance t innovations, expanding PIT fit and conditional H5/H20 path forecasts. This is user-run test evidence, not an OOS model verdict. C4.3 per-asset/horizon Quantile Regression and POT-GPD adapters are committed in `stage3_c4_qr_pot.py`; the bounded orchestration and single canonical module contract are in `stage3_c4_module.py`. Ten instrument tasks use at most five worker processes with one numerical-library thread per process (mandatory `threadpoolctl`); pooled Gaussian and Student-t GARCH are fitted once per fold; one C4 assembler preserves all ten registry slots and all candidate-model statuses. User reported focused C4.3 tests PASS on 2026-12-17; C4.3 is accepted as an implementation stage. The C4.3 numerical guards (100 QR rows; 30 POT exceedances / 60 total rows) are retained only as estimator execution minima, not inferential sufficiency thresholds. C4.4 protocol is frozen in `docs/research/global_macro_trading/designs/stage3_c4_4_frozen_oos_protocol.md`: 120 paired challenger-vs-baseline comparisons, 1% minimum improvement, paired 40-calendar-day moving-block bootstrap (9,999, seed 29), Holm FWER 5%, calibration family of 60 checks, 40,960 randomized scrambled Sobol paths/origin (20 × 2,048), and explicit support/coverage gates. C4.4 implementation is committed in stage3_c4_evaluation.py and stage3_c4_experiment.py. C4.4 v2 uses 40,960 randomized scrambled Sobol paths/origin (20 × 2,048), with the original MC precision gates and no retry. Gaussian and Student-t share the same Sobol uniforms per origin. The runner rechecks current C4.0 Data Gate PASS before any OOS execution. User-run focused tests/readiness are pending. No C4.4 OOS run, real-data model verdict or Selector promotion has occurred. Architecture: `stage3_c4_module_architecture.md`; C4.3 implementation: `stage3_c4_qr_pot_implementation.md`.

## Stage status

- **Stage 0 / data foundation:** closed.
- **Stage 4 EDA:** closed.
- **Stage 1:** closed for tested hypotheses.
  - **SURVIVED (4):** H3-A Logistic Regression volatility-state classification; H3-B EWMA(0.94) volatility estimation; H1 pooled inter-class RS20/H20; H1 rates_fx RS20/H20 (RGBI vs CNY/RUB).
  - **KILLED:** pooled GARCH/HAR-RV; pooled ML LogReg/Ridge challengers; intra-class RS for equities/crypto/commodities; C1 tested linear incremental return-prediction specification; H4 CNY/RUB Momentum-20, LinReg slope-60, conditional sign-dependence and bounded ARIMA.
- **Stage 2 / Batch 1:** **KILLED**. P1.1 US rates→NASDAQ/S&P500/BTC; P1.2 cross-market volatility transmission. Reports: `stage2_b1a_results.md`, `stage2_b1b_results.md`.
- **Stage 2 / Batch 2:** **KILLED**. P2.1→IMOEX, P2.1→CNYRUB_TOM, P2.2→IMOEX. Joint H5 Holm report: [stage2_batch2_primary_inference.md](../../docs/research/global_macro_trading/reports/stage2_batch2_primary_inference.md).
- **Stage 2 / Batch 3:** **KILLED**. NASDAQ100→S&P500, BTC→S&P500, ETH→BTC. [Results](../../docs/research/global_macro_trading/reports/stage2_batch3_results.md); [Data Gate](../../docs/research/global_macro_trading/reports/stage2_batch3_data_gate.md). User-run; assistant reviewed committed artifacts, did not execute local tests/SQLite.
- **Stage 2 / Batch 4:** **KILLED**. User-run OOS report reviewed; see `stage2_batch4_p4_results.md`.
- **Stage 2 / Batch 5:** **CLOSED**. P5: 1 SURVIVED (NASDAQ100/S&P500), 5 KILLED, 1 INSUFFICIENT. Diagnostic audit PASS; temporal stability weakens in later periods. See P5 results and diagnostics.

## Stage 2 queue

1. Batch 1 — global rates and cross-market volatility transmission: closed, all KILLED.
2. Batch 2 — oil-shock type and Brent×FX interaction: closed, all KILLED.
3. Batch 3 — relative reaction speed: closed, all KILLED.
4. Batch 4 — IMOEX residual after Brent + CNY/RUB → RGBI: closed, **KILLED**.
5. Batch 5 — P5 pairwise dependence persistence: closed; 1 SURVIVED, 5 KILLED, 1 INSUFFICIENT.

The canonical hypothesis definitions and order are in [stage2_hypothesis_pool.md](../../docs/research/global_macro_trading/reports/stage2_hypothesis_pool.md).

## Global Macro Tool architecture

- Fixed tradable research universe: IMOEX, BTC, ETH, Nasdaq 100, S&P 500, Copper, Brent, Gold, RGBI and CNY/RUB.
- Five context markers: VIX, DXY, US10Y, US5Y and US13W; not tradable assets by default.
- CNYRUBF and IMOEXF are volume-only proxies, not price series.
- H-modules produce standardized forecasts, state descriptors or risk estimates.
- Selector evaluates conditional usefulness, redundancy, conflicts, reliability and abstention; it does not set final asset weights.
- Sizing & Portfolio is a later, separate layer for the tool's persistent virtual portfolio. No portfolio metrics, sizing or integration claims are authorized by individual H-module survival alone.
- No broker API or automated real-account execution. The owner retains capital and execution authority.

## Methodological invariants

- Decision timestamp approximation: 00:05 UTC on date D; features use observations strictly before D.
- H means usable observations, not identical calendar days or certified exchange sessions.
- Crypto weekends remain. No synthetic bars, forward-fill, zero-return imputation or invented observations.
- Brent, Gold and Copper retain `VENDOR_CONTINUOUS_ASSUMPTION`; not verified same-contract futures returns or executable futures P&L.
- Chronological walk-forward where model fitting applies; purge/embargo overlapping labels; compare matched OOS dates.
- Holm FWER for registered confirmatory families; BH FDR for exploratory families; inference must respect serial dependence.
- Raw/processed databases, SQLite and bulky machine outputs remain local and out of Git.

## Evidence provenance

- **Proposed:** idea only.
- **Approved:** design authorization granted.
- **Committed:** code or documentation exists in Git.
- **User-run:** user reports local execution or commits generated outputs.
- **Reviewed:** assistant inspected artifacts, without reproducing execution.
- **Runtime-verified:** actual execution output was observed by the assistant.
- A commit is never proof that tests or local experiments passed.

## Canonical navigation

- Program index: [Global Macro README](../../docs/research/global_macro_trading/README.md)
- Protocol: [Stage 0 research protocol](../../docs/research/global_macro_trading/STAGE_0_RESEARCH_PROTOCOL.md)
- Process: [PROCESS.md](../../docs/research/global_macro_trading/PROCESS.md)
- Workflow: [WORKFLOW.md](../../docs/research/global_macro_trading/WORKFLOW.md)
- Architecture: [ARCHITECTURE.md](../../docs/research/global_macro_trading/ARCHITECTURE.md)
- Journal: [JOURNAL.md](../../docs/research/global_macro_trading/JOURNAL.md)
- Stage 2 pool: [stage2_hypothesis_pool.md](../../docs/research/global_macro_trading/reports/stage2_hypothesis_pool.md)
- C4 Marginal Tail Risk design: [stage3_c4_marginal_tail_risk_design.md](../../docs/research/global_macro_trading/designs/stage3_c4_marginal_tail_risk_design.md) (FROZEN / OWNER APPROVED).
- C4.4 OOS protocol: [stage3_c4_4_frozen_oos_protocol.md](../../docs/research/global_macro_trading/designs/stage3_c4_4_frozen_oos_protocol.md) (FROZEN / OWNER APPROVED).
- C4.4 implementation report: [stage3_c4_4_implementation.md](../../docs/research/global_macro_trading/reports/stage3_c4_4_implementation.md) (code committed; user-run focused tests/readiness PASS pending; OOS not run).
- P5 frozen design: [stage2_p5_frozen_design.md](../../docs/research/global_macro_trading/designs/stage2_p5_frozen_design.md)
- P5 implementation workflow: [stage2_p5_README.md](../../scripts/global_macro_research/stage2_p5_README.md)
- Stage 3 priority decision: [C4/C5 → H6 → C9](../../docs/research/global_macro_trading/reports/stage3_priority_decision_2026-12-15.md)
- Research Agent role: [CONTEXT.md](CONTEXT.md)

## Separate portfolio and legacy tracks

Portfolio decisions, real-account context and execution governance belong to `llm_memory/portfolio_agent/`; do not copy them into this research checkpoint. Russian-equity TOP50/RS and fundamental research remain separate tracks. Their findings are not Global Macro evidence.


### C4.4 runtime optimization checkpoint — 2026-12-18

- Shared Gaussian/Student-t GARCH path recursion now has an optional Numba-compiled backend and deterministic vectorized NumPy fallback.
- Worker origin iteration changed from pandas iterrows() to itertuples().
- Instrument-fold workers emit cumulative stage timings for QR/POT fit, history extraction, EWMA, Gaussian GARCH, Student-t GARCH and QR/POT forecast work; active kernel backend is stored in run metadata.
- A focused kernel-equivalence test was added. These changes are committed but tests, readiness and real OOS runtime have not yet been rerun. One-hour ceiling is not verified.


### C4.4 runtime optimization checkpoint — Student-t inverse CDF, 2026-12-18

- Qwen audit's leading finding: repeated `stdtrit` transforms dominate likely runtime because pooled `nu` is fixed per monthly fold. Exact runtime share is machine/library dependent and not yet confirmed on user environment.
- Implemented protocol v3 numerical realization: 4,097-node cubic spline in normal-score space on u=[0.001,0.999], exact `stdtrit` outside this interval, dense per-`nu` validation <=1e-9, no tail extrapolation.
- Added per-forecast transform diagnostics and readiness check.
- Hoisted squared returns outside repeated Student-t likelihood objective.
- Added parent pooled-fit timing metadata.
- README corrected from stale 500k-path wording to 40,960 Sobol paths.
- Tests and OOS have not yet been rerun. No claim that 1-hour runtime has been achieved.


### C4.4 secondary hot-path cleanup — 2026-12-18

The Qwen audit also identified repeated per-origin pandas/index work. Implemented the low-risk cases:
- `forecast_origin_models` accepts the already-resolved origin row from the worker's `itertuples()` loop, avoiding a full instrument-panel boolean scan for every origin. The original DataFrame lookup path remains available to existing callers.
- The realized-target MultiIndex is now built once per OOS run and reused across monthly folds instead of rebuilding it for every fold.
- Execution metadata is normalized to JSON-safe values once per fold and reused across that fold's daily module snapshots rather than recursively normalizing the same worker metadata for every date.
- Added regression coverage for the pre-resolved-origin path and cached target lookup path.

These are lookup/serialization changes only; no forecast values, target labels, model parameters, fold membership or statistical criteria are changed. Parent fit timing is now separately visible, so the proposed fit/worker pipelining and analytic Student-t gradient remain deferred until measured evidence justifies them.
