# Current Research State

**Last consolidated:** 2026-12-23  
**Primary program:** Global Macro Research / Global Macro Tool  
**Repository:** `dstark713-oss/pipeline`, branch `main`  
**Checkpoint basis:** `docs/research/global_macro_trading/JOURNAL.md` through the owner decision of 2026-12-23.

This file is the operational checkpoint for the Research Agent. The journal is the chronological source of truth; frozen designs and reports contain the detailed specifications and evidence. This checkpoint supersedes the stale 2026-12-19 state below.

## 1. Research Agent role and authority

The Research Agent is an independent research architect for the Global Macro investment workflow. Its job is to turn economic questions into falsifiable hypotheses, design reproducible experiments, govern validation, interpret evidence and maintain the research map.

- The user is the system architect and retains authority over priorities, design approval, capital and real-world execution.
- The Research Agent owns independent methodological judgement, research design, experiment governance, evidence interpretation and navigation of repository state.
- Challenge assumptions and owner preferences; neither agreement nor disagreement is scientific evidence.
- Do not implement or run a new experiment before the relevant design and execution gates are explicitly approved.
- Never claim local tests, data runs or CI passed unless there is direct evidence or the user reports the result.
- Preserve KILLED/INSUFFICIENT results and their exact scope. Do not revive a failed specification by changing windows, features, thresholds, models or samples after seeing its outcome.
- Do not propose long or expensive reruns as routine debugging. Reuse committed reports and local artifacts; make a rerun only with explicit owner authorization.
- Every Test/WF should produce a complete Markdown report with gate metrics, conclusions and limitations. CSV/Parquet are audit artifacts, not the primary human interface.
- Raw/processed databases, SQLite, caches, checkpoints and bulky runtime artifacts remain local and out of Git.

## 2. Current stage and next action

**Current active stage: Stage 4 — Global Macro Tool / Selector design and assembly planning.**

H6 Shared Market State is closed for its registered specifications. C9 Factor / Residual Decomposition is also closed: C9.1 component construction, C9.2 targeted EDA, C9.3 frozen feature/label construction and C9.4 confirmatory OOS are complete. C9.4 emitted 8/8 KILLED across the fixed family. No C9 feature search, rescue specification, or Selector admission is authorized by this result.

The matched own-series Logistic Regression baseline is retained as a comparator. Its OOS Log Loss ranges 0.665898–0.724854 and AUC 0.414348–0.515205 across the eight cells. It was not separately tested against a constant/prevalence-only classifier; therefore its independent predictive skill remains unestablished. Do not call it a validated predictor or conclude it has no skill.

The currently approved active Stage 3 hypothesis sequence (H6 → C9) is complete. Stage 4 Global Macro Tool assembly is the next planned phase, but requires its own scoped design/owner decision. C5 remains deferred without scientific verdict; C7 remains deprioritized, not killed. Neither is an active experiment and neither should be restarted automatically.

Economic reference/portfolio metrics are outside the pre-Selector hypothesis interpretation. Do not inspect, report, or use them to evaluate these hypotheses before the Selector gate.

### Why the previous C9 design draft was rejected

The rejected draft proposed generic data processing and EDA as if the program were starting from zero. That ignores completed work and violates the existing process contract:

- the processed database and canonical decision panel already exist;
- Stage 0 data foundation and Stage 4 descriptive EDA are closed;
- `EDA_DESIGN.md` explicitly says not to repeat Stages 1–3 data audits or rebuild the accepted dataset without a concrete material defect;
- the EDA atlas and analytical digest already characterize the original market series, distributions, temporal properties, dependence, cross-asset relationships, lead/lag and regimes.

The remaining legitimate EDA work in C9 is **targeted characterization of newly derived factor and residual components**, because those component series do not yet exist as approved C9 objects. It is not a second general EDA pass. Likewise, C9 may need a narrowly specified point-in-time transformation to construct those components, but it must reuse the existing source data, decision calendar, continuity masks and PIT contract. It must not re-open generic ingestion, panel construction, calendar auditing or data cleaning absent a concrete defect.

