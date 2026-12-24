# Current Research State

**Last consolidated:** 2026-12-25  
**Program:** Global Macro Research / Selector  
**Repository:** `dstark713-oss/pipeline`, `main`  
**Normative active plan:** [Selector Concept E](../../docs/research/global_macro_trading/reports/selector/selector_concept_e_integrated.md)  
**Chronological source of truth:** [JOURNAL.md](../../docs/research/global_macro_trading/JOURNAL.md)

This is the compact operating checkpoint, not an experiment archive. Frozen designs, reports and the journal retain full evidence and history.

## 1. Current position

Stage 3 hypothesis sequence H6 → C9 is complete. Selector Concept E was synthesized from four independent proposals (ChatGPT, scientific-literature synthesis, Qwen and owner) and approved on 2026-12-24. Stage I source audit was accepted on 2026-12-25. Stage II Oracle implementation and the first full historical run are complete.

Artifact-location invariant: machine-readable CSV/JSON outputs stay under `data/gm_dataset/selector_oracle/`; human-readable Markdown reports stay under `docs/research/global_macro_trading/reports/selector/`. The Oracle now enforces this separation and records the report path in its JSON manifest.

**Current gate: Stage II matched-sample + target/coverage diagnostics.** The first report compared scores on different available cross-sections and is superseded. The corrected implementation computes each hindsight benchmark on the exact date/instrument subset available to that score and estimates matched selection regret. The rebuild now also produces T3's descriptive log/simple-return distribution and decomposes coverage into valid target availability, H3-B forecast availability, and final T4 eligibility, by instrument and horizon.

Immediate objective:
- run the unified `--rebuild-matched` command from the saved `oracle_target_panel.csv` (no SQLite reload, H3-B rerun, or 25-minute raw-data rebuild);
- inspect the corrected report, instrument-level coverage, T3 distribution and inference;
- retain gross-return and hindsight-only interpretation boundaries;
- only then decide whether Stage II supports progression to Stage III.

Do not assume that a previous research survivor is automatically admitted to Selector. Stage I audit is complete; Stage II is not considered reviewed/closed until the corrected matched-sample report is inspected.

## 2. Concept E — fixed architecture and sequence

### Core principles
- Preserve semantic source types: **Alpha, State, Risk, Dependence**. Do not combine them as equal votes or a generic score.
- Explicitly distinguish source permissions: **nominate / constrain / inform**.
- Track dependence and derivation. In particular, C4 is derived from H3-B and is not an independent vote by default.
- H1 RS20 is relative ranking, not an absolute-return or directional forecast.
- H3-A, H3-B, C4 and P5 do not become directional Alpha by implication.
- EDA local survivors are candidates, not admitted signals.
- No model family wins in advance. DMA, regime switching and MoE are challengers, not required complexity.
- Deterministic Selector internals are intentionally unspecified until that branch is reached.

### Ordered implementation plan
1. **Audit and type sources.**
2. Oracle and compare targets T1–T4. (Implementation and initial run complete; matched-sample diagnostic rebuild and review pending.)
3. Design and test Deterministic Selector.
4. Learned models and forecast combinations with WF.
5. Conditional utility, interactions and source selection.
6. EDA feature pool.
7. Decision Engine.
8. Separate Sizing and stress tests.
9. Multiple-testing control, CSCV/PBO and final comparison.
10. Select an architecture or reject all candidates.

Do not reorder or silently skip gates.

### Targets and evaluation
- T1: binary direction.
- T2: return quantiles.
- T3: return regression.
- T4: risk-adjusted outcome of an individual instrument, not portfolio Sharpe.
- Stage II reports T3's realized log-return distribution descriptively and evaluates T4 using gross log return divided by ex-ante H3-B EWMA volatility (T4a), a Gaussian-ES rescaling of the same sigma (T4b, mathematically redundant for ranking), and gross log return minus a pre-specified volatility penalty (T4c). Coverage separately counts valid targets, matched H3-B forecasts, and T4-eligible rows.
- T4c lambda variants are compared only on their common H3-B-available cross-section; each score's hindsight upper bound is recomputed on that exact same set.
- These are gross research labels, not net-return targets or executable PnL. Execution costs remain outside Stage II.
- T4 formulas remain research candidates, not frozen Selector targets. Risk estimators, scaling and lambda require further comparison.

The Oracle uses realized future outcomes to compare target formulations. It is not a predictor and cannot provide an independent performance claim. Separate target usefulness under hindsight from predictability using information available at decision time.

The full historical dataset has already been researched. Do not describe any period as untouched holdout. Learned candidates use chronological WF over available history with information strictly available at each origin, appropriate purge/embargo and matched comparisons. Apply multiple-testing correction to the actual tried family, including targets, features, models, parameters, combinations, thresholds and sizing. CSCV/PBO diagnose selection overfitting across candidate configurations; they do not replace WF or train temporal forecasting models.

### Architecture candidates
- Deterministic typed evidence + permissions + risk/dependence constraints + conflict handling/abstention.
- Linear: Logistic Regression, Ridge/L2, Elastic Net.
- Nonlinear: controlled CatBoost.
- Forecast combination: equal-weight baseline, shrinkage, specialist experts, conditional predictive ability, encompassing, leave-one-out and calibrated probability pooling.
- Dynamic combinations (DMA, switching, MoE) only if simpler candidates show a reason to need them.
- Hybrid typed constraints + learned Alpha remains eligible.
- Sizing is a separate layer and must pass stress tests; it is not part of Selector source admission.

## 3. Existing evidence map — not Selector admission

The following is a navigation summary. Exact estimands, gates and limitations remain in the linked reports and designs.

