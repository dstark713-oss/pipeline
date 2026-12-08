# Processed Global Macro Dataset

- Generated UTC: 2026-12-08T20:11:26.233188+00:00
- Processing version: 2026-12-09-fast-pass-v1
- Raw rows read: 112,281
- Processed SQLite: C:\Users\Danil\Desktop\pipeline\data\gm_dataset\global_macro_processed.sqlite
- Sample upper bound: 2026-12-01 inclusive
- Source inventory fingerprint: 49582c3549e38b221606f5a3261151bdc7ce025ca7f104fd9f95a4f58338876f

## Row disposition

| Instrument | Usable | Masked | Excluded |
| --- | ---: | ---: | ---: |
| BRENT_FUT_YAHOO | 4746 | 69 | 61 |
| BTCUSDT_SPOT | 4459 | 0 | 5 |
| CNYRUBF | 1166 | 0 | 7 |
| CNYRUB_TOM | 3421 | 0 | 11 |
| COPPER_FUT_YAHOO | 6293 | 300 | 82 |
| DXY | 9406 | 0 | 1978 |
| ETHUSDT_SPOT | 3310 | 0 | 5 |
| GOLD_FUT_YAHOO | 3750 | 0 | 2925 |
| IMOEX | 7254 | 14 | 62 |
| IMOEXF | 773 | 0 | 9 |
| NASDAQ100_INDEX | 9297 | 0 | 3 |
| RGBI | 5908 | 49 | 84 |
| SP500_INDEX | 9297 | 0 | 3 |
| US10Y | 9266 | 0 | 34 |
| US13W | 9257 | 9 | 34 |
| US5Y | 9266 | 0 | 34 |
| VIX | 9300 | 0 | 334 |

## Processing rules

- Raw SQLite was opened read-only; no raw rows were changed.
- No prices were forward-filled, interpolated, or synthesized.
- BTC/ETH weekend observations are retained.
- Non-crypto weekend observations are excluded from the ordinary daily series, except the official MOEX working Saturday 2025-11-01.
- Other MOEX weekend events remain in raw history and are excluded from ordinary daily-close features.
- Gold processed history starts 2012-01-01; Brent and Copper use the approved anomaly masks.
- Invalid OHLC rows and the approved US13W/Copper anomalies are fully masked.
- Yield changes are represented in basis points; yield levels are not converted into asset returns.
- Returns are close changes versus the previous usable observation, with calendar gap recorded. Masked observations break the return chain.

This is a conservative first-pass processing output, not a calendar certification or a research result.