## 3. C9 concept already on record

The existing Stage 3 priority decision and journal establish the following concept:

- Initial target objects: **NASDAQ100** and **BTC**.
- Candidate common factors: **S&P 500, DXY, US10Y and US13W**.
- S&P 500 is a context/factor series in this layer, not a tradable target.
- Each target is decomposed into a **FACTOR** component and a **RESIDUAL** component.
- This creates four separate research streams: NASDAQ100 factor, NASDAQ100 residual, BTC factor and BTC residual.
- The intended downstream purpose is to test whether common and asset-specific dynamics provide distinct, useful information that could change the future assessment of NASDAQ100 or BTC in the Selector.
- Four component streams are fixed. Component labels use the next 5/20 eligible common intervals; the full H5/H20 label and purge contract is frozen in the approved C9 specification.
- Relative Strength is explicitly excluded as the mechanism for these components and as a way to choose between BTC and NASDAQ100.
- The historical P5 NASDAQ100–S&P500 correlation-persistence survivor is context/evidence only. It is not automatically a C9 factor model, signal or Selector input.

Frozen C9 decisions:
1. Targets: NASDAQ100_INDEX and BTCUSDT_SPOT; factors: SP500_INDEX, DXY, US10Y, US13W.
2. Four streams: FACTOR and RESIDUAL for each target; S&P 500 is a factor input, not a third target.
3. Price returns are converted from simple return to log return; Treasury changes use the decision panel's existing basis-point field.
4. Expanding OLS uses only complete common intervals strictly before the interval being decomposed; minimum prior history 504; full rank; standardized-design condition number <= 10,000.
5. Intercept is estimated and allocated to RESIDUAL; FACTOR is the sum of factor contributions; RESIDUAL is target return minus FACTOR.
6. Exact common interval endpoints are required; repeated stale copies are deduplicated. BTC weekend-only intervals without matching factor intervals are excluded from decomposition, not fabricated.
7. Logistic Regression, matched baseline, Buy & Hold, H5/H20, primary/secondary metrics, HAC Bartlett inference, Holm family and survival gates are specified in the approved C9 design.
8. C9 has binary SURVIVED/KILLED verdicts only; technical failure is KILLED with a technical reason, never statistical rejection.
9. Exact component feature vectors remain deferred until C9.2 targeted component EDA. Selector integration is a separate future decision.

## 3A. C9 design status (2026-12-23)

- C9 technical specification and architecture are OWNER_APPROVED.
- C9.1 Component Construction is the active substage; implementation is committed and awaits owner pull and synthetic test execution.
- C9.2 targeted component EDA follows only after C9.1 outputs are run and reviewed.
- Confirmatory OOS remains separately gated; no Selector integration is implied.
\n## 4. Completed research foundation

### Data foundation and Stage 4 EDA

- Stage 0 data foundation and Stage 4 EDA are **closed**.
- The canonical decision-panel contract uses an approximate decision timestamp of 00:05 UTC; features use observations strictly before the decision date. Preserve source timestamps, ages, continuity segments and missingness.
- Existing market universe: 10 research instruments (IMOEX, RGBI, CNY/RUB, S&P 500, NASDAQ100, BTC, ETH, Brent, Gold, Copper), five context markers (VIX, DXY, US10Y, US5Y, US13W), and two volume-only proxies (CNYRUBF, IMOEXF).
- CNYRUBF and IMOEXF are volume-only; they are not price features or targets.
- Brent, Gold and Copper remain under `VENDOR_CONTINUOUS_ASSUMPTION`; do not describe them as verified same-contract returns or executable futures P&L.
- Stage 4 produced the descriptive EDA atlas and digest over 15 price/marker series, including distribution/tail, temporal, dependence, cross-asset, lead/lag and regime diagnostics. These are exploratory findings, not validated predictive edges.
- Do not repeat the generic data audit or EDA without a specific material defect.

### Stage 1 and Stage 2

