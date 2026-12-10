# Current Research State


## Authorial model-hypothesis dialogue checkpoint — 2026-12-10

The user has begun a long conceptual dialogue with ChatGPT to develop a distinct **authorial model-hypothesis pool**. Do not turn the dialogue into an implementation plan, testing plan, audit, ranking exercise or forced merge while it is in progress. The purpose is independent thought and formulation of the user's own concepts.

Independent source documents remain separate:
- Research Agent's initial six-hypothesis map: `docs/research/global_macro_trading/reports/eda/stage5_hypothesis_map.md`.
- Claude's independent ten-concept pool: `docs/research/global_macro_trading/reports/eda/claude_independent_hypotheses.md`.

Claude concepts: C1 gap/intraday absorption; C2 shock composition; C3 RUB/CNY channel decomposition; C4 drift-versus-jump process; C5 joint tails/contagion; C6 nonlinear attention threshold; C7 crypto weekend information; C8 event time; C9 factor/residual coordinate system; C10 PIT cross-sectional Russian-equity response to global shocks. Claude highlighted C2, C3 and C1 as its most interesting concepts. It did not open the existing six-hypothesis map and did not run models/tests.

**Return checkpoint after the dialogue:** Stage 4 EDA closed; both independent concept documents preserved; original six hypotheses remain unchanged; authorial pool is a separate developing artifact/conversation; no Stage 5 implementation or experiment has been approved or started. Restore this checkpoint directly after the dialogue, without asking the user to repeat prior context.

## Active global macro research state — 2026-12-10

**This is the current state of the global macro research program and supersedes older global-macro next-action notes below.** Other research tracks in this file remain separate.

- **Stage 4 EDA: CLOSED / reviewed as descriptive research.** The modular EDA package and user-generated reports are in `scripts/global_macro_research/eda/` and `docs/research/global_macro_trading/reports/eda/`.
- Canonical reports: `eda_atlas.md`, `eda_for_review.md`. Full human-readable interpretation has been copied into `docs/research/global_macro_trading/JOURNAL.md`.
- EDA covered distributions/tails, temporal behavior, serial dependence, exact-interval cross-asset dependence, lead/lag and lagged-volatility-state contrasts. Findings are descriptive only; no predictive validation, causal identification, p-values, independent holdout, fitted strategy or P&L.
- Volatility-state alignment was corrected: state for return t uses only the prior 63 returns, excluding return t itself. A regression test was added. Assistant did not run local tests; no passing test suite is claimed.
- **Stage 5 hypothesis map drafted:** `docs/research/global_macro_trading/reports/eda/stage5_hypothesis_map.md`.
- Six candidates: (1) realized-volatility forecasting (EWMA/HAR-RV/GARCH benchmark family); (2) cross-market information transmission into IMOEX/RGBI; (3) conditional cross-asset covariance/dependence; (4) commodity-to-IMOEX transmission; (5) CNY/RUB medium-horizon persistence; (6) VIX/US13W as state markers.
- Suggested first batch is H1 volatility forecasting + H2 cross-market transmission, with separate target definitions, metrics and reports. This is a Research Agent recommendation only. **Await user selection before implementing Stage 5.**
- Do not turn the RGBI rank-vs-Pearson anomaly into ordinary momentum without separate distribution/outlier/time-stability diagnosis.
- Keep the agreed date-based daily-bar simplification and Yahoo vendor-continuous commodity caveat explicit. Do not reopen completed data audits absent a concrete material defect.


**As of:** 2026-12-10

## Active checkpoint: H4/H5/H6 combined hypothesis pass (2026-12-09)

The user approved implementing all three tests in one bounded run. Canonical implementation:
- Runner: `scripts/portfolio/run_three_hypotheses.py`
- Regression tests: `scripts/portfolio/test_three_hypotheses.py`
- Design and deterministic gates: `docs/portfolio/THREE_HYPOTHESES_DESIGN_2026-12-09.md`
- Human output: `docs/portfolio/three_hypotheses_2026-12-09.md`
- Machine output: `data/portfolio_research/three_hypotheses_2026-12-09.json` (Git-ignored)

Approved tests:
- **H4:** Ridge Target B/H20 TOP10 with PIT TOP50 trailing-volatility top-quintile exclusion. Compare baseline, filtered strategy with residual SBMM cash, and filtered full-exposure control. Include wf1-wf4 and consume `final_lockbox` as explicitly authorized; it is no longer an untouched holdout.
- **H5:** predefined VIX + US10Y stress state against forward H1/H5/H20 returns for the seven specified global/MOEX series; HAC, block bootstrap and Holm adjustment.
- **H6:** incremental BTC/ETH lags 1-3 over own-market/VIX/US10Y baseline, H1/H5, four chronological OOS blocks, train-only scaling, target-end-date purge, HAC, bootstrap and Holm.

First user run stopped in H4 report assembly with `AttributeError: 'DataFrame' object has no attribute 'exposure'`. Root cause: vectorized daily aggregation retained `n_kept` but did not materialize `exposure`, while fold reporting still referenced `z.exposure`. Fixed by defining vectorized exposure as `n_kept / 10` immediately after aggregation and using `1 - exposure` for the residual SBMM sleeve. Added `test_exposure_matches_vectorized_h4_kept_names`.

Fix commits:
- Runner: `2ad33824574479abd59f29080421d5f7d0f52a8b`
- Regression test: `2120c9627f5ae4ab92410b9bb547fed9292e6662`

Status: source-level fix committed and inspected. The user's first run is **BLOCKED**, not a research result. Agent has not run the local full test suite or the local Parquet/SQLite research pass. Do not claim runtime verification. Next action: user pulls latest main, reruns the unit tests and combined runner, then shares the new report/error. Do not redesign or rerun yesterday's rejected hypotheses.

Commands:
```powershell
python -m unittest scripts.portfolio.test_three_hypotheses -v
if ($LASTEXITCODE -eq 0) { python scripts/portfolio/run_three_hypotheses.py }
```


## Active operational object

One-click RS 240/60 + Ridge Target B/H20 signal generator:

- Launcher: `scripts/tools/01_rs_ru_stocks/run.py`
- Orchestrator: `scripts/tools/01_rs_ru_stocks/orchestrator.py`
- Signal construction: `scripts/tools/01_rs_ru_stocks/signals.py`
- Health monitor: `scripts/tools/01_rs_ru_stocks/degradation.py`
- Tests: `scripts/tools/01_rs_ru_stocks/tests/test_core.py`
- Human report: `docs/tools/rs_ru_stocks/latest.md`
- Tool documentation: `docs/tools/rs_ru_stocks/README.md`

The tool reads the current PIT panel and adjusted SQLite database, verifies date alignment, rebuilds the approved features and Target B/H20 labels, fits StandardScaler + Ridge(alpha=1000) using only labels matured before the signal date, and emits separate RS and Ridge TOP10 lists.

## Health-monitor correction

Commit `38ec436f83547d3852fed666cf7173e3967becbc` separated historical OOS evidence freshness from current signal health:
- OOS evidence older than 365 days is `STALE`, not a current-model failure.
- Stale or unavailable historical evidence does not by itself degrade a freshly refitted Ridge signal.
- Recent paired OOS underperformance in both 63- and 126-date windows can still degrade Ridge.
- Current-data, coverage, training-size and score-dispersion checks remain active.

Memory update commit before consolidation: `16fb994f1d5c5954844cb0577d3d56f6f90652dc`. Current branch head at consolidation start: `3e3be167effaa6c6b2c53681854909460a8f0f21`.

## Last published signal report

The latest committed report is for signal date **2026-12-05**:
- Overall status: HEALTHY.
- RS 240/60: HEALTHY.
- Ridge Target B/H20: HEALTHY.
- Historical OOS monitor: STALE (last OOS observation 2024-10-10, 786 calendar days old).
- Ridge training rows: 150,121; latest matured label: 2026-12-04.
- Current Ridge version: `ridge-b-h20-6519ecc426bd`.

The committed report shows the expected separation of current-signal health and stale historical OOS evidence. After the latest monitor correction, rerun the tool from the latest main to confirm the current local result. The Research Agent has inspected the report and committed code but has not independently run the local tests or full data pipeline.

## Frozen research status

- Supported selector candidate: Target B + Ridge H20 versus frozen RS 240/60.
- Direct Ridge portfolio test: user-run report reviewed; not a live strategy.
- Closed: DM-002, RV60 sizing as capital-efficiency improvement, Level 2 Breadth × Dispersion, panel-direction ML, Trend × Volatility Gate.
- No new research hypothesis has been approved after the Ridge portfolio test.
- Do not reopen closed branches through parameter tuning or proxy substitution.

## Approved next research program

