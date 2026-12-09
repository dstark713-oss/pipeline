# Sprint plan: close data audit and build processed macro dataset

**Checkpoint:** 2026-12-08  
**Status:** planned; no processing code or local SQLite changes have been made.  
**Sprint boundary:** close the data-quality audit, then process the already downloaded history. Do not start EDA or hypothesis testing in this sprint.

## Sprint outcome

A reproducible, versioned processed dataset built from the existing raw SQLite database, with every exclusion/mask traceable to an explicit rule. Raw SQLite remains immutable. The sprint ends with a reviewed processing report and a clear PASS / PASS_WITH_LIMITATIONS / BLOCKED decision. EDA starts only after that review.

## Part A. Finish the audit

### A1. Commodity decisions and masks

User-approved rules:

- **Brent (BZ=F):** retain the available history. Mask all 69 OHLC-bound violation dates in processed price fields. Exclude all-null/zero-volume placeholders. Preserve the 12-weekday source gap 2009-04-15..2009-04-30 as missing. Never interpolate or bridge returns over a masked close.
- **Gold (GC=F):** processed history starts 2012-01-01. Earlier history remains in raw SQLite but is excluded from the model dataset. No substitution with GLDRUB_TOM or silver.
- **Copper (HG=F):** processed history starts 2012-01-01. Mask 2019-05-17. Exclude all-null/zero-volume placeholders. No interpolation.

Audit tasks:
1. Extract the exact anomaly date sets from the pushed diagnostic report, not from hand-copied summaries.
2. Check that the Brent mask contains exactly 69 unique dates and that all flagged rows are represented.
3. Confirm Gold has no OHLC-bound violations on/after 2012-01-01 in the current raw snapshot.
4. Confirm Copper's only post-cutoff OHLC-bound violation is 2019-05-17.
5. Inspect all post-cutoff commodity NULL rows and the Brent 12-weekday gap; classify as missing observations, not synthetic prices.
6. Review continuous-futures close series around visible roll seams and large discontinuities. Do not invent roll adjustments. If contract-level validation is unavailable, document Yahoo continuous-series limitations and retain only under the approved masks/cutoffs.

**Exit condition:** deterministic, machine-readable commodity quality rules and an auditable coverage summary exist. No raw row is modified.

### A2. MOEX sessions and calendars

Read-only inventory/classification script added at `scripts/global_macro_research/downloads/moex_sessions.py`; the first user-generated report has been reviewed. It initially left the 2025-11-01 row unresolved, but official MOEX schedule and an independent Bank of Russia index value now establish it as a regular working-Saturday session. The diagnostic has been corrected. The trailing-coverage extension remains a diagnostic aid, not a requirement that every series end on the same observed date.

1. Treat 2025-11-01 as a confirmed official working Saturday: MOEX states all markets traded normally, and IMOEX close 2532.66 matches the Bank of Russia daily table. Do not classify it as an additional weekend session.
2. Encode the documented session regimes:
   - special/shifted working days and weekend stock trading from 2025-03-01;
   - additional-session/weekend index calculation via IMOEX2 from 2025-06-28 while official IMOEX close remains main-session close;
   - all-session IMOEX/RTSI calculation from 2026-09-26, with weekend values assigned to the first following working trading day.
3. Preserve original timestamps and source payloads. Create an explicit session/event-to-research-date mapping; do not treat every weekend label as a normal daily close.
4. Add instrument-specific calendars/session tags for CNYRUB_TOM, IMOEX, RGBI, CNYRUBF and IMOEXF. Distinguish genuine closures from source gaps.
5. Keep CNYRUBF/IMOEXF current-date partial rows excluded until a completed-bar refresh confirms them.

**Exit condition:** every MOEX weekend/special-session row is classified or explicitly quarantined; no ambiguous IMOEX/IMOEX2 row enters the clean official-close series.

### A3. Existing non-commodity anomalies