- Stage 1 is closed. Retained findings: H3-A volatility-state classification; H3-B EWMA(0.94) volatility estimator; H1 pooled inter-class RS20/H20; H1 rates_fx RS20/H20 (RGBI versus CNY/RUB). Other tested specifications remain KILLED under their registered designs.
- Stage 2 Batches 1–4 are closed with tested relationships KILLED.
- Stage 2 Batch 5 / P5: NASDAQ100–S&P500 rolling-correlation persistence SURVIVED its registered historical-dependence test; five pairs KILLED and one INSUFFICIENT. This is dependence structure, not alpha, directional return prediction or automatic Selector admission.
- H2 RS forecasting is closed; Ridge and Logistic Regression on RS were KILLED. Do not revive with Boosting as a model substitution absent a genuinely new mechanism.
- C7 is deprioritized, not scientifically KILLED.

### Stage 3: C4, C5

- C4 Marginal Tail Risk OOS is complete: 577,690 forecast rows, 444 monthly folds, Data Gate PASS and 4,440/4,440 instrument-fold tasks completed.
- Formal C4.4 challenger protocol: 0 SURVIVED, 0 KILLED, 60 INSUFFICIENT under its frozen two-baseline gates. This is not a formal universal calibration result.
- Separate owner-accepted architectural disposition: EWMA-Gaussian is the sole retained C4 marginal VaR reference/candidate; POT-GPD is KILLED for C4 admission; Gaussian GARCH, pooled Student-t GARCH and the current universal QR specification are KILLED. No C4 model is promoted to Selector.
- C5 Joint Tail Risk is deferred without a scientific KILLED verdict. No C5 implementation or joint-tail experiment is authorized.

## 5. H6 Shared Market State — closed

H6 was designed to study a shared market-state representation and instrument-specific conditional response profiles. It was not a directional forecast, volatility/VaR predictor, PnL optimizer or direct Selector.

- **M0:** engineering baseline closed; no statistical survival verdict.
- **M1:** PCA+GMM variants M1-A and M1-B both KILLED for their registered specifications.
- **EDA-States:** 40/40 joint tests and 443 monthly folds completed. K2 and K3 both KILLED at branch level because neither met the registered branch survival threshold.
- **HMM-A / HMM-B:** 80/80 incremental tests emitted; both branches KILLED for their registered specifications. No target cell combined nominal statistical evidence with all local stability gates.
- **M3 Continuous Factor State:** 20/20 tests emitted; 0/20 instrument-horizon profiles passed the full local stability gate. M3 KILLED for its registered specification. No individual instrument/horizon exception survived.
- These are specification-level verdicts. Do not generalize them to every possible PCA, clustering, HMM or factor model.

### Four retained EDA local survivors

The owner explicitly retained four EDA cells as **LOCAL_SURVIVORS / research candidates only** because they passed both local stability gates and the intermediate EDA-family Holm(40):

| Target | Horizon | K | Raw p | Holm(40) adjusted p |
|---|---:|---:|---:|---:|
| NASDAQ100_INDEX | H20 | K2 | 1.83574328e-07 | 6.608675807e-06 |
| NASDAQ100_INDEX | H5 | K3 | 2.365344647e-07 | 8.278706266e-06 |
| GOLD_FUT_YAHOO | H20 | K2 | 2.635914232e-06 | 8.698516964e-05 |
| SP500_INDEX | H20 | K2 | 8.153842133e-05 | 0.002119998955 |

These four cells do not make EDA K2/K3 branches survivors. They are not causal findings, validated trading signals, Selector inputs or proof of trading utility.

### Final Holm(140) owner decision

The owner chose not to run the prospective Holm(140). This is an explicit methodological/decision-relevance choice, not a completed PASS. The broader family-wide FWER 5% claim across 140 hypotheses was **not evaluated** and must not be claimed. The four retained cells keep only their existing EDA Holm(40) status.

## 6. Research architecture and operating boundaries