On 2026-12-06 the user approved the following sequential priority:

1. **First:** quantitative macroeconomic model and multi-asset ensemble of trading opportunities. The objective is a framework that can assess several markets/instruments, not an IMOEX-only forecast. Intermarket dependencies are one possible mechanism among several, alongside trend, carry, volatility premia, structural dislocations, event response, seasonality and other economically motivated model families. The operational goal is a generated report of opportunities across instruments; do not prematurely freeze it as a binary signal format.
2. **Second:** a dedicated study of dynamic speculative constructions, only after the first program, not in parallel. Some speculative mechanisms may be tested as candidate hypotheses within the first program if they fit its common evaluation framework.
3. **Third / last:** broad global quantitative universe expansion. The first program may select a limited viable instrument set as research input, but broad universe construction remains deferred.

This is a priority decision, not an approved detailed design, dataset specification, instrument list or implementation task. Do not start parallel programs.

## Global macro program documentation

The program's durable project documentation is located at `docs/research/global_macro_trading/`:
- `README.md` — index and current status.
- `PROCESS.md` — agreed 14-stage process and methodological controls.
- `JOURNAL.md` — program-specific decision and experiment chronology.
- `WORKFLOW.md` — Mermaid workflow and gates.
- `ARCHITECTURE.md` — conceptual architecture and open technical decisions.

Keep these project documents in `docs/research/global_macro_trading/`. Keep compact agent memory in this directory; do not duplicate the full process or journal here.

## Approved research-cycle and documentation frame (2026-12-07)

The user approved the 14-stage cycle and documentation responsibilities recorded in `CONTEXT.md`. This is a design agreement, not authorization to begin implementation.

The research cycle is:
1. Data acquisition and currentness by market calendar/publication schedule.
2. Data quality and instrument-specific validation.
3. Reproducible dataset processing with raw-data lineage.
4. EDA.
5. Economic hypothesis, model, feature, target and horizon formation.
6. Statistical checks, robustness, multiple-testing and temporal stability.
7. Explicit trading logic, risk, invalidation and no-trade rules.
8. Portfolio backtest with capital, leverage, margin, collateral, costs, liquidity and cross-position effects.
9. Independent backtest audit.
10. Evidence-based adjustment only.
11. Full retest.
12. Adversarial falsification / kill gate.
13. Record the residual robust result, conditions, limitations and confidence.
14. Build the reproducible agent tool.

Cross-cutting requirements: point-in-time information availability (including macro publication/revision timing and futures contract/roll metadata); untouched holdout or explicit disclosure that independent validation is unavailable after adaptive reuse; versioned datasets/models/rules/configurations; raw/processed large data and machine outputs outside Git, with code, schemas, metadata, checksums and compact evidence in Git.

Permanent documentation roles:
- Research journal: chronological decisions and outcomes.
- Intermediate artifacts: durable experiment specs and evidence.
- Agent context: compact operating memory/current state.
- Architecture: components, data contracts, calculations, interfaces and reproducibility.
- Workflow: stages, gates, transitions and closure rules.

Temporary diagnostics and one-off working outputs may be removed after key findings are transferred, but canonical experiment specifications and final evidence must remain available.

## Next action

MOEX session diagnostics script is committed at `scripts/global_macro_research/downloads/moex_sessions.py`; after the user's local test and report run, review `docs/research/global_macro_trading/reports/moex_session_diagnostics.md`. The script is read-only and intentionally leaves 2025-11-01 identity unresolved pending source/session evidence.


The first-stage universe and source policy were approved on 2026-12-07. Brent, Gold and Copper are included as Yahoo vendor futures series (BZ=F, GC=F, HG=F), downloaded as-is for a later quarterly-seam audit. The initial historical candle downloader is implemented at `scripts/global_macro_research/downloads/`. Crypto history was switched from Bybit Spot to Yahoo BTC-USD/ETH-USD; the existing crypto SQL IDs are retained and their candle rows are fully replaced when the dedicated crypto download is run.

Approved first-stage series:
- MOEX ISS candles: CNYRUB_TOM, IMOEX, RGBI.
- Separate MOEX volume-proxy series: CNYRUBF and IMOEXF. Never splice their prices into spot/index series.
- Yahoo Finance crypto history: BTC-USD and ETH-USD, stored under the stable SQL IDs BTCUSDT_SPOT and ETHUSDT_SPOT. On `--source crypto`, the loader replaces the old Bybit candles in those SQL series after the full Yahoo response has been fetched.
- Yahoo Finance via yfinance: cash indices ^GSPC (S&P 500) and ^NDX (Nasdaq-100).
- Context markers via Yahoo: ^TNX, ^FVX, ^IRX, DX-Y.NYB, ^VIX.
- Brent, Gold and Copper are represented by Yahoo vendor futures series BZ=F, GC=F and HG=F. They are not spot prices and must remain explicitly typed as futures vendor series.

Base timeframe is daily OHLC candles. MOEX uses ISS candles endpoints, not the /history trade-results namespace. The two spot/index series CNYRUB_TOM and IMOEX store volume and turnover as SQL NULL. Futures proxies are separate series. Yahoo current-session forcing belongs to a future updater and is not part of this initial history downloader.

SQLite is isolated at `data/gm_dataset/global_macro.sqlite`; the existing Russian-equity dataset is untouched. Coverage output is `data/gm_dataset/coverage_report.json`. The loader records per-instrument runs/errors and upserts by instrument/timeframe/timestamp. Current-day-or-later candles are flagged as potentially partial.

**Next action:** user runs the loader locally, then shares/reviews the coverage report and any source errors. Fix access, symbol, or coverage issues before starting EDA. The Research Agent has not run the downloader against live sources or executed its local unit tests; do not imply otherwise.

The user expects a credible first working research cycle in approximately 4–6 weeks. This is a target, not a promise of profitability or a complete production platform.


## 2026-12-07 — Commodity futures added to initial download pool

The user clarified that the downloader has not been run and approved adding the three commodity futures series as supplied by Yahoo: BZ=F, GC=F and HG=F. The downloader and project documentation now include them as separate futures_vendor_series. Do not adjust quarterly seams during ingestion. The later data audit must inspect roll-quarter discontinuities and decide whether any individual correction is justified. No live download or local test execution has been performed by the Research Agent.


## Crypto history source change (2026-12-07)

The user approved simplifying BTC/ETH historical ingestion to Yahoo Finance only. `BTC-USD` and `ETH-USD` are loaded under the existing SQL instrument IDs `BTCUSDT_SPOT` and `ETHUSDT_SPOT` to preserve references. Running `python scripts/global_macro_research/downloads/run.py --source crypto` fetches the complete Yahoo series first, then replaces all existing daily candle rows for each crypto instrument, avoiding mixed Bybit/Yahoo history. Expected Yahoo start dates are approximately 2014-09-17 for BTC and 2017-11-09 for ETH; actual coverage must be confirmed from the user's local run. The Research Agent has not run the downloader or tests.


## Global macro data audit — implemented, awaiting local execution (2026-12-08)

- Read-only auditor: scripts/global_macro_research/downloads/audit.py.
- Tests: scripts/global_macro_research/downloads/tests/test_audit.py.
- Run after pull: python scripts/global_macro_research/downloads/audit.py.
- Test command: python -m unittest discover -s scripts/global_macro_research/downloads/tests -v.
- Local outputs (not Git): data/gm_dataset/audit_report.md and data/gm_dataset/audit_report.json.
- The auditor does not modify SQLite. It checks schema/universe/metadata/duplicate keys/timeframes, latest download-run statuses, coverage, timestamps, OHLCV anomalies, robust close-return outlier candidates (MAD screen), partial rows, weekend bars and candidate missing weekdays.
- User-approved timing assumptions: different daily close times are an accepted first-cycle simplification. Use fully completed daily candles on a date-based decision grid despite actual close-time mismatch, to preserve free historical depth. This is not a claim of exact availability and is not an audit blocker. Preserve raw timestamps and disclose the assumption; quantify timing-lag impact later with a separate correction/sensitivity analysis. Preserve crypto weekend bars; do not synthesize closed-market candles or zero returns. Do not impose an intraday feed or exact availability cutoff as a prerequisite for the first cycle.
- Important limitation: Yahoo daily timestamps are stored after UTC conversion without a dedicated original exchange-timezone/session-close field. MOEX begin/end are retained as returned. Daily OHLC cannot reconstruct exact intraday synchronization.
- Weekday gaps are review candidates, not confirmed missing sessions, because official holiday/special-session calendars are not yet integrated.
- User ran the first audit locally and pushed the detailed first-pass report to `docs/research/global_macro_trading/reports/audit_details.md`; the Research Agent reviewed it. This is user-run evidence, not agent runtime verification. A deeper source-payload diagnostic is now being prepared; do not mark the audit phase complete until that report is reviewed.


