# Global macro research: downloads and data audit

Initial historical daily-candle loader and read-only audit for the global macro trading research program.

## Layout and data isolation

Code: scripts/global_macro_research/downloads/

Data (ignored by Git): data/gm_dataset/global_macro.sqlite

Coverage report: data/gm_dataset/coverage_report.json

Audit reports (local, not committed): data/gm_dataset/audit_report.md and audit_report.json.

Detailed diagnostic report (human-readable, committed after user review): docs/research/global_macro_trading/reports/data_quality_diagnostics.md. Raw SQLite remains local under data/gm_dataset/.

This database is independent of the existing Russian-equity dataset. The downloader and auditor do not read, write, or migrate the stock dataset.

## Run the audit

Run from the repository root after the historical download has completed:

    python scripts/global_macro_research/downloads/audit.py

Optional database/output paths:

    python scripts/global_macro_research/downloads/audit.py --db-path data/gm_dataset/global_macro.sqlite --output-dir data/gm_dataset

The auditor opens SQLite in read-only mode. It does not repair, delete, forward-fill, resample or otherwise mutate candles. It writes:
- audit_report.md: human-readable summary.
- audit_report.json: full machine-readable diagnostics.

Exit code is 0 for PASS/PASS_WITH_WARNINGS and 2 for BLOCKED.

## Focused second-pass diagnostics

After reviewing the initial audit, run:

    python scripts/global_macro_research/downloads/diagnose.py

Optional paths:

    python scripts/global_macro_research/downloads/diagnose.py --db-path data/gm_dataset/global_macro.sqlite --output docs/research/global_macro_trading/reports/data_quality_diagnostics.md

The script is strictly read-only and writes a human-readable Markdown report into docs/research/global_macro_trading/reports/. It includes complete source_payload and candle_end for OHLC-bound violations, all commodity-futures NULL OHLC rows, grouped DXY NULL payload signatures plus every non-Sunday NULL date, NULL OHLC rows for US10Y/US5Y/US13W/VIX, compressed candidate missing weekdays for commodity futures and DXY, all MOEX weekend observations with source payload, US13W non-positive observations, partial rows and corrected BTC/ETH weekend coverage, and robust close-return discontinuity candidates for Yahoo commodity continuous series. Discontinuity flags are review candidates, not proof of a roll; pairs touching NULL or OHLC-invalid rows are skipped, so the report never bridges a masked close. The user does not need to inspect machine-readable JSON.

## MOEX session and calendar diagnostics

After the general detailed diagnostics, run:

    python scripts/global_macro_research/downloads/moex_sessions.py

Optional paths:

    python scripts/global_macro_research/downloads/moex_sessions.py --db-path data/gm_dataset/global_macro.sqlite --output docs/research/global_macro_trading/reports/moex_session_diagnostics.md

This separate read-only report inventories weekend-labelled observations for all five MOEX instruments, classifies IMOEX rows against the approved 2025/2026 session-regime boundaries, surfaces source-payload identity fields, proposes (but does not certify) the next observed weekday mapping for all-session IMOEX weekend events from 2026-09-26, lists partial proxy rows and compresses candidate weekday gaps. It does not infer an instrument's identity from OHLC values, download an exchange calendar, or modify SQLite. The official 2025-11-01 working Saturday is classified as a regular session (not an additional weekend session); the IMOEX close is cross-checked against the Bank of Russia daily index table.

Tests:

    python -m unittest discover -s scripts/global_macro_research/downloads/tests -v

## Audit scope

- Database/schema integrity, expected 17-instrument universe, metadata, duplicate keys and timeframe inventory.
- Per-series coverage, timestamps, OHLC bounds, NULL/zero/negative values, volume and partial-row diagnostics.
- Robust close-to-close return outlier candidates using an 8-MAD threshold, scaled by elapsed calendar days; these are review flags, not automatic data deletions.
- Latest download-run status per instrument and unexpected timeframes.
- Weekend observations and candidate missing weekdays.
- Crypto 24/7 calendar gaps and whether Saturday/Sunday dates are present before observed Monday market sessions.
- Cross-series calendar diagnostics and known limits of daily-bar synchronization.