1. **RGBI:** create an exact row-level mask for all 50 close-bound violations (2008-2010). Do not repair values in raw data.
2. **IMOEX:** distinguish 12 violations affecting only Open/High/Low bounds from the 2 violations affecting Close. Preserve close-only usability only where the selected feature requires no invalid field; otherwise apply the row-level mask.
3. **US13W:** inspect the nine March 2020 non-positive/anomalous observations and the 2020-03-25 High=3.39 value. Decide explicitly whether to mask individual fields, full rows, or a contiguous anomaly window. Treat yields as levels, not asset-price returns.
4. **DXY, US10Y, US5Y, US13W, VIX:** exclude all-null/zero-volume placeholders; never forward-fill. Confirm NULL dates against the relevant calendars and preserve extraordinary closures as missing sessions.
5. **All instruments:** review current partial rows and latest download statuses. No unfinished daily candle may enter completed-history features.

**Exit condition:** every known anomaly has a field-level or row-level disposition and a documented reason. No unresolved anomaly is silently passed to processing.

### A4. Calendar and coverage audit

1. Define source-specific calendars/session rules for US cash indices, US futures vendor series, US yield/VIX/DXY markers, MOEX instruments and 24/7 crypto.
2. Separate observed session, calendar closure, missing expected session, special session and partial observation.
3. Preserve crypto weekend candles. Do not create weekend candles or zero returns for closed traditional markets.
4. Retain the accepted first-cycle date-based daily-bar approximation. Preserve raw timestamps and disclose that same-date daily closes are not exactly synchronized; exact intraday availability is not an audit prerequisite.
5. Produce a final audit matrix: instrument, usable start/end, expected sessions, observed sessions, exclusions, masks, unresolved limitations and decision.

**Exit condition:** all 17 instruments have a documented calendar/coverage disposition. Any remaining limitations are explicitly accepted or the affected instrument is excluded.

## Part B. Process the existing raw history

Begin only after Part A exit conditions are met or the user explicitly accepts a remaining limitation.

### B1. Processing contract

- Input: existing data/gm_dataset/global_macro.sqlite, read-only.
- Output: a separate processed SQLite dataset under data/gm_dataset/ (or an equivalently documented format); never overwrite raw candles.
- Version the processing code, config, source snapshot/checksum and generation metadata.
- Every output row must retain instrument ID, source timestamp/date, source symbol, processing version and quality status/reason.
- Store masks/exclusion rules as explicit machine-readable configuration or tables, not hidden conditional logic.
- Distinguish raw missingness, calendar closure, quality-masked observation, pre-cutoff exclusion and partial bar.
- Do not forward-fill OHLC or manufacture prices/zero returns.
- A masked or missing close invalidates any close-to-close return that depends on it. Do not calculate a multi-session bridged return and label it a one-day return.
- Keep yield series as levels; derive changes in percentage points/basis points, not percentage asset returns.
- Keep volume proxies CNYRUBF/IMOEXF separate from CNYRUB_TOM/IMOEX price series.

### B2. Instrument-level clean series

For each instrument:
1. Apply calendar/session classification.
2. Apply the approved history cutoff and exact quality masks.
3. Exclude empty placeholders and partial bars.
4. Preserve valid observations without smoothing, interpolation or winsorization.
5. Generate only transparent derived fields: close-to-close changes/returns where economically appropriate, range/volatility fields only when all required OHLC fields pass quality checks, and yield changes for rate levels.
6. Attach reason codes to every removed or masked observation.

### B3. Cross-asset daily research panel

1. Build the first-cycle date grid using the agreed daily-bar approximation and documented market/session calendars.
2. Keep instrument-specific observation flags and timestamps so a missing value cannot be confused with a closed market.
3. Preserve crypto weekend returns. For a traditional-market decision date after a weekend, represent the accumulated crypto move since the previous relevant market session explicitly; do not fabricate traditional-market weekend returns.
4. Do not indiscriminately forward-fill closed-market prices. If an as-of level is needed later, make it a separately named feature with observation age and explicit availability rule, not a replacement candle.
5. Keep price levels, returns/changes, yields and volume proxies in semantically distinct columns/tables.

### B4. Processing validation