## Focused global macro data diagnostics (2026-12-08)

The initial second-pass diagnostic implementation was superseded. The current read-only diagnostic writes the human-readable report to `docs/research/global_macro_trading/reports/data_quality_diagnostics.md`; machine data and SQLite remain under `data/`.

It now groups OHLC-bound violations by exact constraint with full source_payload/candle_end; lists all commodity-futures NULL OHLC rows; groups DXY NULL payload signatures and all non-Sunday exceptions; reports compressed weekday-gap candidates; lists all MOEX weekend rows with source payload; and includes US13W non-positive observations, partial rows and corrected BTC/ETH weekend date-presence coverage. Treasury yield indices are explicitly treated as levels: use absolute changes in percentage points/basis points rather than percentage returns. Negative yield levels are not automatically classified as invalid.

The script opens SQLite read-only and never repairs or changes source candles. Unit tests were added but have not been executed by the Research Agent. User runs the unit-test suite, then `python scripts/global_macro_research/downloads/diagnose.py`. The generated report is pushed under docs/research/global_macro_trading/reports/ for agent review.

Do not mark the audit phase complete until the resulting concrete rows are classified.


## Audit MAD-screen edge-case fix (2026-12-08)

User's test run found one failure in the robust close-return outlier test. Root cause: a synthetic alternating +/-0.1% return series plus one +20% jump yields an exactly zero MAD because the median lands on one of two repeated modes. The old implementation returned no candidates whenever MAD was zero.

Fixed `close_return_outliers` in `scripts/global_macro_research/downloads/audit.py`: use IQR-based robust scale as fallback when MAD is degenerate; if IQR is also degenerate, return no candidates. Candidate records now include `scale_method`. Updated tests assert detection via IQR_FALLBACK and no false candidates on a constant-return series. Commits: audit `5e96837066e9a3db7bc9545316528b7e32196086`; tests `89cc4c2af1ec0ba3fb7f00c964f9c09f3cb3f922`.

User must pull and rerun tests. Agent has not run the suite in the user's environment; do not claim success.


## User-approved daily-bar and execution assumptions (2026-12-08)

Do not block the first global-macro research cycle on exact synchronization of daily closes. The user consciously accepts date-based use of fully completed daily candles as an approximation to preserve free historical depth, despite different close times across MOEX, US cash indices and crypto. This is an explicit modeling assumption, not a claim that source timestamps prove exact point-in-time availability. Preserve raw timestamps and disclose the approximation. Later, quantify its effect with a documented availability-lag/cutoff correction or sensitivity analysis; do not demand intraday data now.

Execution costs must also be modeled honestly. If historical slippage/execution statistics are missing or insufficient, construct a transparent model with plausible scenarios and sensitivity analysis, separating fees, spread, slippage, market impact and fill failures where possible. Do not present an arbitrary fixed bps value as empirically measured.

Multiple-testing correction and slippage correction are separate controls: the former adjusts statistical inference for a family of tests; the latter adjusts economic/portfolio results for execution friction. Both belong in the research process, at their relevant stages.

Current audit remains the active gate. Finish classifying concrete source anomalies first; do not jump to processing or EDA until the audit is closed. User runs local scripts; agent must not claim tests or DB diagnostics were run unless actual output is observed.


## Audit correction and detailed diagnostics implementation (2026-12-08)

The user explicitly accepts the first-cycle daily-bar timing approximation to preserve historical depth: use fully completed daily candles on a date-based decision grid despite different actual close times/availability across MOEX, US cash indices and crypto. This is a deliberate simplification, not a claim that timestamps prove exact point-in-time availability and not an audit blocker. Preserve source timestamps and disclose the approximation. Quantify its impact later with a documented timing-lag/cutoff correction or sensitivity analysis. Do not demand intraday data now.

Execution/slippage: if historical execution data are unavailable or inadequate, build a transparent scenario-based model ourselves. Where possible separate fees, spread, slippage, market impact and partial/failed fills. Use plausible scenarios and sensitivity analysis, not an arbitrary single bps figure presented as observed fact. Multiple-testing correction (statistical false-discovery control) and execution-cost/slippage modeling (economic implementation friction) are separate required controls.

The prior focused report at `data/gm_dataset/audit_details.md` is superseded by the new report path:
`docs/research/global_macro_trading/reports/data_quality_diagnostics.md`.

Expanded read-only diagnostic:
- Code: `scripts/global_macro_research/downloads/diagnose.py`.
- Tests: `scripts/global_macro_research/downloads/tests/test_diagnose.py`.
- Default report: `docs/research/global_macro_trading/reports/data_quality_diagnostics.md`.
- It groups every OHLC-bound violation by constraint and includes full source_payload/candle_end; lists every commodity-futures NULL OHLC row; groups DXY NULL payload signatures and lists all non-Sunday exceptions; reports compressed absent weekday ranges for commodity futures and DXY as unconfirmed candidates; lists all MOEX weekend observations with source payload; includes US13W non-positive observations and partial MOEX proxy rows with payload; and retains corrected crypto weekend coverage.
- SQLite is opened read-only and raw data are not changed.
- Human-readable material belongs under `docs/research/global_macro_trading/`; machine-readable datasets/outputs and SQLite belong under `data/`.

Latest implementation commits:
- Agent CONTEXT accepted assumptions: `c8082c8662a33f34aff5827bb88f013bdc176de2`.
- Agent CURRENT_STATE accepted assumptions: `d1874e023c215a52173a794e0cb4dfc1f24aab06`.
- Expanded diagnostics: `9d186e23585f1c9ec5d10201c7c37b19f6692d12`; locale-independent weekday grouping follow-up: `bd7fdbe45ebdeb5d8b256c2dc870ac9d57011ba0`.
- Diagnostic tests: `7bb2e7bdd2a346986d32ab8bc74537382a9e8344`.
- Download README: `7601cdd2c34158749e28a14dbbcd62f4a8533901`.
- Research journal: `27d421e5215135e4889423b3c6212c71029286de`.

The agent has inspected the implementation but has NOT executed the unit tests or the user's local SQLite diagnostic. User must pull, run tests and diagnostic, then push the generated Markdown report. Do not claim runtime verification or close the audit before inspecting that report.


Documentation alignment commits:
- Process (daily-bar approximation and execution-cost scenarios): `df730dfb840ed07734f6703e392172c23e65a22c`.
- Architecture: `1eb9b758a6c43a80a5b69c66092d1b35c4c34f1a`.
- Program README: `b1db4a11aed64c343070a3cf20260b9e69c5d26a`.
- Current-state stale-path correction: `b300fa123e638f0287b6382086c3bccd139a6aa2`.


## Detailed audit report review and follow-up (2026-12-08)

Reviewed pushed report `docs/research/global_macro_trading/reports/data_quality_diagnostics.md` (generated 2026-12-07). Preliminary classification:
- BTC/ETH weekend date presence: 100% across eligible Mondays for all three target markets; this is date-presence only.
- DXY: 1,927 identical all-null Sunday placeholders plus 48 non-Sunday NULL dates (mostly holiday/closure-like dates, including 2001-09-11 to 2001-09-13). Exclude NULL rows; never forward-fill.
- Commodity NULL OHLC: Brent 58, Gold 83, Copper 79. All-null payloads and zero volume. Brent has a consecutive weekday NULL run 2009-04-15 through 2009-04-30 (12 weekdays); treat as source gap, not holiday or fill candidate without confirmation.
- MOEX OHLC-bound violations: IMOEX 14, mostly tiny precision differences, but 3 >1 point and one 0.28; RGBI 50, mostly <=0.10 but 3 >1. Raw values stay unchanged. Do not rely on these rows for OHLC-range features without quality masking/tolerance; close-only use requires separate validation.
- Yahoo continuous futures OHLC violations: Brent 69, Gold 441, Copper 300, concentrated in older data. Range-based features should not use these raw OHLC fields until source/roll anomalies are resolved. Close-only use remains subject to continuity and roll checks.
- MOEX weekend rows are not inherently erroneous. Official MOEX sources document special weekend/holiday sessions and weekend stock trading from 2025-03-01; IMOEX2 is used for weekend index calculation from 2025-06-28, while official IMOEX close remains the 18:50 value. Preserve rows but do not merge weekend ticker semantics blindly.
- Current-date MOEX futures-proxy rows are flagged partial by downloader rule `candle_date >= date.today()`; conservatively exclude them from completed-bar analysis until the next-day refresh.
- US13W has nine non-positive observations in March 2020; 2020-03-25 High=3.39 is a conspicuous anomaly candidate. Do not infer the full series is invalid.

