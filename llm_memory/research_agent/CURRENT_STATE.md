# Current Research State

**Last consolidated:** 2026-12-14 (H1 pooled RS implementation committed; local run pending; CNY/RUB branch closed)  
**Primary active program:** Global Macro Tool research  
**Repository:** `dstark713-oss/pipeline`, branch `main`

## Current checkpoint

- Data stages 1–3: first-cycle cross-asset data acquisition, processing and point-in-time decision panel accepted.
- Stage 4 EDA: closed; descriptive only, not predictive validation, causal identification, strategy or P&L.
- Stage 0: common research protocol approved and closed. Canonical file: `docs/research/global_macro_trading/STAGE_0_RESEARCH_PROTOCOL.md`.
- Stage 1 is active. H3-A is complete on the user's local dataset; generated OOS report and robustness diagnostics are committed. Current research assessment: **Conditionally Survived**.
- H3-A result: pooled L2 Logistic Regression across all 10 tradable instruments, H5/H20. Primary expanding/equal-asset results: H5 Brier 0.1950, Log Loss 0.5733, Balanced Accuracy 69.97%, MCC 0.402; H20 Brier 0.2133, Log Loss 0.6147, Balanced Accuracy 66.27%, MCC 0.326. No baseline by explicit user decision; do not describe these as uplift.
- Robustness: four WF/weight configurations close in aggregate; positive annual aggregate MCC across 2021–2026; PIT volatility-state performance materially weaker and heterogeneous; one-feature ablations change metrics negligibly; 9,999 circular-shift permutations, Holm family 20, adjusted p at resolution floor 0.002. These support conditional, not unconditional, survival.
- Report: `docs/research/global_macro_trading/reports/stage1_h3_a_logreg_report.md`.
- H3-A implementation: `scripts/global_macro_research/volatility/`. The report's total 118,632 prediction rows count all four WF/weight configurations; primary expanding/equal-asset rows are H5=14,994 and H20=14,664.
- H3-B first full OOS run is user-run and report-reviewed (commit `9cb71a2`). Expanding-WF row-weighted QLIKE: H5 GARCH 0.805 vs EWMA 0.599 vs HAR 0.603; H20 GARCH 0.683 vs EWMA 0.467 vs HAR 0.438 (lower is better). GARCH loses to EWMA and HAR in both predeclared paired comparisons; all four raw bootstrap p-values are at the 300-replicate floor 1/301, Holm-adjusted 0.013289. Paired CIs exclude zero. Strict pooled GARCH produced forecasts in only 125/144 unique cached fold fits (19 failures, 13.2%); report originally double-counted each cached fit across H5/H20, corrected in `f08633f`. HAR vs EWMA was not in the confirmatory family, so H20 HAR advantage is descriptive only. Model-specific metric N differs because GARCH has missing forecasts; use matched paired comparison, not unpaired aggregate table, for inference. No unit-test logs or local machine outputs were pushed/observed by assistant. Pooled GARCH is rejected as a universal model in this test; The preregistered direct EWMA-vs-HAR comparison is complete: HAR-RV is Killed at H5 and H20 under the frozen rule (both primary CIs cross zero; Holm p-values are 0.8171 and 0.2436). EWMA is retained as the sole working continuous volatility estimator/benchmark, not as a statistically proven winner or validated sizing module. Report: `docs/research/global_macro_trading/reports/stage1_h3_b_volatility_report.md`.
- H3-B performance correction after the first local run took 26 minutes: vectorized pooled GARCH likelihood over independent segments, added analytic GARCH QML gradient (avoids finite-difference objective evaluations), vectorized date-block bootstrap CIs/paired comparisons (removes repeated pandas concat), and added live fold progress/runtime diagnostics. New tests cover block continuity and vectorized CI output. Latest commits: `7cdafb5`, `8fc5990`, `30aba5a`, `2a94b3d`. Code changes have not been run against the user's SQLite or unit tests; do not claim runtime improvement or test success until the user reruns. C1 was subsequently completed and closed on 2026-12-14; it is not an active or pending task. User H4-A CNY/RUB trend baseline is now implemented, user-run and report-reviewed; both Momentum-20 and LinReg slope-60 failed the frozen H20 incremental OOS criteria. The H4-A2 CNY/RUB signed-return Ljung–Box diagnostic and conditional sign-randomization sensitivity have both been user-run and reviewed. Although segmented chi-square Q(5/10/20) passed Holm, conditional sign-randomization did not reject (Q5/Q10/Q20 Holm p=1.000; observed Q below 95% null quantiles). The user closed the CNY/RUB branch as dead. Do not continue H4 or transition to H4-B. The original C1 overnight-gap/intraday-reaction formulation and its daily lag-based redesign are historical records, not current work. Do not run a repeat audit sprint; any future data check must be narrow and hypothesis-specific. Do not divert into portfolio outcomes or label volatility forecasting a Risk Module. The LogReg and EWMA outputs are candidate market-state/volatility descriptors; their eventual use by Selector is not predetermined.

## Latest H3-B decision — 2026-12-12