Weekday gaps are candidates, not automatically confirmed missing sessions. The audit does not load authoritative exchange holiday/special-session calendars, so it must not classify every absent weekday as a data defect.

## Temporal assumptions and downstream contract

Different daily candle boundaries/close times for MOEX, US cash indices and crypto are an accepted limitation of free daily history. The auditor does not require same-date bars to be simultaneous and does not infer exact close times where source metadata does not preserve them.

- Keep raw BTC/ETH Saturday and Sunday candles.
- Build decision rows on the calendar of the market being evaluated/traded.
- For a Monday decision, weekend crypto movement may be represented as the cumulative return from Friday close to the latest fully completed weekend candle.
- Apply an explicit point-in-time availability cutoff. A candle's calendar date alone does not prove that its close was known at the decision time.
- Do not create synthetic bars or zero returns for closed markets.
- Daily close-time mismatch is an explicitly accepted first-cycle approximation to preserve historical depth; it is not an audit blocker. Preserve timestamps and disclose the assumption. Later quantify the effect with a timing-lag correction/sensitivity analysis. Do not demand intraday data at this stage.

The current Yahoo adapter converts timezone-aware daily index labels to UTC before storage and does not preserve original exchange timezone/session-close metadata in dedicated columns. MOEX candle begin/end values are stored as returned by ISS. Exact time semantics must be confirmed before designing any point-in-time join.

## Sources and series

### MOEX ISS candles

Daily candles use the ISS candles.json endpoints with interval=24, date bounds and offset pagination. The loader does not use the ISS /history trade-results namespace.

- CNYRUB_TOM: currency / SELT / CETS.
- IMOEX, RGBI: stock / index.
- CNYRUBF, IMOEXF: futures / FORTS / RFUD, separate volume-proxy series.

For CNYRUB_TOM and IMOEX, volume and turnover are explicitly stored as SQL NULL. Futures proxies are not price-spliced into the underlying spot/index series.

### Crypto via Yahoo Finance

- Bitcoin: BTC-USD, stored under SQL ID BTCUSDT_SPOT.
- Ether: ETH-USD, stored under SQL ID ETHUSDT_SPOT.

Yahoo is the configured source for new crypto observations. Incremental refreshes use timestamp-keyed UPSERTs and preserve existing SQL history; rows Yahoo does not return are not deleted.

Run a bounded crypto refresh (or a full historical backfill by widening the dates):

    python scripts/global_macro_research/downloads/run.py --source crypto

### Yahoo Finance via yfinance

- Cash index series: ^GSPC (S&P 500), ^NDX (Nasdaq-100).
- Context series: ^TNX, ^FVX, ^IRX, DX-Y.NYB, ^VIX.
- Vendor futures series: BZ=F (Brent), GC=F (Gold), HG=F (Copper).

Commodity futures are retained as vendor series; no local quarterly-contract roll adjustment is performed. Yield index symbols are retained in the form returned by Yahoo; ^TNX, ^FVX and ^IRX are conventionally quoted as yield multiplied by ten. Treat them as yield levels, not ordinary asset prices; use absolute changes in percentage points or basis points rather than percentage returns.