Important: the first detail report did not expand NULL OHLC records for US10Y, US5Y, US13W and VIX (first-pass counts: 31, 31, 31 and 331). Follow-up implementation now includes these in the diagnostic and inventory:
- `scripts/global_macro_research/downloads/diagnose.py` commit `e5ea38a90f750fe439705fb720726482def667d8`.
- Tests commit `e1dbd209cf379e032b85c6d0dc9f96543024fe93`.
- README commit `3e311bb747893936685180d1820ac42bd59be4b0`.

Next action: user pulls, runs full unit tests and regenerates `docs/research/global_macro_trading/reports/data_quality_diagnostics.md`, then pushes it. Do not close the audit until the expanded US yields/VIX NULL rows are reviewed. No unit test or local SQLite run has been executed by the Research Agent.


Agent context interpretation rules were also consolidated in `llm_memory/research_agent/CONTEXT.md`, commit `da0a12c163fe59c4c0ecf744dadce3bd7806a4a8`. Current report review remains preliminary until the expanded diagnostic output is pushed.


## Latest audit review (2026-12-08)

Refreshed detailed report reviewed from main: `docs/research/global_macro_trading/reports/data_quality_diagnostics.md`, SHA `d833de9347f17779bd6c95f228342f083d030408`, generated 2026-12-07 21:47 UTC.

- NULL-row expansion now complete: US10Y/US5Y/US13W each 31, VIX 331; rows are all-null/zero-volume placeholders and predominantly U.S. market holidays/closures. DXY: 1,927 Sunday placeholders + 48 non-Sunday NULL rows, overwhelmingly U.S. holidays/closures. Exclude NULL rows, never forward-fill.
- BTC/ETH weekend date-presence coverage 100% across eligible Mondays for SP500/Nasdaq/IMOEX; date-presence only, accepted daily-bar timing approximation unchanged.
- MOEX weekend data must be session-aware. 2026 IMOEX weekend observations from 2026-09-26 align with MOEX published schedule; MOEX states weekend index values belong to the first following working trading day. Before 2026-09-26, weekend/extra-session index calculations used IMOEX2 while official IMOEX close was the main session. 2025-11-01 row under current IMOEX SQL ID requires verification; do not silently merge IMOEX and IMOEX2.
- IMOEX: 14 OHLC violations in 2003, only 2 affect Close. RGBI: 50 OHLC violations in 2008-2010, all affect Close.
- Brent/Gold/Copper Yahoo continuous futures: 69/441/300 OHLC violations; most involve Close itself (Brent 69, Gold 430, Copper 275). Quarantine flagged dates from price features; validate against independent source/contract data before admitting the series. Brent also has 12 consecutive missing weekdays 2009-04-15..30.
- US13W: 9 non-positive/anomalous observations in March 2020; 2020-03-25 High=3.39 is conspicuous. Mask pending source verification or alternate source.
- Current-date MOEX proxy rows remain partial until next-day refresh.
- Provisional suitability and outstanding blockers are documented in program JOURNAL.md.

Audit is not closed yet. Outstanding: commodity continuous-futures validation, IMOEX/IMOEX2 session identity, explicit quality masks for RGBI and US13W, and exchange calendar tagging. Do not proceed to processing/EDA until these are resolved or explicitly accepted as exclusions.


## 2026-12-08 — End-of-day checkpoint: commodity policy approved

User approved processing-only treatment for Yahoo commodity continuous futures. No code or local SQLite changes have been made yet; this checkpoint records decisions only.

- Brent: retain full history; mask all 69 OHLC-bound violation dates to NaN for price fields. Exclude all-null/zero-volume rows. Do not fill the 12-weekday source gap 2009-04-15..30.
- Gold: model panel starts 2012-01-01; discard earlier history from the processed panel, retain raw history unchanged. Do not substitute GLDRUB_TOM or silver.
- Copper: model panel starts 2012-01-01; mask 2019-05-17 price fields. Empty rows remain missing; no forward-fill.
- All transformations belong in a reproducible processing layer with explicit quality flags/reasons and raw-to-processed lineage. A masked close invalidates dependent close-to-close returns; never bridge over it and call the result a one-day return.

Next sprint is explicitly ordered: finish audit decisions first, then build the processed daily dataset from the existing SQLite, then validate processing invariants and coverage. EDA remains out of scope until processing is accepted. See llm_memory/research_agent/SPRINT_PLAN.md.


## 2026-12-09 — Commodity audit in progress

Exact commodity anomaly dates were extracted from the pushed report:
- Brent: 69 unique OHLC-invalid dates; only 2015-07-17 is post-2012.
- Gold: 441 unique OHLC-invalid dates, all pre-2012.
- Copper: 300 unique OHLC-invalid dates; only 2019-05-17 is post-2012.
- All-null/zero-volume placeholders: Brent 58, Gold 83, Copper 79. Post-2012 counts in the report: 23, 6 and 6 respectively. Brent's 12-weekday gap 2009-04-15..30 is confirmed in the NULL table.
- These counts are consistent with the previously approved commodity treatment; do not reopen those decisions.

The current detailed report lacked the close-return discontinuity evidence needed to review Yahoo continuous-futures large moves. Added read-only 8-threshold robust discontinuity diagnostics to diagnose.py; adjacent pairs touching NULL or OHLC-invalid candles are skipped, so the diagnostic cannot bridge masked closes. These flags are not contract-roll labels because the source data do not provide underlying contract identity.

Relevant commits: diagnostic cf4023eb070732fd7b04544af073cc884bbb4c00, tests 12766219af3feebb66c3989cfcdb3c6930550fb7, README 85b51bc6beca001e3b2a1199943406e2ca924d1f, section numbering fix 0534f0b40aef241f7d822ec1e9a0da2b0314fc22.

**Next:** user pulls, runs tests, regenerates and pushes docs/research/global_macro_trading/reports/data_quality_diagnostics.md. Agent reviews discontinuity candidates and roll/continuity caveats. No local test/runtime result is claimed. After commodity audit, continue with MOEX session identity, then RGBI/IMOEX/US13W masks and calendars. Processing and EDA remain gated.


## MOEX session report reviewed (2026-12-09)

The pushed report leaves 2025-11-01 IMOEX identity unresolved because the source payload has no symbol/secid/session fields. Weekend IMOEX events from 2026-09-26 through 2026-11-22 map to observed following weekdays; 2026-12-05/06 do not because the database has no later weekday IMOEX row. Official MOEX reports the 2026-12-07 main-session IMOEX close as 2247.59, while the report inventory ends 2026-12-06. Thus the raw dataset has a trailing coverage gap. The diagnostic gap function originally omitted all trailing gaps by stopping at the last stored observation; fix it to check through an explicit coverage-end date. Stored CNYRUBF/IMOEXF `is_partial` flags are ingestion-time flags and may be stale; do not treat them as current truth without checking session timestamps/refresh. No tests are claimed as passed; no CI run was found for the report commit. Audit remains open; processing/EDA remain blocked.


## MOEX diagnostic correction committed (2026-12-09)

Fixed trailing weekday-gap detection: `weekday_gap_ranges` now accepts an explicit coverage end and includes dates after the last stored candle. Default cutoff is yesterday; CLI supports `--coverage-end YYYY-MM-DD`. Report wording now clarifies that stored `is_partial` is ingestion-time metadata that can become stale, and non-IMOEX weekend labels require instrument-specific verification. Commits: script `12dd06c2e72dd5ed27505a8fd14525d6149ea1a6`; tests `354bf988af1cea16b7599ca545c16aab9f874123`; README `5d06a5f99e44202d96459374d8baa0c42e6dcbf4`. Next: user runs tests and regenerates report with `--coverage-end 2026-12-08`; no downloader, no new data download. Tests/CI not yet verified. Audit remains open.


## 2025-11-01 MOEX identity resolved (2026-12-09)

The earlier `IDENTITY_UNRESOLVED_QUARANTINE` was wrong. MOEX officially designated 2025-11-01 a working Saturday with normal trading on all markets (`https://www.moex.com/n94472`; reminder `https://www.moex.com/n94881`). The raw IMOEX close 2532.66 exactly matches the Bank of Russia daily table for 2025-11-01 (`https://cbr.ru/collection/collection/file/59579/bbs2512e.pdf#page=97`). This is the regular official IMOEX main-session observation, not IMOEX2 or a date-label artifact. All five MOEX instruments' 2025-11-01 rows should be treated as normal working-session observations, not additional weekend sessions. The session diagnostic and tests are updated to `OFFICIAL_WORKING_SATURDAY_REGULAR_SESSION`; tests still need user execution.

