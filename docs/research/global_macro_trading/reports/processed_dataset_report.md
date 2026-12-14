# Processed Global Macro Dataset

- Generated UTC: 2026-12-14T10:25:12.814182+00:00
- Processing version: 2026-12-14-mox-working-saturday-v5
- Raw rows read: 112,219
- Processed SQLite: C:\Users\Danil\Desktop\pipeline\data\gm_dataset\global_macro_processed.sqlite
- Sample upper bound: 2026-12-01 inclusive
- Source inventory fingerprint: 49582c3549e38b221606f5a3261151bdc7ce025ca7f104fd9f95a4f58338876f

## Row disposition

| Instrument | Usable | Masked | Excluded |
| --- | ---: | ---: | ---: |
| BRENT_FUT_YAHOO | 4746 | 69 | 58 |
| BTCUSDT_SPOT | 4459 | 0 | 0 |
| CNYRUBF | 1169 | 0 | 0 |
| CNYRUB_TOM | 3429 | 0 | 0 |
| COPPER_FUT_YAHOO | 6293 | 300 | 79 |
| DXY | 9406 | 0 | 1974 |
| ETHUSDT_SPOT | 3310 | 0 | 0 |
| GOLD_FUT_YAHOO | 3750 | 0 | 2922 |
| IMOEX | 7262 | 14 | 49 |
| IMOEXF | 776 | 0 | 2 |
| NASDAQ100_INDEX | 9297 | 0 | 0 |
| RGBI | 5916 | 49 | 71 |
| SP500_INDEX | 9297 | 0 | 0 |
| US10Y | 9266 | 0 | 31 |
| US13W | 9257 | 9 | 31 |
| US5Y | 9266 | 0 | 31 |
| VIX | 9300 | 0 | 331 |

## Processing rules

- Raw SQLite was opened read-only; no raw rows were changed.
- Rows after the sample cutoff are not copied into the processed database.
- Raw source payloads are not copied; only SHA-256 fingerprints are retained.
- No prices were forward-filled, interpolated, or synthesized.
- BTC/ETH weekend observations are retained.
- Non-crypto weekend observations are excluded from the ordinary daily series, except registered official MOEX working Saturdays: 2016-02-20, 2018-04-28, 2018-06-09, 2018-12-29, 2021-02-20, 2024-04-27, 2024-11-02, 2024-12-28 and 2025-11-01.
- Other MOEX weekend events remain in raw history and are excluded from ordinary daily-close features.
- Gold processed history starts 2012-01-01; Brent and Copper use the approved anomaly masks.
- Invalid OHLC rows and the approved US13W/Copper anomalies are fully masked.
- Yield changes are represented in basis points; yield levels are not converted into asset returns.
- CNYRUBF and IMOEXF retain separate volume/turnover observations; no close-price returns are derived for these volume-proxy series.
- Returns/changes retain their exact prior-close date and calendar gap. Masked rows, partial bars, empty placeholders and excluded MOEX weekend-labelled events break continuity; ordinary non-trading weekend closures do not.

This is a conservative first-pass processing output, not a calendar certification or a research result.