- Direct EWMA(0.94) vs pooled HAR-RV comparison is complete on frozen matched OOS forecasts; no model refit or full H3-B rerun.
- Primary expanding-WF QLIKE differences (EWMA − HAR): H5 = -0.004410, 95% block CI [-0.044431, +0.030631], Holm p=0.8171; H20 = +0.028882, 95% block CI [-0.007697, +0.065681], Holm p=0.2436. Both intervals cross zero.
- Under the preregistered survival rule, HAR-RV is **Killed** at both H5 and H20. Do not retain it as conditionally survived or infer superiority from point estimates.
- EWMA(0.94) is retained as the sole working continuous volatility estimator/benchmark. It did not statistically beat HAR in the direct test; retention is pragmatic and does not establish a validated sizing module.
- H3-A pooled Logistic Regression remains **Conditionally Survived** as a complementary binary signal indicating whether future variance exceeds trailing variance.
- Architecture checkpoint: retain LogReg + EWMA as complementary research outputs for now. LogReg supplies a binary volatility-direction/regime probability; EWMA supplies a continuous variance estimate. Neither is yet a validated portfolio sizing decision rule.
- Required next gate: test decision quality, not just forecast loss. Specify the sizing mapping and comparator before evaluation; assess realized portfolio volatility, drawdown, turnover, transaction costs and risk-budget adherence under the same OOS chronology. No claim of sizing-module survival until that test passes.
- Report: `docs/research/global_macro_trading/reports/stage1_h3_b_ewma_har_comparison.md`; preregistration: `docs/research/global_macro_trading/reports/stage1_h3_b_ewma_har_design.md`.

## Independent hypothesis pools

Keep all pools separate; thematic similarity does not authorize merging or treating them as independent confirmations.

1. Research Agent pool: six candidates in `docs/research/global_macro_trading/reports/eda/stage5_hypothesis_map.md`.
2. Claude pool: ten concepts C1–C10 in `docs/research/global_macro_trading/reports/eda/claude_independent_hypotheses.md`; proposals only, not empirical evidence.
3. User-authored pool: H1–H6 in `docs/research/global_macro_trading/reports/eda/user_authored_architecture.md`; conceptual hypotheses distinct from the other pools.

Approved sequence: `docs/research/global_macro_trading/reports/eda/stage5_research_roadmap.md`.

## Global Macro Tool architecture

- H-modules produce standardized forecasts/state/risk outputs.
- Selector evaluates conditional usefulness, redundancy, conflicts, reliability and abstention.
- Transparent Sizing & Portfolio layer constructs a joint target allocation.
- Tool maintains its own persistent virtual portfolio; it need not match the user's real portfolio.
- Fixed tradable universe: IMOEX, BTC, ETH, Nasdaq 100, S&P 500, Copper, Brent, Gold, RGBI, CNY/RUB.
- Maximum five simultaneous virtual positions; zero to five allowed.
- Selector starts with Ridge/Elastic Net baseline; Sizing starts as a transparent optimizer, not PPO/RL or black-box weight prediction.
- No broker API, automated execution or real-account management. Execution costs are modeled only for research.

## Data and methodological invariants

- First-cycle panel: 17 series = 10 tradable instruments, 5 non-tradable context markers, 2 volume-only MOEX proxies.
- Decision timestamp approximation: 00:05 UTC on date D; features use observations dated strictly before D.
- H means usable observations, not identical calendar days or certified exchange sessions.
- Crypto weekends remain; no synthetic bars, forward fill or zero-return imputation.
- CNYRUBF and IMOEXF are volume proxies only.
- Brent, Gold and Copper retain `VENDOR_CONTINUOUS_ASSUMPTION`; not verified same-contract returns or executable futures P&L.
- Raw/processed databases and machine run outputs remain local and out of Git.

## Evidence language

- **Committed:** code/report exists in Git.
- **User-run:** user reports execution or commits generated outputs.
- **Reviewed:** assistant inspected committed code/report, without reproducing execution.
- **Runtime-verified:** actual execution output was observed.
- **Hypothesis:** not empirically tested.

Do not claim tests passed or local runs succeeded without observed runtime output.

## Canonical navigation

- Program overview: `docs/research/global_macro_trading/README.md`
- Research protocol: `docs/research/global_macro_trading/STAGE_0_RESEARCH_PROTOCOL.md`
- Workflow: `docs/research/global_macro_trading/WORKFLOW.md`
- Research journal: `docs/research/global_macro_trading/JOURNAL.md`
- Stage 5 roadmap: `docs/research/global_macro_trading/reports/eda/stage5_research_roadmap.md`
- H3-A/H3-B design: `docs/research/global_macro_trading/reports/eda/stage1_h3_volatility_design.md`
- H3-A results: `docs/research/global_macro_trading/reports/stage1_h3_a_logreg_report.md`
- H3-B implementation/results: `scripts/global_macro_research/volatility/h3b.py`, `docs/research/global_macro_trading/reports/stage1_h3_b_volatility_report.md` (generated after local run)
- H3-A/H3-B code and run instructions: `scripts/global_macro_research/volatility/README.md`
- User-authored Tool architecture: `docs/research/global_macro_trading/reports/eda/user_authored_architecture.md`
- Agent role/invariants: `llm_memory/research_agent/CONTEXT.md`
- Reusable findings from historical Russian-equity track: `llm_memory/research_agent/KNOWLEDGE.md`