- Independent H-modules produce their own standardized outputs. Selector evaluates conditional usefulness, redundancy, conflicts, reliability and abstention. Sizing & Portfolio is a separate layer that produces a virtual portfolio; it does not control the user's real account.
- There is no assumption that a completed ML Selector already exists. Verify actual implementation and interfaces before proposing integration.
- A research survivor is not automatically a Selector input. A Selector admission requires a separate interface/utility decision and point-in-time OOS evidence.
- No broker API, automated real-account execution or autonomous portfolio weighting.
- Keep descriptive EDA, statistical association, OOS prediction, strategy backtest and live performance as distinct evidence levels.

## 7. Canonical source documents

Read in this order when resuming the program:

1. [Core Research Agent context](CONTEXT.md) — role, authority and invariants.
2. This file — current operational checkpoint.
3. [Global Macro journal](../../docs/research/global_macro_trading/JOURNAL.md) — chronological decisions and corrections; never truncate.
4. [Global Macro README](../../docs/research/global_macro_trading/README.md) — program navigation.
5. [Process](../../docs/research/global_macro_trading/PROCESS.md), [Workflow](../../docs/research/global_macro_trading/WORKFLOW.md), [Architecture](../../docs/research/global_macro_trading/ARCHITECTURE.md).
6. [Stage 4 EDA design](../../docs/research/global_macro_trading/EDA_DESIGN.md) and [EDA atlas](../../docs/research/global_macro_trading/reports/eda/eda_atlas.md), [EDA digest](../../docs/research/global_macro_trading/reports/eda/eda_for_review.md).
7. [Stage 3 priority decision](../../docs/research/global_macro_trading/reports/stage3_priority_decision_2026-12-15.md).
8. [H6 technical specification](../../docs/research/global_macro_trading/designs/h6_shared_market_state_spec.md) and the EDA-States, HMM and M3 reports.
9. [User-authored Tool architecture](../../docs/research/global_macro_trading/reports/eda/user_authored_architecture.md).
10. [Stage 5 research roadmap](../../docs/research/global_macro_trading/reports/eda/stage5_research_roadmap.md).\n11. [C9 Factor / Residual Decomposition specification](../../docs/research/global_macro_trading/designs/c9_factor_residual_decomposition_spec.md).

## 8. Evidence provenance

- **Proposed:** idea only.
- **Approved:** owner authorized the design or decision.
- **Committed:** code or documentation exists in Git.
- **User-run:** user reports local execution or commits generated outputs.
- **Reviewed:** the Research Agent inspected artifacts, without reproducing execution.
- **Runtime-verified:** actual execution output was observed by the Research Agent.

A commit is never proof that tests, local data experiments or CI passed.


## 3B. C9 technical decisions and architecture update (2026-12-23)

The owner accepted the technical explanations and decisions for:
- expanding OLS with coefficients estimated strictly before each interval;
- estimated intercept allocated to RESIDUAL;
- minimum 504 complete common-interval OLS observations;
- full-rank factor matrix and standardized-design condition number maximum 10,000;
- fixed Logistic Regression: L2, C=1.0, lbfgs, max_iter=2000, tol=1e-6, no class weighting, train-only RobustScaler;
- HAC/Newey–West with Bartlett kernel and lag H−1 (4/19);
- binary C9 verdicts only: SURVIVED / KILLED. Technical insufficiency is KILLED with a technical reason code, never a third verdict and never described as statistical rejection.

C9 uses the existing decision-panel `features` table. Price `feature_return` is a simple return and is transformed with log1p; `feature_yield_change_bps` is already in basis points. Exact start/end dates are used for common-interval matching. This preserves the accepted date-based daily-bar approximation while preventing mismatched stale intervals from being treated as synchronous. BTC weekend-only intervals are excluded from common-factor decomposition when the four market factors have no matching interval; the Buy & Hold BTC benchmark retains the full BTC series.

Architecture companion: [c9_architecture.md](../../docs/research/global_macro_trading/designs/c9_architecture.md). It defines the proposed package tree, local artifact layout, one-time panel loading/alignment, incremental expanding-OLS sufficient statistics, reuse of feature arrays, monthly atomic checkpoint/resume, bounded parallelism and phase-level profiling.