Automated checks must establish:
- raw SQLite row counts/checksum are unchanged;
- no duplicate instrument/session keys in processed outputs;
- all masks/cutoffs match the approved rules exactly;
- no excluded or partial row leaks into usable feature fields;
- no forward-filled or synthetic price observations exist;
- masked closes invalidate dependent returns on both affected adjacent intervals;
- no return crosses a market closure as if it were a one-session return unless explicitly defined as a cumulative return;
- yield changes use pp/bps units;
- volume proxies are never merged into price series;
- processed coverage is internally consistent with the final audit matrix;
- a second run from the same raw snapshot/config is deterministic.

Produce a concise human-readable processing report and machine-readable manifest/quality summary. User runs local tests and processing; agent reviews the pushed outputs and does not claim runtime verification without observed logs/results.

## Sprint sequence and handoffs

1. Commodity exact-date extraction and source/roll review.
2. MOEX 2025-11-01 identity and session mapping.
3. RGBI/IMOEX/US13W field-level masks and dispositions.
4. Calendar tagging and final audit matrix.
5. User approval of any remaining limitations; close audit.
6. Implement processing config/schema and deterministic transformation.
7. User runs tests and processing locally; pushes report/manifest.
8. Agent reviews results, reconciles counts against audit, records processing acceptance.
9. Stop. EDA and hypothesis formation are a separate next-stage decision.

## Explicit non-goals

- No new market-data downloads unless an audit finding proves they are necessary and the user approves.
- No replacement of Gold with GLDRUB_TOM or silver.
- No arbitrary roll adjustment or interpolation.
- No EDA, correlation mining, hypothesis testing, strategy design or backtest in this sprint.
- No changes to the existing Russian-equities quantitative pipeline.


### MOEX report review update (2026-12-09)

The report confirms 2025-11-01 identity remains unresolved; no symbol/secid/session key exists in the stored payload. Weekend IMOEX events 2026-12-05/06 cannot map to an observed next weekday because the dataset ends on 2026-12-06. Official MOEX reports the 2026-12-07 main-session IMOEX close as 2247.59; therefore at least that expected observation is absent from the raw database. The original gap function omitted trailing missing dates, so update it to scan through an explicit coverage end (default yesterday). The two CNYRUBF/IMOEXF 2026-12-07 `is_partial` flags are stored ingestion metadata based on candle_time and can be stale; keep excluded until refresh/session semantics are reconciled. No new download or processing is authorized by this finding. No tests/CI success is claimed.


### MOEX diagnostic correction committed (2026-12-09)

The read-only MOEX diagnostic now scans candidate weekday gaps through an explicit coverage end, including trailing gaps after the last stored candle. CLI default is yesterday; use `--coverage-end YYYY-MM-DD` for reproducibility. The report describes `is_partial` as a stored ingestion flag that may be stale and no longer implies all MOEX instruments shared weekend trading status. Commits: script `12dd06c2e72dd5ed27505a8fd14525d6149ea1a6`; tests `354bf988af1cea16b7599ca545c16aab9f874123`; README `5d06a5f99e44202d96459374d8baa0c42e6dcbf4`. User must pull, run tests and regenerate report through 2026-12-08. No downloader or processing. No test/CI success is claimed.


### Historical panel cutoff approved (2026-12-09)

For the first historical research dataset, apply a common upper date bound of **2026-12-01 inclusive** in the processed panel. This is a research-sample cutoff, not a demand that every instrument have a candle on the same date. Preserve instrument-specific calendars and natural missingness; never synthesize or forward-fill observations to force matching endpoints. Do not truncate or modify raw SQLite. Current-data freshness checks and incremental downloads are deferred to the production-tool stage, when monitoring and data refresh are implemented.


### 2025-11-01 session identity resolved (2026-12-09)

MOEX official schedule: 2025-11-01 was a working Saturday with normal trading on all markets (`https://www.moex.com/n94472`; `https://www.moex.com/n94881`). The raw IMOEX close 2532.66 matches the Bank of Russia daily index table (`https://cbr.ru/collection/collection/file/59579/bbs2512e.pdf#page=97`). Therefore the IMOEX row is a regular official main-session observation, not IMOEX2. Apply the same regular-working-session calendar classification to the other four MOEX series for that date. `moex_sessions.py` and tests updated; user test rerun/report refresh pending.