## Preserved separate tracks

Earlier Russian-equity stock-selection research, signal tools and portfolio records remain separate historical/operational workstreams. Do not rewrite their evidence as Global Macro results.


## C1 feasibility correction — 2026-12-12 (historical; superseded by closure)

- Original overnight-gap/intraday-reaction formulation was not implementable on the known daily-only dataset; no intraday dataset existed in this research track.
- Responsibility was shared: Claude proposed the attractive but data-incompatible hypothesis; Research Agent endorsed it; architect failed to check the known data-frequency constraint.
- C1 was temporarily redesigned as a daily lag-based test. It was later implemented, evaluated through Stage A and Stage B, and formally closed on 2026-12-14; see the closure record below.
- This section is retained as decision history only. C1 is not an active, pending, or next task.


## C1 Stage A — approved, implementation in progress (2026-12-13)

- Approved association-first design: `docs/research/global_macro_trading/reports/stage1_c1_association_design.md`.
- First inspect data relationships, no if-else trading rule and no ML. Primary time-series Spearman IC:
  - S&P 500 daily log return → IMOEX;
  - VIX daily log change → IMOEX;
  - CNY/RUB daily log return → RGBI.
- H1/H5 are the six-test confirmatory family; H20 secondary. Two-sided inference, circular moving-block bootstrap (40 target observations, 9,999 repetitions, seed 29), Holm correction across fixed family size 6.
- Report calendar-year, expanding-prefix and latest rolling-5Y stability as diagnostics only.
- Feature observations must be strictly earlier than decision date; retain predictor source date/age. Targets are future cumulative log returns and must respect continuity.
- No optimized thresholds, if-else rule, causal claim, or model fitting in Stage A. Full-sample association does not establish incremental OOS value.
- Stage B Ridge own-history vs extended is deferred until Stage A results are reviewed and a separate design is approved.
- Implementation committed: `scripts/global_macro_research/c1_association.py`; it loads only IMOEX, RGBI, SP500_INDEX, VIX, CNYRUB_TOM and performs the one hypothesis-specific pass. Pure-function tests: `scripts/global_macro_research/tests/test_c1_association.py`. Run instructions: `scripts/global_macro_research/README.md`. Neither tests nor the local SQLite experiment have been run/observed by the assistant.


## C1 Stage A implementation checkpoint — 2026-12-13

- Code committed: `scripts/global_macro_research/c1_association.py`.
- Tests committed: `scripts/global_macro_research/tests/test_c1_association.py`.
- Run instructions: `scripts/global_macro_research/README.md`.
- Script reads only the five approved series and writes local panel, external association, own-history diagnostics, temporal-stability and run-metadata outputs plus the Markdown report.
- Default run is 9,999 circular moving-block bootstrap repetitions, 40-observation blocks, seed 29; a reduced-repetition smoke run is explicitly non-inferential.
- Runtime status remains **not run / not verified** until the user runs unit tests and the local experiment and shares/pushes outputs.


## C1 regime-stability extension — 2026-12-13

- User's key concern: full-history US market → IMOEX association may be driven by older history and may weaken/disappear after 2022; recent generative-AI milestones may not have a plausible direct economic channel into IMOEX. This is a hypothesis, not a conclusion.
- Calendar-year rho stability is now the highest-priority C1 diagnostic.
- Fixed exploratory regime boundaries: 2022-01-01, 2022-02-24, 2022-11-30 (ChatGPT public launch), 2024-05-13 (GPT-4o), 2026-06-30 (Claude Sonnet 5). Report N and treat recent post-event slices as potentially underpowered. These are not causal event studies.
- Correct current bootstrap gap handling: preserve the full target-observation timeline and missingness mask when resampling contiguous blocks. Keep 40 observations primary; 20/60 sensitivity only.
- Report predictor age p90/max and effective bootstrap sample size distribution.
- Stage B Ridge remains deferred. No broad data audit or post-hoc addition of predictors.


## C1 Stage A stability implementation — 2026-12-13

- Implemented gap-preserving, vectorized circular moving-block bootstrap: resample the complete ordered target timeline, then apply predictor/target validity masks. Missing rows are not dropped before block construction.
- Full-sample association outputs now include predictor-age median/p90/max and effective bootstrap N distribution.
- Calendar-year rho/N are output chronologically for all three pairs and H1/H5/H20, including low-N rows with warnings. Expanding-prefix and latest rolling-5Y diagnostics remain.
- Regime comparisons use fixed cutoffs 2022-01-01, 2022-02-24, 2022-11-30, 2024-05-13 and 2026-06-30. Pre observations are valid only when their full forward target interval ends before the cutoff; post decisions begin on/after cutoff. Invalid rows remain masked positions in each regime timeline.
- Full-sample and pre/post rho-difference bootstrap sensitivity: block lengths 20/40/60; 40 remains primary. Event comparisons are exploratory, not causal, and outside the six-test Holm family.
- New local outputs: `regime_stability.csv`, `bootstrap_sensitivity.csv`; report now prints annual and regime diagnostics.
- Tests and README updated. **Runtime status remains not run / not verified**: no local tests or SQLite experiment have been executed/observed by the assistant. User must run them locally and provide outputs. Stage B Ridge remains deferred.