### Retained research findings / candidates
- **H1 pooled inter-class RS20 H20:** retained simple relative-strength ranking candidate. It is not absolute direction or proven executable edge. Pooled LogReg and Ridge challengers did not demonstrate incremental ranking value and were closed/KILLED under their frozen comparison.
- **H1 intra-class rates_fx RS20 H20:** retained relative-ranking finding for RGBI versus CNY/RUB; separate from pooled inter-class evidence.
- **H3-A:** volatility-state classification retained from its registered test. It is a State candidate, not directional Alpha by default.
- **H3-B:** EWMA(0.94) volatility estimator retained as a Risk candidate. Direct EWMA-vs-HAR forecast-loss comparison was inconclusive at H5 and H20; do not claim a statistically established winner.
- **P5:** NASDAQ100–S&P500 rolling-correlation persistence survived its registered historical-dependence test. It is Dependence evidence, not Alpha or directional prediction.
- **C4:** formal C4.4 challenger tally was 0 SURVIVED / 0 KILLED / 60 INSUFFICIENT under its frozen gates. Separately, owner accepted EWMA-Gaussian as the retained architectural reference/candidate for marginal VaR; other named challengers were dispositioned separately in the C4 report. C4 is derived from H3-B. No C4 model is already admitted to Selector.
- **H6 EDA-States:** four owner-retained LOCAL_SURVIVORS only: NASDAQ100 H20 K2; NASDAQ100 H5 K3; GOLD H20 K2; S&P500 H20 K2. K2/K3 branches themselves were KILLED. The four cells remain research candidates, not causal findings, validated trading signals or Selector inputs.

### Closed / deferred evidence
- **H6:** M1 PCA+GMM, EDA-States branches, HMM-A/B and M3 failed their registered branch-level survival gates. Do not generalize those failures beyond the tested specifications.
- **C9 Factor/Residual:** C9.1–C9.4 completed; confirmatory OOS produced 8/8 KILLED. No feature search, rescue or Selector admission. Its matched own-series Logistic Regression comparator was not separately tested against a constant/prevalence-only classifier, so independent skill is unestablished.
- **Stage 2 Batches 1–4:** tested relationships KILLED.
- **H2 RS forecasting ML:** tested Ridge/Logistic specifications KILLED.
- **C5:** deferred without scientific KILLED verdict.
- **C7:** deprioritized, not scientifically KILLED.
- Do not resurrect closed specifications through post-hoc changes. A genuinely new mechanism requires a new design and research review.

## 4. Data and operating invariants

- Existing processed database, canonical decision panel and broad Stage 4 descriptive EDA are complete. Do not restart generic ingestion, panel construction, data-quality audit or broad EDA without a concrete material defect.
- Decision timestamp approximation: 00:05 UTC on date D; use observations strictly before D. This is an agreed date-based approximation, not proof of exact cross-market synchronization.
- Universe: 10 research instruments (IMOEX, RGBI, CNY/RUB, S&P500, NASDAQ100, BTC, ETH, Brent, Gold, Copper); 5 context markers (VIX, DXY, US10Y, US5Y, US13W); 2 volume-only proxies (CNYRUBF, IMOEXF).
- Crypto weekends remain. No synthetic bars, forward-fill or zero-return imputation.
- H means usable observations, not identical calendar days or certified exchange sessions.
- CNYRUBF and IMOEXF are volume-only, not price series or targets.
- Brent, Gold and Copper retain `VENDOR_CONTINUOUS_ASSUMPTION`; do not claim verified same-contract futures returns or executable futures P&L.
- Preserve PIT availability, source age, continuity, missingness and exact interval endpoints.
- Raw/processed databases, SQLite, caches, checkpoints and bulky runtime artifacts remain local and out of Git.

## 5. Research Agent operating rules

- User is system architect and retains authority over priorities, design approval, capital and real-world execution.
- Research Agent owns independent methodological judgement, research design, experiment governance, evidence interpretation and repository navigation.
- Challenge owner assumptions; approval is not scientific evidence.
- Do not implement or run experiments before the relevant gate is approved.
- Do not propose long/expensive reruns as routine debugging. Reuse committed evidence and local artifacts; request explicit authorization before repeating expensive runs.
- Preserve negative findings and exact scope. Distinguish Proposed, Approved, Committed, User-run, Reviewed and Runtime-verified.
- A commit or code inspection is not proof of runtime success.
- User convention: if the user reports a run without traceback/error, treat that requested run as PASS unless ambiguity or an explicit failure exists; do not demand duplicate logs.
- Keep human-facing explanations concise and substantive. Do not bury decisions in oversized documentation.

## 6. Canonical navigation

1. [CONTEXT.md](CONTEXT.md) — authority, invariants and working constraints.
2. This file — current operational state and next action.
3. [Selector Concept E](../../docs/research/global_macro_trading/reports/selector/selector_concept_e_integrated.md) — normative approved plan.
4. [Global Macro README](../../docs/research/global_macro_trading/README.md) — program map.
5. [PROCESS.md](../../docs/research/global_macro_trading/PROCESS.md) and [WORKFLOW.md](../../docs/research/global_macro_trading/WORKFLOW.md) — research gates and literature review requirements.
6. [JOURNAL.md](../../docs/research/global_macro_trading/JOURNAL.md) — full chronological decisions and corrections; never truncate.
7. Source-specific frozen designs, reports and code contracts referenced by the source register during Stage I.
8. [KNOWLEDGE.md](KNOWLEDGE.md) — separate Russian-equity track only; never transfer findings to Global Macro without a new test.