User approved a common historical processed-panel upper cutoff of 2026-12-01 inclusive. Do not truncate or modify raw SQLite. Preserve each instrument's own calendar and missingness; do not synthesize rows. Current-data freshness checks and incremental downloads belong to the later production-tool stage.


## Macro processing handoff (2026-12-09)

The first macro processing pass is now implemented in scripts/global_macro_research/process_dataset.py, with tests in scripts/global_macro_research/tests/test_process_dataset.py.

The old exhaustive audit checklist is superseded for the first cycle by a conservative disposition policy: known OHLC anomalies are masked, approved commodity cutoffs are applied, empty/partial rows are excluded, BTC/ETH weekends are retained, and all MOEX weekend labels other than the confirmed 2025-11-01 working session are excluded from ordinary daily-close features. The historical sample cutoff is 2026-12-01 inclusive. Unknown calendar gaps remain natural missingness; no synthetic observations or forward-fill.

Agent has not run local tests or processing. Next: user runs the two test suites and processor, pushes processed_dataset_report.md; agent reviews the summary and then opens EDA.


## Temporal leakage status (2026-12-09)

The first processed report exposed a concrete future-data leak surface: post-cutoff rows remained in the processed DB and their raw payloads retained actual prices despite null feature columns. Fixed in processor v2: rows after 2026-12-01 are excluded at SQL extraction; only source-payload SHA-256 is copied, never raw payload. Regression test added. User must rerun tests and processor.

Do not claim the dataset is fully point-in-time safe yet. Current output is per-instrument cleaned history, not a cross-asset decision panel or feature/label matrix. Yahoo candle timestamps are session labels, not guaranteed availability timestamps. The agreed date-based approximation is retained for first-cycle daily research. Before predictive work, define decision time after included daily bars are complete, ensure target periods begin strictly after that decision, and map BTC weekend candles only when fully completed. Yahoo vendor continuous commodity futures have unverified roll construction and remain unsuitable as PIT-validated predictive inputs.


## Point-in-time decision panel implementation (2026-12-09)

Implemented in main:
- `scripts/global_macro_research/process_dataset.py` v3 now stores the exact start date of every close-return/yield-change interval and a continuity segment. Partial bars, empty placeholders, and masked observations break continuity; known non-trading weekend rows do not.
- `scripts/global_macro_research/build_decision_panel.py` creates a separate calendar/decision database at `data/gm_dataset/global_macro_decision_panel.sqlite`.
- Decision timestamp is 00:05 UTC on date D. Features use only usable observations with observation_date < D. This uses the approved first-cycle approximation that all D-1 daily bars are complete by then; it is not exact historical publication-time proof.
- Calendar states include OBSERVED, MASKED, CLOSED_WEEKEND, SPECIAL_SESSION_EXCLUDED, EXCLUDED_QUALITY, EXCLUDED_POLICY and NO_OBSERVATION_UNRESOLVED. Weekday absences are not silently labelled holidays.
- Feature table stores as-of source date, age, exact return interval, close, return and yield change. Stale features remain explicitly age-tagged.
- Forward targets are stored in a separate table. Anchor = first usable close on/after D; H-observation target ends H additional usable observations later. A target crossing a masked/quality continuity break is rejected. This deliberately does not use the return into the first post-decision close.
- Correlations may only compare returns with identical start/end observation dates. Same decision date does not imply synchronized intervals. Full-sample correlations are descriptive only; predictive feature selection needs chronological splits and an untouched holdout.
- Yahoo continuous futures remain unvalidated for point-in-time roll integrity. No execution, fill, slippage or market-impact model is implied.

Next: pull main; run both research test suites; run processor v4; then build decision panel; push the two Markdown reports only. Agent has not run local tests or either script. Do not start EDA until the generated panel report is reviewed for structural correctness and the user confirms the run completed.


Implementation detail added during review: excluded MOEX weekend-labelled observations are treated as potential extra sessions and break ordinary daily-close return continuity. Ordinary non-crypto weekend closures do not break continuity; all-null weekend placeholders are classified as closures before generic empty-placeholder logic. In the decision panel, Brent/Gold/Copper features carry `pit_eligibility=UNVALIDATED_VENDOR_ROLL`; their forward predictive targets are suppressed until continuous-contract roll construction is validated.

Target horizons are explicitly counted as additional usable observations, not certified exchange sessions. Exact start/end dates and calendar-day span are stored so unresolved market-calendar gaps are visible rather than silently converted into session counts.

CNYRUBF/IMOEXF are explicitly `VOLUME_PROXY_ONLY`: processor v4 does not derive close-price returns for them; the decision panel exposes volume/turnover only and suppresses forward price targets. They remain separate from CNYRUB_TOM/IMOEX.


## Decision-panel review and next handoff (2026-12-09)

The user reran the decision-panel build after the forward-target alignment correction and pushed the report. Reviewed:
- Report: `docs/research/global_macro_trading/reports/decision_panel_report.md`, generated `2026-12-08T21:02:46.535729+00:00`.
- Decision dates: 13,484; instruments: 17; calendar rows: 155,571; feature rows: 229,228; forward-target rows: 687,684; valid targets: 356,226; unresolved calendar dates: 3,211.
- Decision timestamp is 00:05 UTC on D. Features use observations strictly before D; the D-1 completed-bar assumption is the approved first-cycle date-based approximation.
- Target alignment is corrected: anchor = last usable close strictly before D; horizon H ends at the H-th usable close on/after D. H=1 therefore includes the first post-decision close-to-close move. Regression test covers the +10% first post-decision BTC move and a masked continuity break.
- Target statuses include 22,942 CONTINUITY_BREAK, 539 NO_FUTURE_HORIZON, 160,881 NO_PRIOR_ANCHOR, 356,226 OK, 66,192 PIT_UNVALIDATED_VENDOR_ROLL and 80,904 VOLUME_PROXY_NO_PRICE_TARGET. NO_PRIOR_ANCHOR is expected for decision dates before an instrument's first usable close; do not treat it as a failure without checking the instrument's history.
- Calendar states preserve unresolved weekdays rather than silently treating them as holidays. Crypto weekend observations are available to features; traditional markets remain as-of their latest prior close with age.
- CNYRUBF/IMOEXF remain volume-only. Yahoo continuous commodity futures remain ineligible for PIT-validated predictive targets. Daily timestamps remain an approximation, not proof of historical publication time. No execution-cost/fill model is included.

**Remaining focused blocker before EDA:** Monday crypto features currently expose the latest completed daily return (e.g. Saturday-to-Sunday), but do not expose a distinct cumulative return from the last ordinary trading-day close (Friday) to the latest fully completed weekend crypto close. This can hide the accumulated weekend move when comparing crypto with traditional markets. Add a separate, explicitly interval-labelled feature; preserve exact start/end dates and do not overwrite the ordinary one-day return. Add a regression test for Monday decision-time availability and interval calculation, regenerate the panel/report, then review. This is a narrow panel enhancement, not a reopening of the full calendar audit.

EDA is not yet approved. Once the Monday cumulative crypto feature is implemented and its report reviewed, record panel acceptance and start EDA. Agent has not run local tests or the user's local database pipeline; do not claim otherwise.


## H4/H5/H6 second-run blocker and schema correction (2026-12-09)

The next user run stopped in H5/H6 with `sqlite3.DatabaseError: no such table: observations`. This was a second runner/schema mismatch: the runner connects to `global_macro_decision_panel.sqlite`, whose intentional schema contains `decision_points`, `features`, and `forward_targets`; the raw `observations` table exists only in `global_macro_processed.sqlite`. The runner incorrectly queried the latter schema through the former connection.

Corrected `obs_lags` to source strictly-prior feature values from the decision panel's `features` table (`feature_return` / `feature_yield_change_bps`) and reconstruct continuity from the exact `feature_change_start_date` versus the immediately preceding `source_observation_date`. This preserves PIT as-of timing, stale-age checks, exact matched intervals for VIX/US10Y, and continuity breaks without reading the raw processed DB.

Commits:
- Runner schema correction: `f8ad7d44b31d43e77bbac6ee4ce11c30eae17b07`
- Decision-panel schema regression test: `bedb9668baba1c71a97eac0bf2baa154442752a3`
- Additional continuity-break coverage: `8721f22e2d67647aab952e3b5e00f21e9d8e8a91`

No local tests or full run have been executed by the agent. Both user runs are invalid and provide no empirical H4/H5/H6 evidence. Next action: pull main, run the focused unittest, then rerun the combined runner. Inspect the next result before any interpretation.


## Third H4/H5/H6 debugging checkpoint: regression fixture defect (2026-12-09)