## C1 debug fix — 2026-12-13

- Root cause of user traceback: `_own_history_diagnostics()` was deleted accidentally when replacing the temporal-stability function section; run_experiment still called it. Restored it for own_return_1/5/20 × future H1/H5/H20 descriptive ICs, kept separate from the external confirmatory family, and added a regression test.
- Additional defect found: regime bootstrap arrays included the opposite regime's entire timeline as masked rows. Now each regime is sliced to its own chronological span, retaining invalid rows within that span.
- Commits: `a62d7cd`, `8f017a8`, `854062b`.
- Runtime verification pending. No claim that tests pass until the user reruns them locally.


## C1 bootstrap inference correction — 2026-12-13

- User pushed the regenerated report in commit `222a6dd`; report includes full-sample, annual and regime diagnostics.
- Static review found non-finite bootstrap replicates were not excluded before regime-difference percentile intervals and p-values. Some report rows therefore showed `CI = NA` with a numeric p-value; those regime inference fields are invalid and must not be interpreted.
- Corrected general bootstrap summaries and paired pre/post regime comparisons to use finite replicates only. `bootstrap_valid` now counts finite usable replicates; effective-N summaries use the same paired-valid replicate subset.
- Added handling for unequal bootstrap output lengths when one regime timeline is shorter than the minimum two-block threshold.
- Regression tests added for non-finite replicate filtering and short-regime timelines. Commits: `140f04f`, `0bffabc`, `b85bf9`, `63499e7`, `09f186c`.
- The report was regenerated and pushed in commit 4042d64 after the finite-bootstrap correction commits. The corrected report is reviewed as a report artifact, but local raw CSVs/run metadata are not committed, so independent numerical reproduction remains unavailable. Unit tests and the local experiment have not been executed/observed by the assistant.


## 2026-12-14 — C1 Stage B Ridge gate implemented

- Stage A C1 report 4042d64 is later than the bootstrap correction commits and reflects the corrected report generation. Raw local CSVs/run metadata were not pushed; independent reproduction is still unavailable. No claim of unit-test success.
- User authorized proceeding to Stage B. Frozen design: docs/research/global_macro_trading/reports/stage1_c1_stage_b_ridge_design.md.
- Implemented monthly expanding WF own-history Ridge vs extended Ridge for separate IMOEX and RGBI targets. External feature sets are exactly Stage A's: IMOEX adds SP500+VIX; RGBI adds CNY/RUB. No predictor expansion or model tuning.
- Fixed alpha=1, fold-only feature/target standardization, min 756 complete train rows, forward-label purge at test-month boundary, same complete-case sample for own/extended, zero and expanding-mean baselines.
- H1/H5 primary, H20 secondary; fixed four-comparison Holm family; paired 9,999-repetition circular block bootstrap with 40 OOS rows. Annual and post-2022 paired ΔMSE diagnostics added.
- Code: scripts/global_macro_research/c1_stage_b_ridge.py; tests scripts/global_macro_research/tests/test_c1_stage_b_ridge.py; README updated. Commits recorded in JOURNAL.
- **Runtime status: not verified.** User must run unit tests and the local Stage B script against their Stage A panel. No model conclusion exists until report/outputs are reviewed.

## Context refresh — public research/media sprint (2026-12-13, separate repo)

- Canonical editorial repo: dstark713-oss/irl-publishing, not pipeline.
- Approved architecture lives at strategy/public_research_media_architecture.md; own site is central public hub, GitHub is technical evidence base, no automatic cross-posting.
- Routing: Pulse trade log; VC.ru research checkpoints; Habr completed research; Smart-Lab periodic portfolio/logic changes only after launch gate; LitRes book; website hub/dashboard/research map.
- Visual standard: black/grey, strict Mermaid-like block diagrams, no decoration.
- Global Macro EDA publication P-011 is ready-for-owner-review, not published. Draft publications/drafts/2026-12-13-global-macro-eda.md; monochrome flow at visuals/global-macro-eda-flow.mmd. Owner must verify figures/provenance and later confirm URL/date/metrics.
- AI workflow segment is approved as a practical process observation, not market evidence. AI subscription economics / ChatGPT-Qwen-DeepSeek comparison remains deferred to separate article due absence of comparable cost/quality/performance measurements.


### Stage B implementation detail update

- Annual paired incremental ΔMSE is a descriptive estimate/N only; annual unadjusted p-values were removed to avoid false confirmatory interpretation. Formal inference remains the fixed four primary H1/H5 comparisons and separate post-2022 aggregate diagnostic.
- Latest implementation refinement: 24fb6ec. No GitHub Actions runs were returned for implementation/test commits. No runtime or test pass is claimed.