## Fast-pass processing sprint (2026-12-09)

The user rejected prolonged row-by-row dataset archaeology and authorized moving quickly toward research. The latest pushed MOEX report confirms the corrected 2025-11-01 working-Saturday classification. The earlier detailed calendar certification exit conditions are no longer blockers for the first cycle.

Use scripts/global_macro_research/process_dataset.py as the conservative first-pass processor. It:
- reads the raw SQLite database read-only and writes data/gm_dataset/global_macro_processed.sqlite;
- applies the approved 2026-12-01 inclusive cutoff;
- retains BTC/ETH weekends;
- retains 2025-11-01 as a normal MOEX working session and excludes other MOEX weekend-labelled rows from ordinary daily-close features;
- applies approved Brent/Gold/Copper handling, masks invalid OHLC rows and US13W March 2020 anomalies;
- excludes empty placeholders and partial rows;
- records status/reason codes and does not forward-fill or synthesize data;
- writes docs/research/global_macro_trading/reports/processed_dataset_report.md.

Next handoff: user pulls main, runs tests and processor, pushes the human report. No further detailed historical calendar review before EDA unless the processed report exposes a material issue. Agent has not run the tests or processor.


### Temporal leakage gate before predictive research

The first processed report revealed and the processor v2 closes a concrete future-data surface: post-cutoff rows are no longer copied into the processed database, and raw payload values are replaced by SHA-256 fingerprints. The user must regenerate the output after pulling v2.

The processed series are not yet a point-in-time feature panel. Before predictive tests or backtests, implement and test:
1. A decision timestamp/date convention after all included daily bars for a date are complete under the approved date-based approximation.
2. Strict target alignment: forward returns begin only after the decision point; same-date close-to-close returns may be features only if the decision is explicitly after that close.
3. BTC weekend aggregation from fully completed weekend candles only.
4. A separate status for Yahoo vendor continuous futures until roll construction and potential retroactive adjustment are understood; do not treat these as PIT-validated predictors.

Do not reopen the full historical calendar audit. This is a focused temporal contract, not another date-by-date cleanup exercise.


## Point-in-time calendar and decision panel (2026-12-09)

The temporal leakage gate is now implemented, replacing the earlier open design task.

1. Processor v4 stores exact return interval start dates and continuity segment IDs. Partial/empty placeholders, masked rows and excluded MOEX weekend-labelled potential extra sessions break the chain; ordinary non-crypto weekend closures do not.
2. `build_decision_panel.py` constructs per-instrument calendar states and a global daily decision grid.
3. Decision timestamp: 00:05 UTC on D. Only observations dated strictly before D enter features. D-1 daily bars are presumed complete under the accepted date-based approximation.
4. Feature returns retain start/end dates and observation age. Do not correlate different return intervals merely because they share a decision date.
5. Forward labels are isolated in a separate table. Anchor is the first usable close on/after D; H-observation horizon ends H additional usable observations later. Labels crossing masked/quality continuity breaks are rejected.
6. Weekday absences remain unresolved rather than being presumed holidays. Weekend closure labels are approximate for non-crypto instruments. This is not a full official holiday-calendar certification.
7. Full-sample correlations are descriptive only. Predictive selection requires chronological train/validation/test splits and an untouched holdout.

Run order after pulling main:

```bash
python -m unittest discover -s scripts/global_macro_research/tests -v
python -m unittest discover -s scripts/global_macro_research/downloads/tests -v
python scripts/global_macro_research/process_dataset.py
python scripts/global_macro_research/build_decision_panel.py
```

User runs locally and pushes `processed_dataset_report.md` and `decision_panel_report.md`. Agent must not claim tests or processing succeeded without logs/reports. Review report counts, feature cutoff, target start dates, continuity-break behavior and unresolved calendar counts before opening EDA.

8. CNYRUBF/IMOEXF are `VOLUME_PROXY_ONLY`: retain volume/turnover fields, suppress close-price returns and forward price targets, and never splice them into CNYRUB_TOM/IMOEX.


## Current handoff override (2026-12-09)

