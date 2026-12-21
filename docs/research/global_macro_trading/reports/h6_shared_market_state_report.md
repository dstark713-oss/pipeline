# H6 Shared Market State — M0 Observable Baseline

- Generated UTC: 2026-12-21T10:17:33.042380+00:00
- Decision dates: 13,484
- Raw coordinate columns: 216
- Dates with complete raw input vector: 0
- Processed version: 2026-12-14-mox-working-saturday-v5
- Decision rule: 00:05 UTC on D; features use only observations dated before D

## Coverage by market blocks

- H1: mean 4.405 of 8 blocks available.
- H5: mean 4.240 of 8 blocks available.
- H20: mean 3.936 of 8 blocks available.
- H60: mean 3.634 of 8 blocks available.

## Freshness and provenance

Freshness uses only the canonical decision-panel calendar. A stale input is admitted only when every intervening date is explicitly marked CLOSED_WEEKEND. Unknown weekday closures and missing calendar evidence are FRESHNESS_UNVERIFIED and are not imputed.

Brent, Gold and Copper retain VENDOR_CONTINUOUS_ASSUMPTION. Their values are not interpreted as verified same-contract futures returns.

BTC/ETH Friday-to-Sunday log returns are retained as separate auxiliary coordinates and are not silently merged into ordinary daily cumulative windows.

## Scaling and downstream use

M0 writes raw PIT coordinates only. No full-sample median/IQR scaling is performed. The train-only scaler in coordinates.py must be fitted separately inside each outer fold.

No PCA, GMM, HMM, inference, OOS model fit or Selector promotion is performed.