The user ran the focused tests after the decision-panel schema fix. Four tests passed; test_lags_strictly_prior_and_segment_safe failed because the test expected a .04 lag at its fifth date, but its fixture did not actually insert the intended .04 feature row. An earlier attempted fixture extension also reused source_observation_date=2020-01-04 for two different feature records, creating an ambiguous duplicate date.

Corrected the fixture to use unique observation dates: a valid .03 change through 2020-01-04, a continuity-breaking observation at 2020-01-05 with null change, and a valid .04 change from 2020-01-05 to 2020-01-06. The final decision date is 2020-01-08, so the latest source observation is strictly prior. Expanded the assertion to three lags: lag 1 must be .04, lag 2 is null, and lag 3 must also be null because it would cross the continuity break to .03.

Commits: fixture correction c10b097b621d25dea612bcc9204b41d470952d29; explicit cross-break lag assertion 19d12ff9a253d1fbc6f919c7e34678a57b40be2f.

This is a test-fixture correction, not evidence that the full macro lag implementation has passed on the user's actual database. Agent has not run local tests. Next: pull main and rerun the focused unittest; only then proceed to the full runner.


## Monday crypto weekend feature implemented (2026-12-10)

The previously identified final panel blocker has been implemented in `scripts/global_macro_research/build_decision_panel.py`.

- Added separate feature columns: `crypto_weekend_return`, `crypto_weekend_start_date`, `crypto_weekend_end_date`, `crypto_weekend_interval_days`, `crypto_weekend_status`.
- On Monday decisions only, calculate Friday-close to Sunday-close return for BTC/ETH.
- Require usable Friday, Saturday and Sunday observations and one unchanged continuity segment. If any daily candle is absent/masked or the segment breaks, the feature remains null with an explicit status.
- Uses only observations dated strictly before Monday D. Monday-labelled close is not used.
- Ordinary `feature_return` remains unchanged and retains its own interval endpoints.
- Report now includes crypto-weekend status counts and number of valid weekend returns.
- Regression fixture tests +10% Saturday-to-Sunday daily return versus +21% Friday-to-Sunday weekend return, exact interval endpoints, and excludes a Monday-labelled close from the Monday 00:05 UTC feature.
- Code commit: `89ac6d264af497bd0171972e05d33968222576c5`.
- Test commit: `87155d5332c965b2321f7834ee8ccf9bac8bf4be`.
- Strengthened no-lookahead regression with an explicit Monday close of 200: `01bfc3114a1ffb3b5cca0366fa8a3a9e209439e2`.

Agent has reviewed the pushed source and test text but has not run the test suite or local SQLite build. Next: user pulls main, runs targeted test and full test suite/build, pushes refreshed `decision_panel_report.md`; agent reviews the report. If the weekend feature has valid counts and no material defect appears, accept the decision panel and proceed directly to EDA. No more calendar audit.


## Test failure triage (2026-12-10)

User ran targeted and full suites. Failures were isolated to test scaffolding, not production feature code:
- Weekend feature test fixture had fabricated `close_return_from_prev_observation` as `close / 100 - 1`, so Sunday's ordinary daily return was incorrectly encoded as +21% rather than Saturday-to-Sunday +10%. Fixture now computes returns from each instrument's actual previous usable close and resets the prior close on non-usable rows. Commit `97be51e77027e1f695cc751a9a05fa3acf22020d`.
- Windows cleanup error came from an unclosed SQLite connection used for `PRAGMA table_info` in `test_process_dataset.py`. It now closes in a `finally` block. Commit `4f56c3f595f9dd7050800824ef81176649bca925`.

No production code changed. User must pull and rerun targeted and full suites. Do not claim tests pass until output is reported.


## 2026-12-10 — Decision panel accepted; EDA opened

Reviewed the latest pushed `docs/research/global_macro_trading/reports/decision_panel_report.md`. The report was regenerated at 2026-12-09 20:38:15 UTC and committed immediately afterward in `2943279a2f515d18be024e2d1ae377e977852f10`; this is the user's 10 Dec local run, not the older 8 Dec report.

Panel summary: 13,484 decision dates; 17 instruments; 155,571 calendar rows; 229,228 feature rows; 687,684 forward-target rows; 356,226 valid targets. The Monday crypto weekend feature is present: 1,110 valid Friday-to-Sunday returns, 2,742 `WEEKEND_DATA_UNAVAILABLE`, with non-crypto and non-Monday rows separately classified. Source review confirms it requires usable Friday/Saturday/Sunday closes in one continuity segment, uses only dates strictly before Monday D, stores exact interval endpoints, and does not replace the ordinary daily return. The Monday-labelled close is excluded by construction.

Decision: accept point-in-time panel preparation and proceed to Stage 4 EDA. Do not reopen historical calendar or data-quality audits absent a concrete material defect. Test source fixes are committed, but no console log or CI artifact was reviewed in this handoff; do not independently claim the local test suite passed.

### EDA scope and semantic boundaries

First pass is descriptive and hypothesis-generating, not a predictive test or strategy validation:
1. Coverage and usable sample by instrument, date, observation age, and feature/target status.
2. Return/change distributions and tail behavior; yields remain changes in bps, not percentage returns.
3. Cross-asset dependence using only matching feature interval start/end dates; report pairwise overlap counts. Never treat same decision date as proof of synchronized return intervals.
4. Time variation: rolling volatility/dependence and broad historical subperiods, with sample-size disclosure.
5. Exploratory lead/lag patterns may be surfaced as candidates only; no significance claims, parameter optimization, or strategy conclusions in EDA.

Keep semantic classes separate: price/return series; yield levels and bps changes; VIX/DXY context; crypto weekend cumulative return as a distinct Monday feature; CNYRUBF/IMOEXF volume-only proxies; Brent/Gold/Copper vendor continuous futures as descriptive-only pending roll validation. Full-sample correlations remain descriptive. Any predictive hypothesis must be specified later with chronological splits and a genuinely untouched holdout, or disclose that adaptive reuse has consumed it.


## 2026-12-10 — EDA paused; commodity roll validation restored as a processing gate

Correction to the prior EDA handoff: the Research Agent incorrectly demoted Brent/Gold/Copper roll validation to a descriptive-only caveat. The user explicitly requires completing the agreed processing stage, not dropping a quality gate because of sprint stress. EDA design must wait until the commodity continuous-series review is completed and the entire processed universe is accepted.

The existing diagnostic report `docs/research/global_macro_trading/reports/data_quality_diagnostics.md` lists 12 Brent, 8 Gold and 4 Copper robust close-return candidates. The 8-MAD/IQR detector identifies review candidates only; it cannot label a move as a roll. The report itself states Yahoo rows do not carry underlying contract identity.

Initial external cross-checks:
- Brent 2026-03-31 to 2026-04-01: Yahoo series 118.35 -> 101.16 (-14.52%). Reuters reports the expiring May Brent contract settled 118.35 on 31 March while June futures settled 103.97; this is strong evidence of a front-contract transition across a large term-structure spread. Treat as a contract-roll/roll-yield boundary, not a same-contract daily return and not an arbitrary bad tick. Official ICE contract specifications/expiry schedule establish the contract expiry framework. Sources reviewed: Reuters 2026-03-31 report; ICE Brent expiry page; Yahoo BZ=F history.
- Gold 2026-01-29 to 2026-01-30 (-10.78%): corroborated as a genuine broad precious-metals selloff; Reuters reports COMEX February gold settlement fell 11.4% on 30 Jan after the record peak. Do not mask as a roll based on outlier magnitude alone.
- Copper 2025-07-07 to 2025-07-08 (+13.25%) and 2025-07-30 to 2025-07-31 (-22.25%): corroborated as genuine COMEX price moves around US tariff announcements/clarifications. S&P Global and Argus describe the July rally and subsequent >20% fall. Do not mask as rolls.

This is only a first event cross-check, not closure of the roll audit. Remaining candidates and all recurring roll boundaries still need systematic review. The key distinction is between (a) same-contract market return, (b) transition from expiring to next contract / term-structure roll yield, (c) genuine event-driven market shock, and (d) bad or unexplained vendor data. Do not automatically delete, winsorize or adjust candidate returns.

Next: inspect the full 12/8/4 candidate set, compare candidate dates against official expiry calendars and independent spot/contract references where available, inspect volume changes and repeated calendar patterns, and establish what Yahoo BZ=F/GC=F/HG=F actually encode. Where contract identity/roll schedule cannot be independently reconstructed, explicitly document the limitation and decide whether to retain raw vendor series as unadjusted front-month proxies, construct a validated series from individual contracts, or exclude only the affected intervals. Keep raw SQLite immutable. Regenerate processing/panel only after the policy is encoded and tested. Do not begin EDA design until this gate is closed.

### Roll-screen implementation handoff (2026-12-10)