- Additional Stage B exploratory regime cut added: post-2022-02-24 paired ΔMSE beside post-2022-01-01; neither adds confirmatory tests. Code commit 0ad5d39, design commit e48788b, README commit 1542ae1.


## 2026-12-14 — C1 closed; proposed next gate H4 CNY/RUB

- User agreed to close C1 after Stage B. Verdict: **Not Survived under tested linear incremental-prediction specification**. Stage A historical associations did not translate into statistically confirmed incremental OOS forecast improvement from external predictors over own-history Ridge (primary four H1/H5 paired tests: all CIs cross zero; Holm nonsignificant).
- Do not interpret as proof no cross-market transmission exists. No causal inference; nonlinear/state-conditional relations not tested. No model/predictor fishing to revive C1. Preserve Stage A as descriptive association only.
- Provenance caveat: report pushed and reviewed; raw OOS CSVs/run metadata absent from commit, Actions/status empty, assistant did not verify local tests/run. Independent numerical reproduction limited.
- Roadmap candidate next: user H4 own-series CNY/RUB trend/persistence, simple methods + naive baseline. Proposed design is pending user review; not authorized to implement/run until user approves.


## Current queue clarification — 2026-12-14

- C1 is closed: **Not Survived under tested linear incremental-prediction specification**. No further C1 model search is authorized.
- User H4 is approved for Stage 1 block A: separate own-series CNY/RUB Momentum-20 and LinReg slope-60 trend baselines. Frozen design: docs/research/global_macro_trading/reports/stage1_h4_a_trend_design.md.
- H4-A implementation: scripts/global_macro_research/h4_momentum.py and scripts/global_macro_research/h4_linreg_slope.py are separate feature modules; scripts/global_macro_research/h4_common.py is the shared PIT/WF/inference core; scripts/global_macro_research/h4_trend.py is the entry point; tests: scripts/global_macro_research/tests/test_h4_trend.py.
- H4-A targets future cumulative CNY/RUB log returns H5/H20/H60; H20 primary. Separate one-feature OLS forecasts, monthly expanding WF, minimum 756 train rows, full forward-label purge, zero and expanding-mean baselines, 9,999 circular moving-block bootstrap repetitions with block 40, Holm family 4. Annual stability is descriptive.
- H4-B is a later conditional-information gate, not implemented in this block: test whether autocorrelation, directional path quality (candidate Efficiency Ratio), and volatility regime add information beyond a surviving trend baseline. The motivating high-volatility + clean upward-move idea is a hypothesis, not a result. This is alpha/return research, not a risk-management module. Logistic Regression with predeclared transformed/interactions is the preferred initial challenger; a shallow tree may be considered; Gradient Boosting is excluded from the current proposal.
- Runtime status: user-run H4-A experiment and generated report are reviewed; machine-readable outputs were not pushed. Unit-test execution remains unverified by the assistant. Scientific verdict is recorded in the section below.


## 2026-12-14 — H4-A results reviewed; trend specifications closed

- User-run H4-A report pushed in commit `1d7afd8d877bd38c101bd8976bbcf3d553ca42c6`; report: `docs/research/global_macro_trading/reports/stage1_h4_a_trend_report.md`.
- Frozen H20 primary OOS results:
  - Momentum-20: MSE 0.0049971 vs zero 0.0044646 and expanding mean 0.0045466; paired ΔMSE +0.0005325 vs zero (95% CI [-0.0003101, +0.0019239], Holm p=0.775) and +0.0004506 vs mean (CI [-0.0004197, +0.0018081], Holm p=0.775).
  - LinReg slope-60: MSE 0.0052176 vs zero 0.0048655 and expanding mean 0.0049181; paired ΔMSE +0.0003521 vs zero (CI [-0.0001342, +0.0010279], Holm p=0.7257) and +0.0002995 vs mean (CI [+0.0000067, +0.0007116], Holm p=0.350).
- Both feature modules are worse than both baselines by point MSE on H20. No confirmatory comparison survives the fixed Holm family. H5/H60 are secondary and do not rescue the primary result.
- Verdict: H4-A **Not Survived under the tested Momentum-20 and LinReg-slope-60 one-feature OLS specifications**. This does not prove that CNY/RUB has no serial dependence, no nonlinear predictability, or no conditional trend effects. Do not tune windows or combine the failed features to revive H4-A.
- Runtime/provenance: report is user-generated and reviewed. It reports 12,543 OOS prediction rows. The generated machine-readable CSV/JSON outputs under `data/gm_dataset/h4_a/` were not found in GitHub; independent numerical reproduction is therefore limited. No Actions/workflow run or combined status was returned for the report commit. Unit-test execution remains unverified by the assistant; do not claim tests passed.
- Next candidate, not yet approved for implementation: a separate, indicator-free statistical diagnostic of CNY/RUB log-return autocorrelation. It must test returns, not nonstationary price levels; predeclare a small lag family and temporal-stability diagnostics. Volatility clustering in absolute/squared returns is a different question and must not be conflated with directional return autocorrelation. No AR model, trading rule, or H4-B feature engineering is authorized by this note.


