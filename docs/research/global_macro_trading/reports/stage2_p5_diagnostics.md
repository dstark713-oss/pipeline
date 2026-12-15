# P5 diagnostic audit — NASDAQ100 / S&P500

**Purpose:** inspect the already-declared P5 survivor. This is diagnostic only: it does not change the frozen hypothesis, pair family, 60/20 construction, circular-shift null, p-values, or verdict rules.

## 1. Reproduction checks

- PASS: observed slope reproduces report
- PASS: all 9999 null rows present
- PASS: all 9999 replication ids unique and complete
- PASS: all null slopes finite
- PASS: raw p value reproduces report
- PASS: holm p value reproduces report
- PASS: shift offsets present and parseable

- Blocks in CSV: 116; reported blocks: 116.
- Recomputed observed slope: 0.599308857551; report: 0.599308857551; delta: -0.000.
- Null rows: 9999; unique replication IDs: 9999; finite null slopes: 9999.
- Recomputed raw p: 0.000300; report: 0.000300.
- Recomputed Holm p across fixed seven-pair family: 0.002100; report: 0.002100.
- Offset records with non-empty values: 9999; parsed segment-offset tokens: 9999; malformed/minimum-shift violations: 0.

## 2. Null distribution

- Mean: 0.005336
- SD: 0.171717
- Quantiles 1/5/50/95/99%: -0.393203 / -0.274048 / 0.005672 / 0.287209 / 0.402162
- Observed slope minus null mean: 0.593973
- Null valid-block count min/median/max: 115.0 / 115.0 / 116.0

## 3. Observed block relationship

- Pearson(feature z, target z): 0.512061
- Spearman(feature z, target z): 0.505786
- OLS R-squared (descriptive): 0.262207
- Feature Fisher-z range: 0.611914 to 2.660478
- Target Fisher-z range: 0.555258 to 2.811909
- Raw feature correlation range: 0.545473 to 0.990271
- Raw target correlation range: 0.504450 to 0.992804

## 4. Chronological stability (descriptive only)

These slices are not new hypothesis tests. No slice-specific p-values are calculated and they do not alter the P5 verdict.

| Slice | N | Target-end range | Beta | Pearson | Spearman |
|---|---:|---|---:|---:|---:|
| first chronological half | 58 | 1990-04-26 00:00:00 to 2008-05-29 00:00:00 | 0.517911 | 0.447629 | 0.443785 |
| second chronological half | 58 | 2008-09-22 00:00:00 to 2026-11-06 00:00:00 | 0.150192 | 0.119838 | 0.125473 |
| chronological third 1 | 39 | 1990-04-26 00:00:00 to 2002-05-15 00:00:00 | 0.467202 | 0.355760 | 0.368826 |
| chronological third 2 | 39 | 2002-09-09 00:00:00 to 2014-10-06 00:00:00 | 0.354380 | 0.247285 | 0.157895 |
| chronological third 3 | 38 | 2015-01-30 00:00:00 to 2026-11-06 00:00:00 | 0.139727 | 0.113072 | 0.151329 |

## 5. Single-block influence

- Leave-one-block-out beta range: 0.566193 to 0.693683.
- Leave-one-block-out slopes remaining positive: 116/116.
- Largest absolute leave-one-out beta change: 0.094374.
- Block with largest leave-one-out influence: target_end=2025-07-31, segment=0, block_no=111.
- Highest leverage block: target_end=2025-07-31, leverage=0.098519.
- Largest absolute residual block: target_end=2025-07-31, residual=-1.155891.

## 6. Interpretation guardrails

- This report checks internal consistency and describes concentration/influence; it does not create a new confirmatory family.
- Chronological halves/thirds and leave-one-block-out results are diagnostics, not independent OOS tests. They must not be used to retune windows, pairs, or the null.
- A clean diagnostic supports confidence in the reported calculation, not causality, economic value, tradability, or future stability.
- Offset records are syntax-checked only. The script does not independently reconstruct the original SQLite intervals or re-run 9,999 shifts.

## 7. Overall diagnostic status

**PASS** — all reproducibility checks matched.