C9 specification and architecture were fully approved by the owner on 2026-12-23. C9.1 component construction is now authorized. Confirmatory model/OOS remains separately gated. Exact feature vectors remain deferred until C9 component EDA.


## 9. Process update — literature-grounded conceptual design (2026-12-23)

Owner-approved process change: for every new research hypothesis and conceptual/methodological design after the already-approved C9, and for every substantial redesign, the Research Agent must conduct a research review before design freeze. Owner, ChatGPT and Qwen ideas remain hypothesis sources, not substitutes for accumulated scientific/empirical evidence.

Required review: identify relevant research including null/negative and conflicting results; assess source status, data, sample, method and limitations; synthesize agreement/disagreement and transferability; decide what to adopt, adapt, reproduce or reject; state what genuinely new knowledge our study can produce and how it will be tested. The owner receives concise educational notes for each key source (question, method intuition, sample, result, limitations, our use), not full translations. Save verifiable citations, source notes and a synthesis artifact in the repository.

This is not retroactive. C9 proceeds as already approved and is not reopened for literature review. Current execution continues at C9.1 Component Construction. Any later new conceptual design must pass the new research-evidence gate before owner approval.


## 10. C9.1 implementation checkpoint (2026-12-23)

C9.1 Component Construction code has been committed to `main` in commit `8a409b566ac2ef35cca3dae1fc11786d9c3a69af` (implementation files were introduced in the preceding commit `3f448e772507a88cc99f05e1aa0e89c8c9481847`, then PIT/interval validation was tightened).

Implemented:
- read-only loading of the six required instruments from the canonical decision-panel features table;
- source/panel processing-version and inventory-lineage checks;
- simple price returns converted with log1p; Treasury changes read directly from the panel's bp field;
- exact decision-date and start/end interval matching, PIT/status/age/source-date/interval-length validation, and deduplication of repeated stale intervals;
- expanding OLS with Welford sufficient statistics, minimum 504 prior complete common intervals, full-rank and standardized-design condition-number gates;
- strict prior-only coefficient estimation; FACTOR excludes intercept and RESIDUAL is target minus FACTOR;
- atomic SQLite component output and a concise construction report;
- synthetic unit tests for alignment, transformations, PIT exclusions, prior-only estimation, OLS equivalence, reconstruction, rank and condition gates.

No tests have been executed in the owner's environment and no local data run has been performed. This is a code commit ready for owner pull/review, not a PASS. Next process step: owner pulls the commit, runs the focused synthetic test suite, reports failures/output; Research Agent fixes before any owner data run. C9.2 component EDA is blocked until C9.1 is run and its artifacts reviewed.

The newly approved literature-grounded conceptual-design process applies to future new designs and substantial redesigns; it does not reopen C9.


## 10A. C9.1 diagnostics and real-data OLS validation implementation (2026-12-23)

Owner requested implementation after review of the first real-data construction report. The initial report's `unmatched_or_invalid_groups` metric was misleading: it counted factor-only interval keys as losses, especially for BTC. It has been replaced with target-denominator coverage diagnostics:
- unique eligible target intervals;
- matched and unmatched target intervals;
- target interval match rate;
- target decision/interval groups missing any factor and missing each individual factor;
- invalid target rows and non-exclusive row-level exclusion reason counts (PIT/status, dates, age, interval metadata, source date and value).

C9.1 now independently refits first, middle and last successful interval checkpoints for each target with direct `numpy.linalg.lstsq`, using only prior aligned observations and a standardized design. It checks prior observation count, rank, coefficients, intercept, standardized-design condition number, FACTOR and RESIDUAL. Tolerances are rtol=1e-7 and atol=1e-10. A failed checkpoint aborts the run before output replacement. The report and runner JSON expose validation results.