This section supersedes earlier sprint instructions that still describe audit/processing as open. The first-pass processed dataset and point-in-time decision panel have been generated by the user and reviewed from the pushed Markdown report. Do not restart the exhaustive audit or repeat already approved data-cleaning decisions.

The decision panel is **not yet accepted for EDA** because Monday crypto features lack a separate cumulative weekend return from the last ordinary trading-day close (normally Friday) to the latest fully completed weekend close. Implement this as an additional feature with exact interval start/end dates; retain the existing daily return unchanged. Ensure only candles completed before the Monday 00:05 UTC decision are included. Add a regression test for the expected cumulative return and interval endpoints, regenerate `decision_panel_report.md`, and have the agent review the pushed report.

After that focused fix, if the report confirms the feature and no new material issue appears, accept the panel for EDA. Do not create further calendar archaeology or data-quality gates without a concrete defect. The agent has not executed local tests or the user's local SQLite pipeline.

 
## Handoff override: crypto weekend feature implemented (2026-12-10)

This supersedes the prior "Monday crypto feature blocker" handoff. The separate Monday Friday-to-Sunday BTC/ETH return is now implemented and covered by a regression test, including strict exclusion of the Monday-labelled close. The ordinary daily return is unchanged.

User action:
1. Pull latest `main`.
2. Run:
   ```bash
   python -m unittest scripts.global_macro_research.tests.test_build_decision_panel -v
   python -m unittest discover -s scripts/global_macro_research/tests -v
   python scripts/global_macro_research/build_decision_panel.py
   ```
3. Push the regenerated `docs/research/global_macro_trading/reports/decision_panel_report.md`.

Agent action: review the refreshed report's weekend feature counts/statuses, confirm no lookahead and confirm ordinary daily return remains separate. If clean, close panel preparation and start EDA immediately. Do not reopen historical calendar or data-quality audits absent a concrete new defect. No tests or local processing have been run by the agent.


## Handoff update: test scaffolding fixes (2026-12-10)

The user's first run exposed two test-only issues, both fixed:
1. Decision-panel fixture now derives daily returns from the previous usable close instead of an arbitrary 100 base. This separates Saturday-to-Sunday +10% from Friday-to-Sunday +21%.
2. Process-dataset schema-inspection SQLite connection is explicitly closed, preventing Windows TemporaryDirectory cleanup PermissionError.

Commits: `97be51e77027e1f695cc751a9a05fa3acf22020d`, `4f56c3f595f9dd7050800824ef81176649bca925`.

Next: user pulls and reruns targeted and full tests, then builds/pushes the panel report. Production logic unchanged. Do not reopen audit; if green, proceed to EDA.


## 2026-12-10 — Next sprint: first-pass global macro EDA

Decision panel reviewed and accepted from the fresh pushed report. Start Stage 4 EDA now; no further calendar archaeology. First deliverable should be a compact reproducible EDA script plus report, operating on the local decision-panel SQLite and writing machine outputs under `data/` and human-readable findings under `docs/research/global_macro_trading/reports/`.

Required blocks: (1) coverage/status/age diagnostics; (2) instrument-level return/change distributions and tail summaries; (3) cross-asset dependence only on exactly matching feature interval start/end dates, with overlap N; (4) rolling volatility and dependence across broad periods; (5) descriptive lead/lag candidate map clearly labelled exploratory. Treat yield changes in bps, exclude volume proxies from price analysis, and keep Yahoo continuous commodity futures descriptive-only pending roll validation. The separate Monday crypto weekend return must remain separate from the ordinary daily return.

No predictive significance, multiple-testing claims, strategy ranking, parameter search or backtest in EDA. The output is a map of data behavior and plausible economic relationships to turn into explicit, pre-registered hypotheses in Stage 5. Raw and processed databases remain untouched. User runs local scripts; agent reviews pushed reports and does not claim local runtime success without evidence.


## 2026-12-10 — Next sprint: complete commodity continuous-futures validation before EDA

EDA is paused. The prior instruction to treat Brent/Gold/Copper as descriptive-only and proceed was incorrect and is superseded. Complete the approved commodity roll review as part of data processing.

