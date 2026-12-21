# H6 Shared Market State — M0 Observable Baseline

- Generated UTC: 2026-12-21T10:46:09.068190+00:00
- Decision dates: 13,484
- Raw coordinate columns: 216
- Complete raw input dates H5: 2,757
- Complete raw input dates H20: 2,658
- Complete raw input dates across all target windows (strict diagnostic): 2,471
- Processed version: 2026-12-14-mox-working-saturday-v5
- Decision rule: 00:05 UTC on D; features use only observations dated before D

## Coverage by market blocks

- H1: mean 4.405 of 8 blocks available.
- H5: mean 4.240 of 8 blocks available.
- H20: mean 3.936 of 8 blocks available.
- H60: mean 3.634 of 8 blocks available.

## Coordinate coverage by instrument

| Instrument | Fresh / closed | Unverified | No prior | Other freshness | H5 OK | H5 short history | H5 continuity gap | H5 other | H20 OK | H20 short history | H20 continuity gap | H20 other |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| IMOEX | 10,089 | 574 | 2,821 | 0 | 9,752 | 7 | 330 | 3,395 | 9,062 | 28 | 999 | 3,395 |
| RGBI | 8,177 | 561 | 4,746 | 0 | 7,657 | 7 | 513 | 5,307 | 7,014 | 28 | 1,135 | 5,307 |
| CNYRUB_TOM | 4,788 | 191 | 8,505 | 0 | 4,781 | 7 | 0 | 8,696 | 4,764 | 24 | 0 | 8,696 |
| SP500_INDEX | 13,017 | 466 | 1 | 0 | 13,010 | 7 | 0 | 467 | 12,989 | 28 | 0 | 467 |
| NASDAQ100_INDEX | 13,017 | 466 | 1 | 0 | 13,010 | 7 | 0 | 467 | 12,989 | 28 | 0 | 467 |
| BTCUSDT_SPOT | 4,459 | 0 | 9,025 | 0 | 4,454 | 5 | 0 | 9,025 | 4,439 | 20 | 0 | 9,025 |
| ETHUSDT_SPOT | 3,310 | 0 | 10,174 | 0 | 3,305 | 5 | 0 | 10,174 | 3,290 | 20 | 0 | 10,174 |
| BRENT_FUT_YAHOO | 6,658 | 407 | 6,419 | 0 | 6,100 | 7 | 551 | 6,826 | 5,213 | 28 | 1,417 | 6,826 |
| GOLD_FUT_YAHOO | 5,254 | 193 | 8,037 | 0 | 5,205 | 7 | 42 | 8,230 | 5,064 | 28 | 162 | 8,230 |
| COPPER_FUT_YAHOO | 8,811 | 779 | 3,894 | 0 | 7,360 | 7 | 1,444 | 4,673 | 5,682 | 28 | 3,101 | 4,673 |
| DXY | 13,166 | 318 | 0 | 0 | 12,850 | 7 | 309 | 318 | 12,066 | 28 | 1,072 | 318 |
| US10Y | 12,982 | 501 | 1 | 0 | 12,758 | 7 | 217 | 502 | 12,099 | 28 | 855 | 502 |
| US5Y | 12,982 | 501 | 1 | 0 | 12,758 | 7 | 217 | 502 | 12,099 | 28 | 855 | 502 |
| US13W | 12,969 | 514 | 1 | 0 | 12,738 | 7 | 224 | 515 | 12,060 | 28 | 881 | 515 |

Coverage counts are raw non-missing coordinates; they do not imply model eligibility.

## Freshness and provenance

Freshness uses only the canonical decision-panel calendar. A stale input is admitted only when every intervening date is explicitly marked CLOSED_WEEKEND. Unknown weekday closures and missing calendar evidence are FRESHNESS_UNVERIFIED and are not imputed. The H5/H20 complete-vector counts require all ten target coordinates at that horizon plus all macro context coordinates; the all-window count is a deliberately strict diagnostic.

Brent, Gold and Copper retain VENDOR_CONTINUOUS_ASSUMPTION. Their values are not interpreted as verified same-contract futures returns.

BTC/ETH Friday-to-Sunday log returns are retained as separate auxiliary coordinates and are not silently merged into ordinary daily cumulative windows.

## Scaling and downstream use

M0 writes raw PIT coordinates only. No full-sample median/IQR scaling is performed. The train-only scaler in coordinates.py must be fitted separately inside each outer fold.

No PCA, GMM, HMM, inference, OOS model fit or Selector promotion is performed.
