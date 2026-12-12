# Claude C1 — daily cross-market association results

**Status:** generated report; local user run and review required.

## Protocol

- Time-series Spearman association; no ML and no threshold/trading rule.
- Features use the latest observation strictly before each decision date.
- H1/H5 are primary; H20 is secondary.
- Circular moving-block bootstrap: 9,999 repetitions, 40 consecutive target observations; base seed 29, per-test seed = base + horizon + predictor-ID length.
- 95% intervals are percentile intervals; two-sided p-values use the centered bootstrap distribution with a plus-one correction.
- Holm correction across the fixed six-test H1/H5 family.
- Full-sample association is descriptive, not causal and not proof of incremental OOS value.

## Primary H1/H5 family

| Predictor → target | H | N | Spearman ρ | 95% block CI | raw p | Holm p | median predictor age (days) |
|---|---:|---:|---:|---:|---:|---:|---:|
| SP500_INDEX → IMOEX | H1 | 7193 | 0.1522 | [0.1237, 0.1800] | 0.0001 | 0.0006 | 1.0 |
| SP500_INDEX → IMOEX | H5 | 6957 | 0.0581 | [0.0351, 0.0803] | 0.0001 | 0.0006 | 1.0 |
| VIX → IMOEX | H1 | 6952 | -0.1466 | [-0.1730, -0.1204] | 0.0001 | 0.0006 | 1.0 |
| VIX → IMOEX | H5 | 6725 | -0.0578 | [-0.0794, -0.0361] | 0.0001 | 0.0006 | 1.0 |
| CNYRUB_TOM → RGBI | H1 | 3381 | -0.1679 | [-0.2112, -0.1232] | 0.0001 | 0.0006 | 1.0 |
| CNYRUB_TOM → RGBI | H5 | 3246 | -0.0718 | [-0.1072, -0.0359] | 0.0002 | 0.0006 | 1.0 |

## Secondary H20

| Predictor → target | N | Spearman ρ | 95% block CI | raw p (descriptive) |
|---|---:|---:|---:|---:|
| SP500_INDEX → IMOEX | 6337 | 0.0217 | [-0.0011, 0.0439] | 0.0585 |
| VIX → IMOEX | 6129 | -0.0243 | [-0.0460, -0.0029] | 0.0285 |
| CNYRUB_TOM → RGBI | 3079 | -0.0919 | [-0.1297, -0.0534] | 0.0001 |

## Own-history association diagnostics (non-confirmatory)

These descriptive ICs use the target instrument's latest return and trailing cumulative returns. They are outside the six-test external-predictor family and do not test incremental value.

| Target | Own feature | H | N | Spearman ρ |
|---|---|---:|---:|---:|
| IMOEX | own_return_1 | H1 | 7132 | 0.0578 |
| IMOEX | own_return_1 | H5 | 6908 | 0.0134 |
| IMOEX | own_return_1 | H20 | 6300 | 0.0302 |
| IMOEX | own_return_5 | H1 | 6908 | 0.0160 |
| IMOEX | own_return_5 | H5 | 6726 | 0.0232 |
| IMOEX | own_return_5 | H20 | 6158 | 0.0484 |
| IMOEX | own_return_20 | H1 | 6300 | 0.0319 |
| IMOEX | own_return_20 | H5 | 6158 | 0.0315 |
| IMOEX | own_return_20 | H20 | 5713 | 0.0420 |
| RGBI | own_return_1 | H1 | 5716 | 0.2175 |
| RGBI | own_return_1 | H5 | 5408 | 0.1363 |
| RGBI | own_return_1 | H20 | 4839 | 0.1217 |
| RGBI | own_return_5 | H1 | 5408 | 0.1363 |
| RGBI | own_return_5 | H5 | 5210 | 0.1107 |
| RGBI | own_return_5 | H20 | 4731 | 0.1484 |
| RGBI | own_return_20 | H1 | 4839 | 0.1032 |
| RGBI | own_return_20 | H5 | 4731 | 0.1055 |
| RGBI | own_return_20 | H20 | 4403 | 0.1558 |

## Temporal stability

Generated 453 diagnostic rows: calendar-year, expanding-prefix and latest rolling-5Y estimates. Diagnostics are not additional confirmatory tests.
See temporal_stability.csv.

## Provenance and limitations

- Processing version: 2026-12-09-fast-pass-v4.
- Source inventory fingerprint: 49582c3549e38b221606f5a3261151bdc7ce025ca7f104fd9f95a4f58338876f.
- Sample upper bound: 2026-12-01.
- Only IMOEX, RGBI, SP500_INDEX, VIX and CNYRUB_TOM were loaded.
- H5/H20 future targets overlap; uncertainty uses contiguous time blocks, not IID row resampling.
- Predictor source dates and age are retained in c1_panel.csv; no arbitrary stale-value cutoff was applied.
- Spearman detects monotonic association only. No causal mechanism or incremental value beyond own-market history is established.
- Stage B Ridge is not run; it requires review of Stage A and a separate frozen design.