## 2026-12-14 — H4-A2 sign-randomization sensitivity implemented

The first user-run H4-A2 report showed full-sample segmented Ljung–Box significance at Q(5), Q(10), Q(20), but annual Q20 results were sparse. The four nominal annual p-values below 0.05 (2014, 2017, 2022, 2024) reduce to two after an additional Holm correction across the 14 reported years (2014 and 2017). Annual checks remain descriptive and post-hoc.

A methodological correction was made before the sensitivity implementation: an ordinary moving-block bootstrap of observed signed returns is not a suitable null generator for this test because it retains much of the serial dependence being tested. Instead, implemented a conditional within-segment sign-permutation test:
- permute observed signs within each continuity segment while holding each absolute return, date position, missingness and segment-level sign counts fixed;
- compute the same segmented Q(5/10/20) statistic;
- use 9,999 Monte Carlo repetitions, deterministic lag-specific seeds, upper-tail plus-one p-values, and Holm correction across the fixed three-test family;
- preserve volatility clustering in the absolute-return path.

This tests a stronger, distinct null: sign assignments are exchangeable across dates within each segment, conditional on observed magnitudes and segment-level sign counts. It is not assumption-free; chronological sign-magnitude dependence or other sign non-exchangeability can affect validity. Treat it as a sensitivity check alongside, not a replacement for, the original segmented chi-square approximation.

Files:
- design: `docs/research/global_macro_trading/reports/stage1_h4_a2_sign_randomization_design.md`
- implementation: `scripts/global_macro_research/h4_a2_sign_randomization.py`
- tests: `scripts/global_macro_research/tests/test_h4_a2_sign_randomization.py`
- report generated by local run: `docs/research/global_macro_trading/reports/stage1_h4_a2_sign_randomization_report.md`

Commits: implementation `492a928`, tests `f21a548`, design `27eda14`, README update follows.

Runtime status: code and tests committed only. The assistant has not run the local unit tests or the user's SQLite experiment. No empirical conclusion from the randomization check exists until the user runs it and pushes the compact report.


## 2026-12-14 — H1 Relative Strength design approved; CNY/RUB closed

- User explicitly closed the CNY/RUB H4 branch as dead. H4-A failed its frozen trend specifications; H4-A2's conditional sign-randomization sensitivity did not confirm the apparent full-sample Ljung–Box significance (Q5/Q10/Q20 Holm p=1.000). No further H4/CNYRUB exploration is authorized.
- Current research focus: user-authored H1 Relative Strength. Approved design: `docs/research/global_macro_trading/reports/stage1_h1_relative_strength_design.md`.
- Separate branches: Intra-class (equity: IMOEX/Nasdaq 100/S&P 500; crypto: BTC/ETH; commodities: Brent/Copper/Gold) and Inter-class (all ten tradable instruments). RGBI and CNY/RUB are singletons and have no intra-class rank.
- Simple RS-20 is primary lookback; RS-60 secondary. H5 is primary target horizon; H20 secondary. Crypto's two-member group is evaluated only with descriptive pairwise ordering/coverage, not as ordinary cross-sectional Rank IC.
- Simple RS must pass its own OOS gate before H2 ML. Ridge/Elastic Net is the initial challenger only for a surviving branch; compare against simple RS on matched OOS dates. Branch correlation alone cannot decide combination; evaluate joint incremental OOS value after separate branch evaluation.
- Design commit only: no RS code, unit tests, local SQLite experiment or runtime verification is included. Operational PIT/coverage and exact confirmatory inference settings must be frozen before implementation/run.


## 2026-12-14 — H1 pooled ML design / H4 ARIMA recovery checkpoint

- EDA review of committed `reports/eda/eda_atlas.md` and `eda_for_review.md`: signed-return ACF generally small (CNY/RUB max listed 0.0778 lag 2; IMOEX 0.0648 lag 1; RGBI 0.0716 lag 2); absolute-return dependence materially stronger (CNY/RUB 0.3983 lag 1; RGBI 0.4134; IMOEX 0.3806). This supports volatility/state research, not automatically directional relative-return features. Stage-4 EDA is descriptive, not OOS.
- H1 pooled ML proposed pack restricted to two features: date-wise cross-sectional ranks of trailing RS-20 and RS-60. No RS-5, REV-1, VOL-20, raw return lags, cross-market markers, ticker dummies or interactions. Proposed primary L2 Logistic Regression for top-half future-return label; Ridge challenger predicts continuous future relative rank. Feature design: `docs/research/global_macro_trading/reports/stage1_h1_pooled_ml_design.md` (commit 2fe634c). Proposal only; parameters/coverage and inferential family still need freeze; no code or local run.
- Intra-class RS/ML remains separate from pooled/inter-class; class diagnostics are not authorization for class-specific rescue.
- User recovered omitted H4 CNY/RUB ARIMA candidate from authored architecture. Proposed bounded ARIMA(p,0,q), p/q≤1, AIC selection inside train folds, H5 primary/H20 secondary, against zero/expanding mean and tested Momentum-20/LinReg-slope-60. EDA gives low prior for signed-return forecasting; conditional sign-randomization LB sensitivity did not reject. Design `docs/research/global_macro_trading/reports/stage1_h4_cnyrub_arima_design.md` (commit adff03d). Not implemented/run; exact WF/inference settings pending freeze.
- Current immediate research gate: finish operational freeze of H1 pooled ML and ARIMA designs, then user approval before implementation. Do not claim tests/SQLite runs.