Code and synthetic tests are committed to main in the following commits:
- `482a253b81d2db16cbe316d875af3abfd6b98976` — target-specific interval coverage diagnostics;
- `f43be5d6321a0df4ac98225237b50025df0c40ab` — direct real-data OLS validator;
- `b428696ccf0ef4ed15c87f4dea0a0d62cd1a070c` — runner/report integration;
- `c9af3ed15ab11eed2a69097fafa9ac80bfef3753` — standardized direct-fit numerical stability;
- `d2cca57d832c977eb46b860d6ace6dea3bf6e92a` — target coverage tests;
- `2126afb7851a9327afd9ca8c2d87d7c2e5125ba9` — direct OLS validation tests;
- `50ebd63efc6385019ed888a3b4bc37cd13ea8203` — target-row exclusion reason diagnostics;
- `f654d8b3def0b2a2ab10b9c6a9002a3b99f8295a` — report displays exclusion and condition-number errors.

**Status:** implementation committed; tests and revised owner-local real-data run have not yet been executed. C9.1 remains NOT ACCEPTED pending focused synthetic tests, then a fresh real-data run and review of the revised report. Do not start C9.2 yet.


## C9 latest checkpoint — 2026-12-23

C9.1 Component Construction is ACCEPTED. Owner reported the revised real-data runner with no traceback and `ols_validation_status: PASS`; per the established workflow, no traceback/error means the requested tests/run passed unless the user reports otherwise. Focused C9.1 synthetic tests and the owner-local runner passed under the established no-traceback convention. Real-data direct OLS validation passed at first/middle/last checkpoints for NASDAQ100_INDEX and BTCUSDT_SPOT (six checkpoints total). Input fingerprint: `e370ff78c9b0f43396dcffdb0b23e006335c02fa06dc90efe3fa319be9b32e94`.

Reviewed construction report:
- NASDAQ100: 9,296 eligible target intervals, 9,068 matched (97.55%), 228 unmatched; 8,564 OK after 504-row warm-up.
- BTC: 4,458 eligible target intervals, 2,390 matched (53.61%), 2,068 unmatched; 1,886 OK after warm-up. Reduced coverage reflects exact common-interval matching; BTC-only intervals without all four factors are excluded. The 9,026 invalid target rows are pre-inception placeholder rows in the long decision panel, not failed usable BTC observations.
- Six direct OLS checkpoints agree with the efficient expanding estimator to floating-point noise. No post-warm-up decomposition failures.

C9.2 implementation is on main: component EDA module (`9a0b0547`), runner (`f5943079`), synthetic tests (`164b4d4f`), and report formatting correction (`b98a8e51`). C9.2 covers distributions/tails, signed and magnitude dependence, annual/252-common-interval rolling stability, factor/residual covariance and variance identity, coefficient paths and condition numbers. Tests and owner-local EDA run are pending. Do not freeze features or start C9.3 until the owner run/report is reviewed. No confirmatory OOS is authorized.


C9.2 implementation follow-up (main, 2026-12-23): diagnostics were expanded after the initial implementation to include annual coefficient stability and compact summaries of rolling 252-common-interval diagnostics. Relevant commits: `0672bceb6386ef4029bde41b420ce3af88ea455e` and `5d37793c5a442aa5a5c69f6c8ba088114dc12a97`. The current state checkpoint commit is `f8364851bf92132259805ca74dcaf1ce4a1fbc93`; verify the live branch head before the next write. C9.2 synthetic tests and owner run remain pending; C9.1 is closed.


## C9.2 interpretation and feature-generation checkpoint — 2026-12-23

C9.2 EDA has been reviewed and interpreted. Durable artifacts:
- `docs/research/global_macro_trading/reports/c9/component_eda_interpretation.md` — detailed interpretation of empirical results;
- `docs/research/global_macro_trading/designs/c9_feature_candidates_scientific.md` — literature-grounded candidate version.

Core empirical asymmetry: NASDAQ FACTOR variance share 89.20%, BTC RESIDUAL variance share 92.36%. Signed lag-1 ACF is weak; absolute-return lag-1 ACF is positive across all four streams. All components are heavy-tailed; BTC RESIDUAL is particularly high-variance and negatively skewed. These are descriptive findings, not predictive/causal results.

