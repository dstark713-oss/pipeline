# Stage 2 / Batch 4 — P4 focused Data Gate

**Gate status: REVIEW_REQUIRED**

Read-only, hypothesis-specific readiness checks. Reuses Stage 0 processed data and the canonical decision panel; no broad audit, model fitting, hypothesis testing or data mutation.

## Scope

- IMOEX log returns; Brent log returns; CNY/RUB log returns; RGBI target/history only.
- S&P 500 and all other unapproved factors are excluded.
- Exact common source intervals are required; matching date labels alone is insufficient.
- Decision features use observations strictly before the decision date; maximum age is 3 calendar days.
- Nested expanding residual training minimum: 756 prior common source intervals.

## Lineage

- processing_version_match: PASS
- sample_upper_bound_match: PASS
- source_inventory_fingerprint_match: PASS

## Automatic checks

- processed_panel_lineage: PASS
- all_four_instruments_present: PASS
- common_source_intervals_exist: PASS
- fresh_matched_decisions_exist: PASS
- nested_residual_training_possible: PASS
- matched_h5_oos_coverage_exists: PASS
- rgbi_h20_coverage_exists: PASS

## Instrument coverage

| Instrument | Usable N | First | Last | Continuity breaks |
|---|---:|---|---|---:|
| IMOEX | 7262 | 1997-09-22 | 2026-12-01 | 52 |
| BRENT_FUT_YAHOO | 4746 | 2007-07-30 | 2026-12-01 | 93 |
| CNYRUB_TOM | 3429 | 2013-04-15 | 2026-12-01 | 0 |
| RGBI | 5916 | 2002-12-30 | 2026-12-01 | 89 |

## Exact source-interval coverage

- Common intervals: 3254
- First/last interval end: 2013-04-16 / 2026-12-01
- Definition: Exact equality of prior usable close date and current usable close date across IMOEX, Brent and CNY/RUB; continuity-segment transitions excluded.

## Matched decision and target coverage

- fresh_exact_interval_and_rgbi_history_n: 4536
- nested_residual_ready_n: 3420
- h5_valid_after_nested_residual_n: 3412
- h20_valid_after_nested_residual_n: 3392
- monthly_oos_folds_with_h5_after_756_train_and_purge_n: 91

### Monthly H5 OOS availability

| Month | Purged train N | Matched test N |
|---|---:|---:|
| 2018-10 | 761 | 31 |
| 2018-11 | 792 | 29 |
| 2018-12 | 823 | 31 |
| 2019-01 | 852 | 26 |
| 2019-02 | 878 | 27 |
| 2019-03 | 905 | 30 |
| 2019-04 | 935 | 29 |
| 2019-05 | 964 | 29 |
| 2019-06 | 996 | 30 |
| 2019-07 | 1023 | 31 |
| 2019-08 | 1054 | 31 |
| 2019-09 | 1086 | 29 |
| 2019-10 | 1114 | 31 |
| 2019-11 | 1145 | 29 |
| 2019-12 | 1175 | 31 |
| 2020-01 | 1204 | 29 |
| 2020-02 | 1236 | 27 |
| 2020-03 | 1260 | 30 |
| 2020-04 | 1291 | 29 |
| 2020-05 | 1320 | 28 |
| 2020-06 | 1349 | 29 |
| 2020-07 | 1376 | 30 |
| 2020-08 | 1409 | 31 |
| 2020-09 | 1438 | 29 |
| 2020-10 | 1467 | 31 |
| 2020-11 | 1499 | 30 |
| 2020-12 | 1528 | 30 |
| 2021-01 | 1558 | 28 |
| 2021-02 | 1586 | 27 |
| 2021-03 | 1611 | 30 |
| 2021-04 | 1643 | 29 |
| 2021-05 | 1674 | 30 |
| 2021-06 | 1702 | 29 |
| 2021-07 | 1731 | 30 |
| 2021-08 | 1762 | 31 |
| 2021-09 | 1792 | 29 |
| 2021-10 | 1821 | 31 |
| 2021-11 | 1852 | 30 |
| 2021-12 | 1882 | 30 |
| 2022-01 | 1912 | 28 |
| 2022-02 | 1940 | 27 |
| 2022-03 | 1964 | 7 |
| 2022-04 | 1974 | 29 |
| 2022-05 | 2004 | 26 |
| 2022-06 | 2030 | 28 |
| 2022-07 | 2057 | 30 |
| 2022-08 | 2087 | 31 |
| 2022-09 | 2118 | 29 |
| 2022-10 | 2149 | 31 |
| 2022-11 | 2178 | 29 |
| 2022-12 | 2207 | 30 |
| 2023-01 | 2239 | 29 |
| 2023-02 | 2266 | 27 |
| 2023-03 | 2293 | 31 |
| 2023-04 | 2326 | 29 |
| 2023-05 | 2353 | 29 |
| 2023-06 | 2383 | 28 |
| 2023-07 | 2412 | 31 |
| 2023-08 | 2441 | 31 |
| 2023-09 | 2472 | 29 |
| 2023-10 | 2502 | 31 |
| 2023-11 | 2532 | 30 |
| 2023-12 | 2562 | 30 |
| 2024-01 | 2593 | 28 |
| 2024-02 | 2620 | 27 |
| 2024-03 | 2647 | 30 |
| 2024-04 | 2677 | 29 |
| 2024-05 | 2707 | 30 |
| 2024-06 | 2739 | 30 |
| 2024-07 | 2766 | 31 |
| 2024-08 | 2797 | 31 |
| 2024-09 | 2829 | 29 |
| 2024-10 | 2857 | 31 |
| 2024-11 | 2888 | 29 |
| 2024-12 | 2918 | 31 |
| 2025-01 | 2948 | 29 |
| 2025-02 | 2979 | 27 |
| 2025-03 | 3006 | 31 |
| 2025-04 | 3035 | 29 |
| 2025-05 | 3064 | 28 |
| 2025-06 | 3095 | 28 |
| 2025-07 | 3120 | 31 |
| 2025-08 | 3151 | 31 |
| 2025-09 | 3182 | 29 |
| 2025-10 | 3211 | 31 |
| 2025-11 | 3244 | 30 |
| 2025-12 | 3272 | 31 |
| 2026-01 | 3302 | 27 |
| 2026-02 | 3331 | 26 |
| 2026-03 | 3355 | 31 |
| 2026-04 | 3387 | 18 |

### Exclusions by reason

- no_prior_common_source_interval: 8506
- stale_common_source_interval: 236
- stale_rgbi_observation: 1
- missing_rgbi_history: 205
- invalid_rgbi_h5: 8
- invalid_rgbi_h20: 28

## Decision

- REVIEW_REQUIRED means all automatic checks pass, but the owner must review monthly matched H5 OOS coverage. The frozen design does not specify a numeric minimum for adequacy.
- After review, the owner may manually change gate_status to PASS in the JSON only; do not alter automatic checks or the frozen design.
- BLOCKED means one or more automatic checks failed.
- The expanding residual, target models, bootstrap and OOS metrics have not been run.
- No empirical verdict is assigned by this gate.