## 2026-12-14 — ARIMA CNY/RUB inference settings frozen by user

User confirmed: CNY/RUB only; expanding walk-forward; monthly refit cadence; five-year pretraining; H5/H20; bootstrap design delegated to assistant; error-based practical effect with no arbitrary absolute MSE threshold; predictive correlation/IC screen >0.02; p-value <0.05; random baseline required; annual robustness may include isolated bad years but clear monotonic degradation is disqualifying. Frozen specification in `stage1_h4_cnyrub_arima_design.md`. Interpretation note: this is a univariate time-series forecast, so cross-sectional Rank IC/ICIR is not applicable; use predictive Pearson correlation (called predictive IC informally), its block-bootstrap CI, and annual diagnostics. Ten paired MSE comparisons (five baselines × two horizons) receive Holm correction. Design only; no implementation or run.


## 2026-12-14 — CNY/RUB ARIMA implementation committed; runtime pending

- Implementation: scripts/global_macro_research/h4_arima_cnyrub.py
- Unit tests: scripts/global_macro_research/tests/test_h4_arima_cnyrub.py
- Main entry point: python -m scripts.global_macro_research.h4_arima_cnyrub
- Test command: python -m unittest scripts.global_macro_research.tests.test_h4_arima_cnyrub -v
- Uses existing read-only CNYRUB_TOM input loader and canonical decision calendar. Expanding WF, five-year minimum (1,260 usable returns), calendar-month refit, AIC selection over four fixed ARIMA(p,0,q) candidates, d=0; recursive forecasts with state update between refits.
- Matched comparators reuse H4-A Momentum-20 and LinReg-slope-60 implementations plus zero, expanding mean and train-only random expected loss (1,000 draws/origin).
- Inference: paired circular MBB block 20, 9,999 reps, seed 20261214; Holm family 10 for five baselines × two horizons. Predictive IC p-values use separate Holm family 2. Annual ICIR is descriptive; annual error ratios flag sustained monotonic deterioration only.
- Local outputs: data/gm_dataset/h4_arima_cnyrub/ (panel, OOS predictions, monthly fit log, metrics, annual metrics, paired tests, IC inference, annual robustness, metadata). Human report: docs/research/global_macro_trading/reports/stage1_h4_cnyrub_arima_report.md.
- README updated with git pull, tests, main run and smoke-run commands.
- Code/docs commits exist. Assistant has not executed unit tests or the user's local SQLite experiment. Do not mark runtime verified until user runs and pushes report/data summaries.


Implementation detail correction: five-year pretraining is enforced as both (a) at least 1,260 finite usable daily returns and (b) at least five calendar years from first in-segment return to the refit origin. Missing returns inside a continuity segment cause a hard failure rather than timeline compression. Latest code blob: e5c15d3fbac1b6a18f6df80b423f083293900840; latest test blob: a5a43962c8029cefd92a7515e5639b42219512e7. Runtime still pending user execution.


## 2026-12-14 — ARIMA N/A root cause and MOEX calendar correction

## 2026-12-14 — ARIMA N/A root cause and MOEX calendar correction

User-run ARIMA report showed 165/165 monthly refits as INSUFFICIENT_PRETRAIN, zero fitted months. Diagnostic showed CNYRUB_TOM split into nine continuity segments solely by eight Saturday rows classified as MOEX_WEEKEND_EVENT_NOT_DAILY_CLOSE. All eight dates were official MOEX working Saturdays: 2016-02-20; 2018-04-28, 2018-06-09, 2018-12-29; 2021-02-20; 2024-04-27, 2024-11-02, 2024-12-28. Official MOEX sources confirm the trading status; 2025-11-01 was already whitelisted.

Correction committed:
- process_dataset.py now retains the nine registered official MOEX working Saturdays as USABLE, without breaking continuity; other weekend-labelled MOEX events remain excluded and break continuity.
- PROCESSING_VERSION bumped to 2026-12-14-mox-working-saturday-v5.
- volatility/data.py and build_decision_panel.py updated to require the new processing version.
- test_process_dataset.py now tests all nine working Saturdays and Friday→Saturday→Monday return continuity.
- README documents the required Stage 0 rebuild order.
- Separate existing ARIMA annual_robustness reindex guard is present on main; the user's earlier KeyError came from a stale local copy and should be rechecked after git pull.

Commits (main):
- process rule: 08273f3, later documentation update 43ddfa1
- loader version: 1fcb402
- decision-panel version: 7096298
- tests: d6785c8, later continuity integration test e3e5013
- README: 51bab44