Read-only screen added at `scripts/global_macro_research/commodity_roll_audit.py`; test file at `scripts/global_macro_research/tests/test_commodity_roll_audit.py`. Entry point from repository root:

```powershell
python scripts/global_macro_research/commodity_roll_audit.py
python -m unittest scripts.global_macro_research.tests.test_commodity_roll_audit -v
```

Default input: `data/gm_dataset/global_macro.sqlite`. Human report: `docs/research/global_macro_trading/reports/commodity_roll_audit.md`. Machine JSON: `data/gm_dataset/commodity_roll_audit.json` (under ignored data/). The script checks full series, monthly boundary windows, volume spikes, OHLC gaps, large moves and robust 8σ candidates; invalid OHLC breaks return continuity. It never mutates raw SQLite or adjusts prices. The monthly windows are screening windows, not exchange expiry dates. No local execution has been performed by the agent. User must run the tests and script, then push the generated Markdown report for review.


## 2026-12-10 — Commodity roll sensitivity implementation

A read-only impact test has been added; this is the next user handoff, not a claim that the roll audit is closed.

Files/commits:
- `scripts/global_macro_research/commodity_roll_sensitivity.py`: `d2e541033ee66c0a64be3357eae1aad39aee745d`; follow-up adds yield-change alignment: `ee9a74067d543c36d6a49b7955fdbcd39407161c`.
- Tests: `scripts/global_macro_research/tests/test_commodity_roll_sensitivity.py`: `5f6fd58fabc97cb5b07839d1d26b74d317a91518`.
- Run instructions: `scripts/global_macro_research/downloads/README.md`: `0255f32030eb4d1db09237895f02d0e92d7181ba`.

The script reads `global_macro_processed.sqlite` and `global_macro_decision_panel.sqlite` in read-only mode. For each of Brent/Gold/Copper it compares:
1. Base sample: all currently usable return intervals.
2. Calendar-month-boundary stress: remove only intervals whose start/end dates cross a month boundary. This is a deliberately broad proxy, not an expiry/roll label.
3. Robust 8-sigma outlier stress.
4. Union of the two stress sets.

It reports sample denominators and daily-return distribution/tails; cross-asset correlations only on exact matching start/end dates (price returns and yield changes, with yields kept in bps); and H=1/5/20 forward-label sensitivity reconstructed with the decision panel's anchor convention. A label is flagged if any daily interval in its path is in the selected stress set. No source data or production processing rules are changed. Stress exclusions are diagnostic only; genuine market shocks remain in the base sample. No predictive model is fitted and this does not establish dated-contract identity, Yahoo roll methodology or executable futures P&L.

User action: pull main; run:

```bash
python -m unittest scripts.global_macro_research.tests.test_commodity_roll_sensitivity -v
python scripts/global_macro_research/commodity_roll_sensitivity.py
```

Push `docs/research/global_macro_trading/reports/commodity_roll_sensitivity.md`. Agent must review the measured effect before deciding whether the continuous series can be retained for exploratory EDA. Continue the separate evidence review of all 12/8/4 candidates and actual exchange expiry patterns; this sensitivity report does not replace it. No local tests or SQLite script execution have been performed by the agent.


### Sensitivity implementation review correction (2026-12-10)

The sensitivity runner's report rendering and regression fixture were reviewed and corrected after source inspection. Current runner head includes the follow-up formatting fixes: `203c84de7097f2a959a22fd972c79c3d76b1a568` (plus earlier calculation/correlation changes). Test fixture correction: `93a1891542e7056aed8f7346da1c8b23f97452ee`. These are source-level corrections only. The agent has still not run Python tests or the SQLite calculation. User must run the documented test and script commands before treating any output as evidence.


## 2026-12-10 — Sensitivity report reviewed; forward-label deduplication correction

User pushed `commodity_roll_sensitivity.md` generated at 2026-12-09T21:27:45Z (local Dec 10). Reviewed results:
- Processed usable observations: Brent 4,746; Gold 3,750; Copper 6,293. Daily return intervals: 4,652 / 3,743 / 6,009.
- Robust 8-sigma interval candidates: Brent 12 (0.26% of intervals), Gold 7 (0.19%), Copper 4 (0.07%). Removing these diagnostic intervals reduces daily return standard deviation by 6.23%, 4.43%, and 2.75%, respectively. Max absolute daily move drops from 24.40% to 14.61% for Brent, 10.78% to 5.59% for Gold, and 22.25% to 9.08% for Copper. This demonstrates tail/volatility influence, not data error or roll identity; known real event-driven shocks must remain in the base sample.
- Calendar-month boundary stress excludes ~4.8% of daily intervals, but daily volatility changes only -1.48% Brent, -0.95% Gold, -0.11% Copper. It is not a roll detector.
- Exact-interval correlations are mostly fairly stable; Gold is more sensitive in some pairings (e.g. S&P 500 0.073 -> 0.054 under 8-sigma stress; Nasdaq 0.079 -> 0.065). No general collapse of dependence structure.
- The report's H=20 calendar-month stress removes ~95% of labels because almost every 20-observation path crosses a month boundary. This is a consequence of the deliberately broad proxy, not evidence that 95% of labels contain roll events. Do not interpret it as a roll effect.

Review found a second reporting issue: forward-label sensitivity was counted once per global calendar decision date. Closed-market dates can map to the exact same start/end commodity target path (e.g. Saturday and Sunday both map Friday close -> Monday close), so the prior Base N values were decision-label counts, not unique target paths, and those repeated outcomes overweighted closed-market intervals in distribution summaries. Fixed in `commodity_roll_sensitivity.py` commit `5fdc24db0631c2fe7c461feee773bce28c98ee28`: forward-label distribution stats now deduplicate identical target paths, while report separately displays calendar decision-label count, unique base/stress paths and unique flagged paths. Added regression test commit `35eb6abbbd5ad59bb910e2edd63f9ac21db18610` for repeated Saturday/Sunday labels. These changes have not been run locally by the agent.

Next user handoff: pull latest main; run `python -m unittest scripts.global_macro_research.tests.test_commodity_roll_sensitivity -v`; regenerate with `python scripts/global_macro_research/commodity_roll_sensitivity.py`; push refreshed report. Daily distribution and exact-interval correlation results from current report remain usable; forward-label tables must be regenerated before interpretation. Sensitivity test does not close actual dated-contract / expiry methodology review. EDA remains paused until each commodity has an explicit accepted disposition.


## 2026-12-10 — Processing closed; EDA authorized

The user reviewed the refreshed commodity sensitivity report and explicitly chose to stop further processing work and proceed to EDA. The journal entry in `docs/research/global_macro_trading/JOURNAL.md` is the canonical decision record.

Accepted disposition:
- Brent/BZ=F, Gold/GC=F and Copper/HG=F remain available for descriptive/exploratory EDA with `UNVALIDATED_VENDOR_ROLL`.
- Do not claim verified contract identity, same-contract daily returns, predictive validity, carry/roll yield or executable futures P&L.
- Keep real market shocks in the base sample; outlier flags are sensitivity diagnostics, not deletion instructions.
- No more commodity roll archaeology, calendar audits or processing changes unless a concrete material defect is found or a later predictive/trading hypothesis depends on validated contract construction.
- Raw SQLite remains immutable. Existing approved processed dataset and decision panel are the input to EDA.

Next active stage: **Stage 4 EDA**. Produce a compact reproducible descriptive map: coverage/status/age; distributions and tails; exact-interval cross-asset dependence with overlap N; broad-period/rolling volatility and dependence; exploratory lead/lag candidate map. Keep yields in bps, volume proxies out of price analysis, and crypto weekend cumulative return separate from ordinary daily return. No significance fishing, model selection, strategy ranking, parameter search or backtest in EDA. Output should identify economically plausible candidates for explicit Stage 5 hypotheses.

User runs local scripts and pushes generated reports. Agent reviews source/report; do not claim local tests or calculations were run by the agent.

## 2026-12-10 — Current macro EDA approval override

The user approved Stage 4 EDA design with a separate edge-discovery module and a separate risk module. Canonical detailed design: `docs/research/global_macro_trading/EDA_DESIGN.md`. Current sprint plan: `llm_memory/research_agent/SPRINT_PLAN.md`.