## Incremental refresh\n\nThe downloader accepts bounded date windows and UPSERTs by `(instrument_id, timeframe, candle_time)`. A rolling overlap can be refreshed without deleting older observations. For Yahoo, the downloader requests through tomorrow because `end` is exclusive; yfinance routes an end timestamp still in the future through a direct request rather than the completed-range cache. This asks Yahoo for the current daily bar but does not guarantee that Yahoo has published it yet. Current-date rows are marked `is_partial=1` in raw SQL. For MOEX, ISS daily `candles` are used for CNYRUB_TOM, IMOEX and RGBI; the current date is likewise marked partial.\n\nDo not treat partial rows as completed daily closes. The historical processor excludes them from usable observations and breaks continuity as configured. The Futures Psycho working refresh builds into separate `global_macro_working_processed.sqlite` and `spot_proxy_panel_working.parquet` outputs; it does not overwrite the frozen historical processed database or research Parquet.\n\n## SQL schema

- instruments: source and instrument metadata.
- candles: normalized daily OHLCV, source payload, fetch timestamp. Unique key: instrument + timeframe + candle timestamp.
- download_runs: per-instrument status, coverage and error history.

## Tests

    python -m unittest discover -s scripts/global_macro_research/downloads/tests -v


### MOEX session diagnostics

Run `python scripts/global_macro_research/downloads/moex_sessions.py` to inventory MOEX weekend-labelled rows and candidate weekday gaps. The report checks through yesterday by default, including trailing dates after the last stored candle; override with `--coverage-end YYYY-MM-DD` for a reproducible cutoff. Candidate gaps are not confirmed missing sessions until checked against instrument-specific official calendars. Stored `is_partial` flags are reported as ingestion metadata and are not recalculated by this read-only diagnostic.

## Commodity continuous-futures roll screen

After the raw history download and initial data-quality diagnostics, run the read-only roll screen from the repository root:

    python scripts/global_macro_research/commodity_roll_audit.py

Optional paths:

    python scripts/global_macro_research/commodity_roll_audit.py --db-path data/gm_dataset/global_macro.sqlite --output docs/research/global_macro_trading/reports/commodity_roll_audit.md --json-output data/gm_dataset/commodity_roll_audit.json

The script covers BRENT_FUT_YAHOO (BZ=F), GOLD_FUT_YAHOO (GC=F) and COPPER_FUT_YAHOO (HG=F) through 2026-12-01 inclusive. It screens the full daily history, robust 8-sigma return candidates, monthly boundary windows, volume spikes, close returns, previous-close-to-open gaps and intraday ranges. Invalid/missing OHLC rows break return continuity. The raw database is opened read-only; no price is adjusted, masked, interpolated or deleted.

The Markdown report is intended to be reviewed and committed. The JSON output stays under ignored data/. Monthly windows are mechanical review windows, not official expiry dates. A volume crossover or large return is not proof of a roll: final classification requires dated-contract identity or independent exchange/vendor evidence. This screen does not by itself close the roll-validation gate or authorize EDA.

Run its tests:

    python -m unittest scripts.global_macro_research.tests.test_commodity_roll_audit -v


## Commodity continuous-futures impact / sensitivity check

After building the processed dataset and decision panel, run the read-only sensitivity analysis:

    python -m unittest scripts.global_macro_research.tests.test_commodity_roll_sensitivity -v
    python scripts/global_macro_research/commodity_roll_sensitivity.py

Optional paths:

    python scripts/global_macro_research/commodity_roll_sensitivity.py --processed-db data/gm_dataset/global_macro_processed.sqlite --panel-db data/gm_dataset/global_macro_decision_panel.sqlite --report docs/research/global_macro_trading/reports/commodity_roll_sensitivity.md --json-output data/gm_dataset/commodity_roll_sensitivity.json

The report compares the unfiltered usable series with three separate stress samples: returns crossing a calendar-month boundary, robust 8-sigma outlier intervals, and their union. It quantifies daily-return distributions, exact-interval cross-asset correlations (including yield changes in bps), and H=1/5/20 forward-label sensitivity. A forward label is flagged if any component daily interval is in the selected stress set. These are deliberately conservative impact screens, not inferred roll dates and not production masks. Genuine event-driven market moves remain in the base sample. Both SQLite inputs are opened read-only. The JSON stays under ignored data/; commit the Markdown report after review.