Required local sequence:
1. git pull origin main
2. run process_dataset tests
3. rebuild global_macro_processed.sqlite with process_dataset
4. rebuild global_macro_decision_panel.sqlite with build_decision_panel
5. run ARIMA tests
6. rerun ARIMA and inspect monthly_fit_log.csv / run_metadata.json.

Runtime is NOT yet verified. Assistant has not run local tests, rebuilt SQLite, or run ARIMA. Do not treat the ARIMA hypothesis as survived or killed from the prior all-N/A run; that run never reached model fitting.

 
## 2026-12-14 — H4 CNY/RUB ARIMA OOS review: Killed

Reviewed user-generated report docs/research/global_macro_trading/reports/stage1_h4_cnyrub_arima_report.md (report blob 8a7926855ce6dd7d87366b020d0b73451e71ab30). Calendar correction restored continuity and the model produced OOS forecasts: 103/165 monthly refits fitted; OOS N=2,151 (H5), 2,136 (H20).

Frozen-gate results:
- H5 ARIMA MSE 0.00101935 vs zero 0.00095584; relative MSE reduction -0.93%. Paired ΔMSE +9.38e-6, 95% block CI [-3.78e-6, 2.63e-5], one-sided p=.8817, Holm p=1.
- H20 ARIMA MSE 0.00485098 vs zero 0.00421978; relative MSE reduction -1.34%. Paired ΔMSE +6.40e-5, CI [-1.07e-4, 2.53e-4], p=.7627, Holm p=1.
- Against expanding mean, ARIMA is effectively tied but slightly worse at both horizons; Holm p=1.
- Trend comparators show isolated unadjusted gains (notably H20 vs LinReg-slope-60 raw p=.0294), but Holm p=.2352; no confirmatory pass.
- Predictive time-series IC is negative and significant: H5 -.1496, H20 -.1833; Holm p=.0284 for both. This fails the frozen positive IC screen >+.02 and indicates anti-predictive association, not usable positive directional skill.
- Annual degradation diagnostic flags H5 due to worsening annual predictive IC; H20 does not flag. This does not change the already-failed primary gates.
- ARIMA beats the train-only random expected-loss baseline, but design explicitly states that random is only a sanity floor and cannot establish survival.

Classification: KILLED under the frozen ARIMA(p,0,q), p/q≤1, monthly expanding-WF specification. No post-hoc sign inversion, higher-order ARIMA, alternate differencing or further CNY/RUB fishing. The old all-N/A run remains invalid; this new report is the actual OOS test.

Assistant reviewed code and report but did not run local tests or SQLite. Runtime provenance remains user-reported; report itself does not include full status-count breakdown for the 62 non-fitted months, which should be retained in local monthly_fit_log.csv but is not needed to alter the gate decision.


## 2026-12-14 — H1 pooled inter-class simple RS implementation

User approved implementation of the fixed ten-instrument pooled/inter-class RS rule after freezing the operational test protocol. Scope is inter-class only; intra-class RS remains separate and is not included.

Implementation:
- \`scripts/global_macro_research/h1_pooled_rs.py\`
- Tests: \`scripts/global_macro_research/tests/test_h1_pooled_rs.py\`
- Run documentation: \`scripts/global_macro_research/README.md\`
- Frozen operational amendment: \`docs/research/global_macro_trading/reports/stage1_h1_relative_strength_design.md\`, section 11.

Frozen run:
- RS20 primary, RS60 descriptive only; H5 primary, H20 secondary.
- Strict-prior features from the canonical decision panel; maximum source age three calendar days.
- Complete ten-name feature and target cross-sections only.
- Per-date Spearman Rank IC, Top5-All and Top5-Bottom5 future-return spreads; Hit Rate descriptive.
- Top5 cutoff ties excluded from Top5 spread metrics; no ticker-order tie-break.
- Circular moving-block bootstrap over the full canonical decision calendar, block 20, 9,999 repetitions, fixed seed; Holm family size six.
- Minimum 500 valid dates per metric/horizon.
- No fitted model, portfolio construction or portfolio metrics.

Local tests and SQLite experiment have NOT been run by the assistant. Runtime remains pending until user execution and report review. Human report target: \`docs/research/global_macro_trading/reports/stage1_h1_pooled_rs_report.md\`.


Pre-run inference geometry correction: the panel is a daily calendar but H20 represents 20 usable market observations. To avoid a bootstrap block shorter than the calendar span of overlapping H20 labels, the block length was increased from 20 to 40 calendar days before any local run/results. Minimum inferential coverage was raised from 500 to 800 valid dates (20 nominal blocks). This is a prospective design correction, not result-driven tuning. Current code constants are authoritative.


Implementation detail: forward labels are read from the canonical decision panel's \`forward_targets\` table rather than reconstructed independently. The code converts canonical simple returns to cumulative log returns with log1p and verifies each target start anchor equals the feature's prior source close. This preserves the panel's masked-row and continuity checks.


Interpretation caveat: this H1 run is a historical forward-origin test, not a separately reserved untouched holdout. The deterministic formula uses strictly prior features, but the hypothesis was selected during the broader research process. Holm controls the registered six-test RS family only, not the entire prior research path.