Work sequence:
1. Re-open the existing discontinuity table in `data_quality_diagnostics.md`: Brent 12 candidates, Gold 8, Copper 4. Preserve exact dates, prices, returns and volume.
2. For every candidate, classify evidence as genuine same-contract market move, contract transition/roll-yield boundary, vendor/data defect, or unresolved. Use official exchange expiry calendars/specifications and independent spot or dated-contract data; news corroborates event-driven moves but does not prove contract identity.
3. Systematically inspect regular roll windows across the whole sample, not only MAD outliers. Compare close, OHLC ranges, volume and available open-interest/contract metadata. Identify whether Yahoo =F history is front-month, volume-selected, adjusted, or another construction; do not assume.
4. Quantify the effect of roll boundaries on daily returns and all dependent features/targets. Distinguish investable futures P&L (including roll/curve effects) from a same-contract price return. Do not blanket-mask genuine macro shocks.
5. Choose and document an instrument-specific policy: validated contract-level reconstruction; explicit roll-boundary/roll-yield feature with price-return continuity treatment; retain raw series only with a clearly stated limitation; or exclude a series if it cannot support the research question. No arbitrary additive/back adjustment without contract-level evidence.
6. Encode the final rule in processing config/code and regression tests; preserve raw SQLite. Re-run processing and decision-panel builds, then review reports and exact coverage/continuity changes.
7. Only after Brent, Gold and Copper each have an explicit accepted disposition, return to EDA design.

First external checks already indicate Brent 2026-03-31/2026-04-01 is a front-contract transition across a large calendar spread, while Gold 2026-01-30 and Copper July 2025 extremes are genuine event-driven market moves. These are preliminary case classifications, not audit closure. User runs local tests/builds; do not claim runtime success without their logs or pushed artifacts.

### Roll-screen implementation and immediate run (2026-12-10)

Implementation committed:
- `scripts/global_macro_research/commodity_roll_audit.py`
- `scripts/global_macro_research/tests/test_commodity_roll_audit.py`
- Entry-point documentation in `scripts/global_macro_research/downloads/README.md`

Run from repo root:

```powershell
python -m unittest scripts.global_macro_research.tests.test_commodity_roll_audit -v
if ($LASTEXITCODE -eq 0) { python scripts/global_macro_research/commodity_roll_audit.py }
```

Then push `docs/research/global_macro_trading/reports/commodity_roll_audit.md`. JSON remains in ignored `data/gm_dataset/commodity_roll_audit.json`. This is a read-only screen, not final roll classification. Review all candidate events and monthly patterns with external dated-contract evidence before changing processing policy. EDA remains paused. Agent has not run the local test suite or script.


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


## 2026-12-10 — Active sprint: Stage 4 EDA

Commodity sensitivity report reviewed; user approved stopping further processing and moving to EDA. Canonical decision and limitations are recorded in `docs/research/global_macro_trading/JOURNAL.md`.

Do not continue commodity roll reconstruction or unrelated data/calendar audits in this cycle. Use the accepted processed dataset and decision panel as-is. Brent/Gold/Copper are descriptive-only under `UNVALIDATED_VENDOR_ROLL`; no predictive or executable futures-P&L claims.

First EDA deliverable:
1. Coverage, statuses, observation ages and usable sample sizes by instrument.
2. Return/change distributions and tails; rates/yields represented as changes in bps.
3. Cross-asset dependence on exact matching feature interval start/end dates, with overlap N.
4. Rolling volatility and dependence across broad historical periods, with minimum sample disclosure.
5. Exploratory lead/lag candidate map, explicitly descriptive and not significance-tested.

Keep BTC/ETH Monday Friday-to-Sunday weekend return separate from ordinary daily return. Keep CNYRUBF/IMOEXF volume-only and exclude them from price-return analysis. Keep raw/processed SQLite immutable. Write human report under `docs/research/global_macro_trading/reports/`, machine outputs under `data/`. No predictive significance claims, multiple-testing claims, parameter optimization, strategy ranking or backtest in this stage. Convert economically plausible findings into explicit Stage 5 hypotheses only after EDA review.