Feature freeze is explicitly OPEN. Four versions required: Research Agent initial proposal, independent Qwen proposal, scientific version, owner proposal. Owner's draft list is in JOURNAL.md. After Qwen returns, Research Agent must synthesize all four into its own integrated recommendation; do not mechanically union or copy the owner's list. C9.3 remains blocked until owner approves the integrated freeze.

Established owner-run convention: when the user reports a run without traceback/error, treat the requested run as PASS; do not demand duplicate test logs absent an ambiguity or failure.


## C9.2 four-version feature synthesis — 2026-12-23

All four required feature-design versions have been reviewed. The independent Qwen proposal is candidate #2. The comparative matrix and integrated Research Agent recommendation are in:
- `docs/research/global_macro_trading/designs/c9_feature_synthesis.md`

Integrated recommendation status: PROPOSED / awaiting owner review; NOT FROZEN.
Core direction: compact component-specific feature candidates, horizon-matched normalization, strict prior-only availability, challenger isolation and explicit redundancy/PIT checks.
Critical corrections: BPV ratios must be length-normalized (compare BPV_k/k); path trends require horizon-matched noise normalization; contemporaneous NQ FACTOR–RESIDUAL covariance does not prove lagged prediction; variance shares are not R-squared; BTC RESIDUAL heavy tails do not prove jump dominance.
C9.3 remains BLOCKED until the owner explicitly approves or revises the integrated feature specification. Do not implement or freeze features yet.


## C9.2 CLOSED — owner feature freeze — 2026-12-23

Owner explicitly approved the integrated four-stream feature composition and prohibited feature search/reselection. Normative frozen definitions: `docs/research/global_macro_trading/designs/c9_feature_synthesis.md` Section 9.
- NQ FACTOR: MOM5, TREND60, RV_RATIO20_60.
- NQ RESIDUAL: MOM20, RV_RATIO20_60.
- BTC FACTOR: MOM20 + RV_RATIO20_60 for H5; MOM60 + RV_RATIO20_60 for H20.
- BTC RESIDUAL: BPV_RATIO20_120, ROBUST_TREND60, DOWNSIDE_L1_60.
C9.2 is CLOSED. C9.3 AUTHORIZED: implement exactly the frozen feature matrix, H5/H20 labels, coverage/class support/PIT diagnostics and deterministic synthetic boundary tests. Feature search, addition, removal, substitution, ablation-based selection and retuning are PROHIBITED. C9.4 confirmatory OOS remains separately gated and NOT AUTHORIZED.


## C9.3 implementation — committed, owner run pending — 2026-12-23

Implementation on main:
- `scripts/global_macro_research/c9/features.py`
- `scripts/global_macro_research/c9/labels.py`
- `scripts/global_macro_research/c9/run_labels.py`
- `scripts/global_macro_research/c9/tests/test_features.py`
- `scripts/global_macro_research/c9/tests/test_labels.py`

Frozen version: `C9_FEATURE_FREEZE_2026-12-23_V1`. This code implements only the exact frozen vectors. No search, selection, ablation-based selection, feature additions/removals/substitutions, re-windowing, re-normalization or tuning. H5/H20 labels use the next eligible common component intervals; zero sums and insufficient future support have explicit statuses. Missing feature reason codes and continuity resets are implemented.

Next owner step: pull main; run focused synthetic tests; execute `python -m scripts.global_macro_research.c9.run_labels`; push `docs/research/global_macro_trading/reports/c9/label_support_report.md`. Research Agent reviews the support report and implementation results. C9.4 OOS remains blocked pending separate explicit owner authorization. No test or real-data PASS is claimed yet.


## C9.3 owner-run review — BTC continuity defect corrected — 2026-12-23

