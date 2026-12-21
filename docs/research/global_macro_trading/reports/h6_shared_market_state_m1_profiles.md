# H6 M1 — conditional profile artifacts

- Purged train profiles: 21,400
- Train descriptive period rows: 56,490
- OOS period support rows: 800
- Train profiles use posterior weights from the fold fit and only targets whose end date is strictly before the first OOS decision date.
- Training profile inputs are deduplicated by instrument-specific source-close anchor, retaining the latest decision snapshot for a repeated anchor.
- OOS period ESS is computed from OOS posterior weights on observations with an available realized target in that period. It is not replaced by train posterior ESS or raw row count.
- Period support passes at Kish ESS >= 60. These rows are descriptive support diagnostics, not confirmatory inference or a local survival verdict.
- No HAC joint tests, Holm adjustment, period direction-consistency gate, 2024 degradation test or family SURVIVED/KILLED verdict is calculated here.
- Weighted quantiles use the inverse weighted empirical CDF. Uncertainty intervals are deferred to the registered HAC inference layer; no iid standard errors are substituted for overlapping-horizon returns.

## OOS period support by branch

| Branch | K | Period cells | ESS pass |
|---|---:|---:|---:|
| M1-A | 2 | 160 | 160 |
| M1-A | 3 | 240 | 200 |
| M1-B | 2 | 160 | 160 |
| M1-B | 3 | 240 | 239 |