Important operating rules:
- Stage 1–3 data audit is closed. Do not put coverage, missingness, freshness, history depth or general data-quality checks into every EDA module. Reopen only for a concrete material defect.
- Price-series primary return representation is log returns. Autocorrelation of log returns belongs to edge discovery. Autocorrelation of absolute and squared log returns belongs to risk analysis.
- Rates/yields use first differences in basis points, not log returns.
- Risk is a dedicated module: volatility, volatility clustering, tails, downside behavior, drawdowns, regime-dependent risk, stress co-movement and unstable diversification. This is instrument/system risk, not strategy VaR before a strategy exists.
- Brent/Gold/Copper Yahoo continuous-futures series are retained as both predictors and targets under explicit `VENDOR_CONTINUOUS_ASSUMPTION`. Do not exclude them because roll methodology is unvalidated; do not claim verified same-contract returns or validated executable futures P&L. Current panel builder suppresses their forward targets under the old status and must be updated before target-based EDA.
- CNYRUBF/IMOEXF remain volume proxies only. BTC/ETH Monday Friday-to-Sunday weekend return remains separate from ordinary daily return.
- Next: implement approved EDA modules and focused tests. User runs local tests/analysis; never claim runtime success without observed logs or pushed artifacts.

## 2026-12-10 — Active execution: Edge Discovery first

The user explicitly prefers sequential research modules to prevent mixing findings and contaminating later model prompts/hypotheses. Work should be accelerated within each module using NumPy vectorization and parallel execution where independent, but module conclusions remain separate.

Stage 4.1 implementation is now in the repository:
- `scripts/global_macro_research/edge_discovery.py`
- `scripts/global_macro_research/tests/test_edge_discovery.py`
- `build_decision_panel.py` now emits commodity forward targets as `VENDOR_CONTINUOUS_ASSUMPTION` when the target path has no continuity break; commodity regression test updated.

Stage 4.1 calculates per-instrument log-return autocorrelation; yield-change autocorrelation in bps; trailing self-momentum at lookbacks 1/2/3/5/10/20 versus same-instrument forward horizons 1/5/20; Pearson/Spearman and sign continuation/reversal; and a separate Monday Friday-to-Sunday crypto predictor. It excludes volume proxies. It does not calculate risk, cross-asset dependencies, cross-instrument lead/lag, regimes, significance tests or backtests.

Next: user runs focused and full tests, rebuilds decision panel, runs edge_discovery.py, then pushes the human report. Review Stage 4.1 before beginning Stage 4.2 Risk. Do not claim tests or analysis ran locally.



## 2026-12-10 — Current checkpoint: Stage 4.1 closed, Risk next

Latest reviewed report: `docs/research/global_macro_trading/reports/edge_discovery.md`, generated UTC 2026-12-09T22:11:49.714190+00:00. Duplicate predictor/target interval pairs are deduplicated. US13W max momentum N is now 8,482 versus 9,224 return observations (previous erroneous N=12,737). Exact duplicates fixed; overlapping windows remain dependent, so N is not independent sample size.

Exploratory candidates only: VIX 20→20 mean-reversion (Spearman -0.3310, N=854); US13W 20→20 yield-change persistence (+0.2826, N=8,137); CNYRUB_TOM 20→20 self-momentum (+0.2310, N=3,074); RGBI 1→1 rank effect (+0.2175) with Pearson nearly zero (-0.0025), requiring nonlinear/distributional explanation. BTC/ETH showed no similarly strong self-momentum in this narrow specification. No significance tests, multiple-testing correction, holdout, backtest or P&L. Full sample already viewed. Commodity continuous-futures assumptions unchanged.

Stage 4.1 is closed as an exploratory descriptive pass, not as validated edge discovery. Next: Stage 4.2 Risk module only. Keep its output separate from Stage 4.1. No test-suite pass is claimed: no CI run or console log was available in reviewed repository state.


## Global macro EDA — expanded Stage 4.1 active (2026-12-10)

User clarified that the research universe is split into:
- Tradable asset series: CNYRUB_TOM, IMOEX, RGBI, SP500_INDEX, NASDAQ100_INDEX, BTCUSDT_SPOT, ETHUSDT_SPOT, BRENT_FUT_YAHOO, GOLD_FUT_YAHOO, COPPER_FUT_YAHOO.
- Non-tradable markers: VIX, DXY, US10Y, US5Y, US13W.
- CNYRUBF/IMOEXF are volume proxies only.

Spot/index series are intentionally accepted as research representations for their corresponding assets. Do not impose a futures-contract requirement or keep caveating that a series is not a future; this is predictive research, not derivatives arbitrage. Commodity Yahoo continuous series remain included under VENDOR_CONTINUOUS_ASSUMPTION.

The first Stage 4.1 pass was too short for the intended multi-day-to-monthly horizon. Expanded own-series edge grid implemented:
- Lookbacks: 1,2,3,5,10,20,40,60,120,240 usable-observation intervals.
- Forward horizons: 1,5,20,60 usable observations.
- Return autocorrelation lags: 1,2,3,5,10,20,40,60,120,240.
- Asset and marker results are separated in output; all 15 series receive a report section.
- Weekend crypto predictor uses exact Friday-to-Sunday plus target interval deduplication.
- Decision panel must be rebuilt to generate H=60 targets before running edge discovery.

Commits:
- Decision panel H=60 support: 47d8ee62a11dacd85c4f534ee2e062b0d13bff65
- Expanded Edge Discovery: 0693837b558fef0e276fe858b083bc8c9ac73dc8
- Regression coverage: e171ba43ccda951cc17bdd9fe6302a5f146fc942

Status: implementation committed, not locally executed by the Research Agent. User must pull, run tests, rebuild the decision panel, rerun Edge Discovery, and push the regenerated report. Stage 4.1 remains active; do not start Risk until the expanded report is reviewed and accepted.


## 2026-12-10 — Latest user correction: broad EDA still not reached

This entry supersedes the earlier lines declaring Stage 4.1 accepted as the EDA sequence and “Risk next.” The own-series momentum/reversal screen is closed only as a **limited screening exercise**. It is not full EDA and does not justify claims that momentum is the only possible source of edge or that assets without momentum lack edge. No Risk module has been started.

The earlier proposed five/six-step staged EDA plan is withdrawn. Next task (planned for tomorrow): write a modular EDA package in a dedicated subdirectory, running across all approved instruments and descriptive blocks in a coordinated workflow, with block-specific outputs plus synthesis. Target code path: scripts/global_macro_research/eda/; report path: docs/research/global_macro_trading/reports/eda/; machine output path: data/gm_dataset/eda/.

EDA purpose: describe data properties sufficiently to support model design and generate reasoned model-family/feature/condition hypotheses. Do not turn EDA into a parameter/hypothesis sweep, signal ranking, significance fishing, or edge validation. Include distributional shape/tails, temporal properties and structural variation, dependence (linear/nonlinear/conditional), volatility/risk characteristics, cross-asset relationships, lead/lag structure, regimes/time variation and conditional structure. Provide descriptive evidence and model-design implications, not claims of profitability.

Explicit exclusions:
- Exclude the information-structure block. Fundamental information is not used as model features in this line.
- Timestamp/close availability alignment belongs to the decision-panel builder and was expected to be corrected there. Do not duplicate as EDA; reopen only if a concrete panel defect is found.
- Do not repeat closed data audits absent concrete material defect.
- No fundamental-data features.

User runs local tests and analysis. Never claim execution or test success without pushed outputs/logs. Do not start a separate Risk-only stage or revert to the old five/six-stage plan.


## 2026-12-10 — Modular EDA code committed; awaiting local execution

Implementation package: `scripts/global_macro_research/eda/` (commit chain culminates in `4bc0c15010eb71b044613a06c1592977f3a09c20`). Modules: distribution/tails; temporal half-sample and segment-aware rolling states; ACF of returns/absolute/squared returns; exact-date cross-asset Pearson/Spearman and conditional associations; lead/lag across common observed dates with continuity-segment guards; 63-observation rolling-volatility states. Independent modules run concurrently (6 workers) and NumPy vectorization/sliding_window_view handles numerical kernels.

Generated outputs: seven CSVs under `data/gm_dataset/eda/`; synthesized report `docs/research/global_macro_trading/reports/eda/eda_atlas.md`. Reads processed SQLite read-only, checks processing_version `2026-12-09-fast-pass-v4`, excludes volume proxies. Decision panel is intentionally not an input: this EDA describes realized data properties and uses no forward targets. No fundamentals, p-values, fitted models, signal selection, backtest or P&L.

Next user commands: pull main; run `python -m unittest scripts.global_macro_research.eda.tests.test_eda -v`; then `python -m scripts.global_macro_research.eda.run`. The assistant has not executed tests or calculations and does not claim success. Review generated report/CSVs before using their implications for Stage 5 model design.


EDA synchronization refinement: core loader now preserves each realized return's exact prior-close/start and current-close/end dates. Contemporaneous cross-asset correlations require exact matching start/end intervals (not merely equal endpoint labels); lead/lag maps use the common exact-interval intersection and segment-continuity guards. Latest code commit at this refinement: 27ab170025a053b795a0e31fb5a2ec17a71a9fbf.