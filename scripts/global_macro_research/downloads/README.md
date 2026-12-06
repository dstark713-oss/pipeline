# Global macro research: downloads

Initial historical daily-candle loader for the global macro trading research program.

## Layout and data isolation

Code: `scripts/global_macro_research/downloads/`

Data (ignored by Git): `data/gm_dataset/global_macro.sqlite`

Coverage report: `data/gm_dataset/coverage_report.json`

This database is independent of the existing Russian-equity dataset. The downloader does not read, write, or migrate the stock dataset.

## Run

From the repository root:

```powershell
pip install yfinance
python scripts/global_macro_research/downloads/run.py
```

Optional examples:

```powershell
python scripts/global_macro_research/downloads/run.py --source moex
python scripts/global_macro_research/downloads/run.py --source yahoo
python scripts/global_macro_research/downloads/run.py --source crypto
python scripts/global_macro_research/downloads/run.py --instrument BTCUSDT_SPOT --instrument ETHUSDT_SPOT
python scripts/global_macro_research/downloads/run.py --from-date 2017-01-01 --till-date 2026-12-07
```

The default start is 1990-01-01 and the end is the current local date. Each source returns only the dates it actually has. No synthetic bars or forward-fills are created.

## Sources and series

### MOEX ISS candles

Daily candles use the ISS `candles.json` endpoints with `interval=24`, date bounds and offset pagination. The loader does not use the ISS `/history` trade-results namespace.

- `CNYRUB_TOM`: currency / SELT / CETS.
- `IMOEX`, `RGBI`: stock / index.
- `CNYRUBF`, `IMOEXF`: futures / FORTS / RFUD, separate volume-proxy series.

For CNYRUB_TOM and IMOEX, volume and turnover are explicitly stored as SQL NULL. Futures proxies are not price-spliced into the underlying spot/index series. The coverage report preserves their distinct identities and observed start dates. Whether the proxies track the respective underlying closely enough must be evaluated later, on the overlap.

If a MOEX board, security or historical candle endpoint is unavailable under the public ISS access level, the run records an error for that instrument. It does not silently substitute another endpoint or claim that coverage is complete.

### Crypto via Yahoo Finance

- Bitcoin: `BTC-USD`, stored under the existing SQL instrument ID `BTCUSDT_SPOT`.
- Ether: `ETH-USD`, stored under the existing SQL instrument ID `ETHUSDT_SPOT`.

Yahoo is the sole source for these historical crypto series. The existing instrument IDs are intentionally preserved so the next run UPSERTS Yahoo candles over the Bybit candles already stored from 2021 onward, while adding Yahoo's earlier history. Matching instrument/timeframe/timestamp rows are replaced in place; no duplicate parallel crypto series are created. The source metadata is updated from `bybit` to `yahoo`.

Run only the crypto replacement with:

```powershell
python scripts/global_macro_research/downloads/run.py --source crypto
```

### Yahoo Finance via yfinance

- Cash index series: `^GSPC` (S&P 500), `^NDX` (Nasdaq-100).
- Context series: `^TNX`, `^FVX`, `^IRX`, `DX-Y.NYB`, `^VIX`.

The commodity instruments are intentionally loaded as Yahoo futures series, not mislabelled as spot: `BZ=F` (Brent), `GC=F` (Gold) and `HG=F` (Copper). They are stored separately with `series_role=futures_vendor_series`; Yahoo vendor/continuous construction is accepted as-is for this first download. No local quarterly-contract roll adjustment or splice is performed. During the later data audit, inspect quarterly-contract seams and price discontinuities; correct only specific demonstrated issues. Futures volume is retained where Yahoo supplies it. Yield index symbols are retained in the form returned by Yahoo; ^TNX, ^FVX and ^IRX are conventionally quoted as yield multiplied by ten.

The loader requests unadjusted daily OHLC and keeps Yahoo's returned row payload, including corporate-action fields where present. A candle dated on or after the machine's current date is flagged as potentially partial; it is not silently treated as a completed session. Current-session forcing is an updater requirement and is deliberately deferred.

## SQL schema

- `instruments`: source and instrument metadata.
- `candles`: normalized daily OHLCV, source payload, fetch timestamp. Unique key: instrument + timeframe + candle timestamp.
- `download_runs`: per-instrument status, coverage and error history.

Repeated runs upsert matching candle keys and are safe to resume. They also refresh the requested date range, so corrected vendor candles replace earlier values while the original request payload remains stored for the latest fetched version.

## First-run boundary

This tool only downloads and records history plus a compact coverage report. It does not perform EDA, feature construction, hypothesis tests, trading logic or backtests. It does not implement a scheduled updater or Yahoo current-session refresh.

## Tests

Run the isolated storage/schema tests with:

```powershell
python -m unittest discover -s scripts/global_macro_research/downloads/tests -v
```
