# Current Research State

**Last consolidated:** 2026-12-19  
**Primary program:** Global Macro Tool  
**Repository:** `dstark713-oss/pipeline`, branch `main`

This is the compact operational checkpoint. Detailed history belongs in [JOURNAL.md](../../docs/research/global_macro_trading/JOURNAL.md); frozen methods and full evidence remain in linked design/report files.

## Current decision

**C4.4 OOS execution is complete and reviewed.** The user pushed the generated report:
[Stage 3 / C4.4 OOS report](../../docs/research/global_macro_trading/reports/stage3_c4_4_oos_report.md).

Execution facts in the report:
- 577,690 forecast rows; 444 monthly expanding folds.
- Data Gate PASS; 4,440/4,440 instrument-fold tasks completed.
- 40,960 randomized Sobol paths/origin: 20 scrambled replicates × 2,048 paths.
- 120 fixed paired VaR comparisons; 60 fixed challenger calibration checks.
- OOS execution completed. The assistant reviewed the committed report; it did not reproduce the run locally.

### Formal protocol result

The report records **0 SURVIVED, 0 KILLED and 60 INSUFFICIENT challenger verdicts**. This is the formal outcome under the frozen rule requiring a challenger to beat both baselines with adequate paired support and inferential evidence. Some challenger-vs-EWMA rows pass support checks, but the paired comparisons against Gaussian GARCH frequently fail coverage/support; therefore the full two-baseline gate is not met.

No Holm-adjusted calibration p-value establishes systematic VaR underestimation. This is absence of confirmed underestimation, not proof of correct calibration. EWMA-Gaussian was not included in the 60 challenger calibration tests. In the report, model `Coverage` means forecast availability, not VaR coverage; breach rate is the separate tail-calibration diagnostic.

The GARCH Monte Carlo diagnostics contain negative `Precision fail` counts. Those counts are a report/diagnostic defect and must not be interpreted. No rerun is authorized to repair them.

### Independent model disposition accepted by owner

These are architectural judgements for the next design stage, not replacements for the formal C4.4 protocol output and not Selector promotions:

- **EWMA-Gaussian — SURVIVED:** retain as the primary marginal VaR reference/candidate. It has near-100% forecast availability and competitive pinball scores. Its own 5% calibration was not formally tested in the registered calibration family; do not claim universal calibration.
- **POT-GPD — KILLED for C4 admission:** matched VaR comparisons do not establish incremental improvement over EWMA. The few positive cells have paired uncertainty intervals crossing zero and do not survive Holm correction. An ES output does not compensate for failure to establish incremental VaR value under the primary task. Do not retain POT as a C4/Selector candidate. This kills the tested POT-GPD specification for this admission decision, not EVT as a mathematical model class in every possible future task.
- **Gaussian GARCH(1,1) — KILLED:** current pooled specification has material partial forecast availability and no convincing incremental value for this task.
- **Pooled Student-t GARCH(1,1) — KILLED:** partial availability and weak matched VaR performance do not justify retaining this current specification.
- **Quantile Regression — KILLED as the current universal specification:** it produces tail quantiles and often reasonable breach rates, but does not demonstrate consistent incremental value over EWMA across the universe; it has no ES output. This does not kill quantile regression as a model class.

**C4 candidate status:** EWMA-Gaussian is the sole retained model for the C4 marginal VaR task. It is a reference/candidate, not a proven universally calibrated model and not an automatic trading or sizing signal. POT-GPD and the other three challengers are not admitted. Selector promotion remains a separate decision.

## Stage 3 order and next action

- **C4:** completed; current five-model disposition recorded above.
- **C5:** deferred without a scientific KILLED verdict. No joint-tail experiment is approved.
- **H6:** implementation is authorized in three owner-approved phases, directly on `main`; code lives in `scripts/global_macro_research/h6/`. Phase 1 (Matching + Random TOP-5) has been implemented and run locally by the user. Reported: 111,390 panel rows; 85,327 matching OOS forecasts; 11,520 random date/horizon draws across H5/H20. Metrics are descriptive only; no inferential or survival verdict. The pasted report omits random TOP-5 outcome summaries, so that benchmark has not yet been interpreted. A mismatch in one unit-test expectation was fixed in commit `e67a627`; the corrected 10-test suite has not yet been rerun/confirmed. Phase 1 is therefore empirically reviewed but not fully closed. Phase 2 is the linear layer; Phase 3 is nonlinear models plus formal comparison. Do not start Phase 2 until Phase 1 test status and available machine outputs are reviewed. The three original H6 designs remain separate; owner design precedes ChatGPT design, and Qwen is conditional on both being KILLED.
- **C9:** follows H6; factor/residual decomposition for NASDAQ100 and BTC remains conceptually agreed but technically unfrozen.

The next deliverable is a compiled owner-reviewed H6 concept proposal that answers, before code:
1. What concrete downstream decision should a shared state representation improve?
2. What is the smallest defensible set of common state coordinates, using only information available at decision time?
3. How will coordinates be made comparable across instruments without assuming identical distributions or reactions?
4. What target and simple baseline can establish incremental value over existing own-history models?
5. What is the smallest chronological validation design and compute budget that can falsify the idea without a long full-pipeline run?

The H6 representation must not silently absorb C4, H3, H1 or C9 outputs. Their use as inputs/context requires explicit design approval. Avoid broad clustering/embedding searches without a decision target.

## Closed and preserved stages

- Stage 0 / data foundation and Stage 4 EDA: closed.
- Stage 1: four survivors — H3-A volatility-state classification, H3-B EWMA(0.94) volatility estimation, H1 pooled inter-class RS20/H20, and H1 rates_fx RS20/H20 (RGBI vs CNY/RUB). Other tested specifications remain KILLED under their stated designs.
- Stage 2 / Batches 1–4: tested relationships KILLED.
- Stage 2 / Batch 5: one survivor (NASDAQ100/S&P500 rolling-correlation persistence), five KILLED, one INSUFFICIENT. The survivor is historical dependence, not alpha or automatic Selector admission.
- H2 is closed; C7 is deprioritized, not scientifically KILLED.

## Methodological invariants

- Fixed tradable research universe: IMOEX, BTC, ETH, Nasdaq 100, S&P 500, Copper, Brent, Gold, RGBI and CNY/RUB.
- Five context markers: VIX, DXY, US10Y, US5Y and US13W; not tradable assets by default.
- CNYRUBF and IMOEXF are volume-only proxies.
- Decision timestamp approximation: 00:05 UTC; features use only observations strictly before D.
- Chronological walk-forward, target-end purge, matched OOS dates and dependence-aware inference where applicable.
- Holm FWER for registered confirmatory families; BH FDR for exploratory families.
- Selector evaluates conditional usefulness, redundancy, conflicts, reliability and abstention; it does not set final asset weights.
- Sizing & Portfolio is separate. No broker API or automated real-account execution.
- Raw/processed databases, SQLite and bulky machine outputs remain local and out of Git.

## Evidence provenance

- **Proposed:** idea only.
- **Approved:** design authorization granted.
- **Committed:** code or documentation exists in Git.
- **User-run:** user reports local execution or commits generated outputs.
- **Reviewed:** assistant inspected artifacts, without reproducing execution.
- **Runtime-verified:** actual execution output was observed by the assistant.
- A commit is never proof that tests or local experiments passed.