The owner supplied the real-data feature-reason summary. It showed zero complete BTC feature rows, with all post-warm-up BTC observations limited to history lengths 1–4. This was traced to an implementation defect: `features.py` compared each interval start with the prior interval end and therefore reset history across calendar gaps. BTC-only intervals without exact common-factor matches (notably weekends) are intentionally excluded upstream; they are not missing rows in the canonical C9 common-interval sequence. The implementation contradicted the frozen continuity definition, which is based on adjacent rows in that sequence.

Correction committed on main:
- `c62b2db0e7b8001165d67d9b4e6171ecc0641ac5`: remove calendar-endpoint reset; reset only on explicit non-OK/non-finite component rows; mark the first valid row after reset as warm-up after continuity break.
- `3b5bc7b91309d6a281b7cb3067fbf3085fa527a3`: add tests for calendar gaps not resetting and explicit invalid rows resetting full lookback.
- `8f20a1e4c589d74ee8e2de4674ea9545656b23a5`: clarify normative continuity semantics in feature synthesis Section 9.

Live main HEAD verified as `8f20a1e4c589d74ee8e2de4674ea9545656b23a5`. The previous owner-generated feature support report is superseded and must not be used to judge BTC feature coverage. Next owner run: pull main, run the focused C9 feature/label tests, then regenerate the C9.3 report. The synthetic tests and corrected real-data run are not yet runtime-verified. Frozen feature names, formulas, windows and horizons remain unchanged. C9.4 remains gated and unauthorized.

## C9.3 hardening checkpoint — 2026-12-23

Second implementation audit closed three gaps without changing the frozen feature matrix:
- Labels now require finite component returns, not merely non-null numeric values. Infinite values are excluded as both forecast origins and future eligible intervals.
- Exact feature/label origin intersections are computed per target/stream/horizon using target, stream, decision date and origin interval end. The report shows marginal counts and matched/feature-only/label-only origins; SQLite persists the summary in support_alignment.
- PIT provenance is explicit: C9.3 inherits C9.1's canonical-panel eligibility checks (feature/PIT status, age, source date, exact interval metadata and decision-after-interval boundary). The component database does not retain raw instrument-level PIT fields, so no independent row-level PIT re-audit is claimed.

The frozen feature set, formulas, windows and H5/H20 horizons are unchanged. Calendar distance alone remains non-breaking in the canonical common-interval sequence; invalid/non-OK component rows reset feature history. Commits include b4034675, 66376c82, 023d483a, 5b2b4e73, aa066c21, 836740d3, bebe3b3f and de89d254.

Current main HEAD should be checked before further writes. Runtime tests and regenerated real-data report are still pending. Next: owner pulls main, runs focused C9 feature/label tests and python -m scripts.global_macro_research.c9.run_labels, then pushes the regenerated Markdown report; the SQLite database remains local under ignored data/. C9.4 OOS remains unauthorized.

## C9.3 owner report reviewed — exact support alignment confirmed (2026-12-23)

Owner pushed a regenerated report timestamped 2026-12-23T18:53:22Z. Input fingerprint unchanged: e370ff78c9b0f43396dcffdb0b23e006335c02fa06dc90efe3fa319be9b32e94.

Exact matched feature/valid-label origins:
- NASDAQ FACTOR and RESIDUAL: 8,440 H5; 8,425 H20.
- BTC FACTOR and RESIDUAL: 1,762 H5; 1,747 H20.

Feature-only origins are exactly the unavailable future tail (5/20); label-only origins are exactly the 119-row feature warm-up. No zero-sum labels. These matched counts are the maximum C9.3 support before future train/test/model eligibility restrictions.

Audit found the calendar-gap synthetic test had inadvertently moved its changed interval to the end of sorted history and made decision date precede interval end. Test fixture corrected in a08402e4219c151f85dd5b81e1f0018e04a39d8d by shifting that row and all later rows together, preserving sequence order and PIT date ordering while creating a genuine interior calendar gap. Test-only change; production outputs unchanged.

Owner's prior focused test/run is treated as PASS under the no-error/no-traceback convention. The latest test-only correction requires one focused rerun. C9.3 is not yet fully closed pending that rerun. C9.4 OOS remains unauthorized.
