# C9.4 — Confirmatory Walk-Forward Report

- Generated UTC: 2026-12-23T20:49:13.567726+00:00
- Source component fingerprint: e370ff78c9b0f43396dcffdb0b23e006335c02fa06dc90efe3fa319be9b32e94
- Canonical decision-panel fingerprint: e370ff78c9b0f43396dcffdb0b23e006335c02fa06dc90efe3fa319be9b32e94
- C9.3 feature version: C9_FEATURE_FREEZE_2026-12-23_V1
- C9.3 feature DB fingerprint: aea16cf99fd3dbdfb4b4afe1972694834ca89e54783188466b1f4093e92926a9
- Implementation fingerprint: 8e9ec52dc034f72fd91aa1b6b7d7fc1ecb827f20136321daa62ee2ed926f97ec
- OOS prediction rows: 34,528
- Runtime seconds: 57.746
- Hyperparameter / feature search: PROHIBITED
- Fold scheme: monthly expanding; training labels purged by future_end_date < test-month start
- Minimum purged training observations: 756
- Preprocessing: RobustScaler median/IQR fit on training fold only
- Matched baseline: Level-1 Stage-4 own-return blocks and sigma_60 from the ten-feature Stage-2 pool; cross-security LOO and PIT-liquidity features are not defined for standalone macro targets
- Primary paired difference: baseline log loss minus C9 component log loss; positive favours C9
- Inference: Newey-West/Bartlett HAC with lag H-1 on canonical common-interval sequence positions (gaps are not compressed); Holm FWER 5% over fixed eight-cell family

## Matched baseline vectors

| Target | Stream | H | Feature count | Frozen baseline features |
|---|---|---:|---:|---|
| NASDAQ100_INDEX | FACTOR | H5 | 3 | RET_BLOCK_0_5; RET_BLOCK_20_60; SIGMA_60 |
| NASDAQ100_INDEX | FACTOR | H20 | 3 | RET_BLOCK_0_5; RET_BLOCK_20_60; SIGMA_60 |
| NASDAQ100_INDEX | RESIDUAL | H5 | 2 | RET_BLOCK_0_20; SIGMA_60 |
| NASDAQ100_INDEX | RESIDUAL | H20 | 2 | RET_BLOCK_0_20; SIGMA_60 |
| BTCUSDT_SPOT | FACTOR | H5 | 2 | RET_BLOCK_0_20; SIGMA_60 |
| BTCUSDT_SPOT | FACTOR | H20 | 2 | RET_BLOCK_0_60; SIGMA_60 |
| BTCUSDT_SPOT | RESIDUAL | H5 | 3 | RET_BLOCK_0_60; RET_BLOCK_60_120; SIGMA_60 |
| BTCUSDT_SPOT | RESIDUAL | H20 | 3 | RET_BLOCK_0_60; RET_BLOCK_60_120; SIGMA_60 |

## Cell results

| Target | Stream | H | OOS N | C9 Log Loss | Baseline Log Loss | Relative Improvement | C9 Brier | Base Brier | C9 AUC | Base AUC | HAC p | Holm p | Verdict |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| NASDAQ100_INDEX | FACTOR | H5 | 7664 | 0.684996 | 0.682924 | -0.00303517 | 0.245893 | 0.244805 | 0.497575 | 0.515205 | 0.176416 | 1 | KILLED |
| NASDAQ100_INDEX | FACTOR | H20 | 7649 | 0.668092 | 0.665898 | -0.00329489 | 0.237133 | 0.235116 | 0.453117 | 0.509495 | 0.719269 | 1 | KILLED |
| NASDAQ100_INDEX | RESIDUAL | H5 | 7664 | 0.693989 | 0.695689 | 0.00244342 | 0.250392 | 0.251161 | 0.481898 | 0.487423 | 0.348938 | 1 | KILLED |
| NASDAQ100_INDEX | RESIDUAL | H20 | 7649 | 0.700045 | 0.704086 | 0.00573941 | 0.253353 | 0.254936 | 0.474298 | 0.458929 | 0.449534 | 1 | KILLED |
| BTCUSDT_SPOT | FACTOR | H5 | 990 | 0.698889 | 0.694978 | -0.00562652 | 0.252791 | 0.25091 | 0.496232 | 0.454566 | 0.528971 | 1 | KILLED |
| BTCUSDT_SPOT | FACTOR | H20 | 961 | 0.754388 | 0.695099 | -0.0852953 | 0.278108 | 0.250939 | 0.375478 | 0.414348 | 0.0214545 | 0.171636 | KILLED |
| BTCUSDT_SPOT | RESIDUAL | H5 | 990 | 0.695923 | 0.699225 | 0.00472282 | 0.251376 | 0.253023 | 0.49983 | 0.46356 | 0.386954 | 1 | KILLED |
| BTCUSDT_SPOT | RESIDUAL | H20 | 961 | 0.703355 | 0.724854 | 0.029659 | 0.254903 | 0.265256 | 0.480565 | 0.417617 | 0.187604 | 1 | KILLED |

## Verdict reasons

- **NASDAQ100_INDEX / FACTOR / H5:** STATISTICAL_FAILURE:RELATIVE_LOG_LOSS_IMPROVEMENT_BELOW_2_PERCENT;STATISTICAL_FAILURE:HOLM_ADJUSTED_P_NOT_BELOW_0_05;STABILITY_FAILURE:FEWER_THAN_3_OF_4_BLOCKS_IMPROVE
- **NASDAQ100_INDEX / FACTOR / H20:** STATISTICAL_FAILURE:RELATIVE_LOG_LOSS_IMPROVEMENT_BELOW_2_PERCENT;STATISTICAL_FAILURE:HOLM_ADJUSTED_P_NOT_BELOW_0_05;STABILITY_FAILURE:FEWER_THAN_3_OF_4_BLOCKS_IMPROVE
- **NASDAQ100_INDEX / RESIDUAL / H5:** STATISTICAL_FAILURE:RELATIVE_LOG_LOSS_IMPROVEMENT_BELOW_2_PERCENT;STATISTICAL_FAILURE:HOLM_ADJUSTED_P_NOT_BELOW_0_05
- **NASDAQ100_INDEX / RESIDUAL / H20:** STATISTICAL_FAILURE:RELATIVE_LOG_LOSS_IMPROVEMENT_BELOW_2_PERCENT;STATISTICAL_FAILURE:HOLM_ADJUSTED_P_NOT_BELOW_0_05;STABILITY_FAILURE:FEWER_THAN_3_OF_4_BLOCKS_IMPROVE
- **BTCUSDT_SPOT / FACTOR / H5:** STATISTICAL_FAILURE:RELATIVE_LOG_LOSS_IMPROVEMENT_BELOW_2_PERCENT;STATISTICAL_FAILURE:HOLM_ADJUSTED_P_NOT_BELOW_0_05;STABILITY_FAILURE:FEWER_THAN_3_OF_4_BLOCKS_IMPROVE
- **BTCUSDT_SPOT / FACTOR / H20:** STATISTICAL_FAILURE:RELATIVE_LOG_LOSS_IMPROVEMENT_BELOW_2_PERCENT;STATISTICAL_FAILURE:HOLM_ADJUSTED_P_NOT_BELOW_0_05;STABILITY_FAILURE:FEWER_THAN_3_OF_4_BLOCKS_IMPROVE;STABILITY_FAILURE:BLOCK_DETERIORATION_EXCEEDS_10_PERCENT
- **BTCUSDT_SPOT / RESIDUAL / H5:** STATISTICAL_FAILURE:RELATIVE_LOG_LOSS_IMPROVEMENT_BELOW_2_PERCENT;STATISTICAL_FAILURE:HOLM_ADJUSTED_P_NOT_BELOW_0_05;STABILITY_FAILURE:FEWER_THAN_3_OF_4_BLOCKS_IMPROVE
- **BTCUSDT_SPOT / RESIDUAL / H20:** STATISTICAL_FAILURE:HOLM_ADJUSTED_P_NOT_BELOW_0_05

## Chronological stability

| Target | Stream | H | Block | N | Sequence Start | Sequence End | Missing Positions | Positive | Negative | Relative Improvement | Relative Deterioration |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NASDAQ100_INDEX | FACTOR | H5 | 1 | 1916 | 1399 | 3314 | 0 | 1048 | 868 | -0.00816527 | 0.00816527 |
| NASDAQ100_INDEX | FACTOR | H5 | 2 | 1916 | 3315 | 5230 | 0 | 1063 | 853 | 6.07873e-05 | -6.07873e-05 |
| NASDAQ100_INDEX | FACTOR | H5 | 3 | 1916 | 5231 | 7146 | 0 | 1157 | 759 | -0.00417871 | 0.00417871 |
| NASDAQ100_INDEX | FACTOR | H5 | 4 | 1916 | 7147 | 9062 | 0 | 1153 | 763 | 0.000236798 | -0.000236798 |
| NASDAQ100_INDEX | FACTOR | H20 | 1 | 1913 | 1399 | 3311 | 0 | 1093 | 820 | -0.00479797 | 0.00479797 |
| NASDAQ100_INDEX | FACTOR | H20 | 2 | 1912 | 3312 | 5223 | 0 | 1162 | 750 | -0.0028571 | 0.0028571 |
| NASDAQ100_INDEX | FACTOR | H20 | 3 | 1912 | 5224 | 7135 | 0 | 1294 | 618 | -0.015352 | 0.015352 |
| NASDAQ100_INDEX | FACTOR | H20 | 4 | 1912 | 7136 | 9047 | 0 | 1284 | 628 | 0.00974016 | -0.00974016 |
| NASDAQ100_INDEX | RESIDUAL | H5 | 1 | 1916 | 1399 | 3314 | 0 | 1054 | 862 | 0.00799864 | -0.00799864 |
| NASDAQ100_INDEX | RESIDUAL | H5 | 2 | 1916 | 3315 | 5230 | 0 | 964 | 952 | 0.000306987 | -0.000306987 |
| NASDAQ100_INDEX | RESIDUAL | H5 | 3 | 1916 | 5231 | 7146 | 0 | 1028 | 888 | 0.000376932 | -0.000376932 |
| NASDAQ100_INDEX | RESIDUAL | H5 | 4 | 1916 | 7147 | 9062 | 0 | 1011 | 905 | 0.00104026 | -0.00104026 |
| NASDAQ100_INDEX | RESIDUAL | H20 | 1 | 1913 | 1399 | 3311 | 0 | 1000 | 913 | 0.0300594 | -0.0300594 |
| NASDAQ100_INDEX | RESIDUAL | H20 | 2 | 1912 | 3312 | 5223 | 0 | 1003 | 909 | -0.000916853 | 0.000916853 |
| NASDAQ100_INDEX | RESIDUAL | H20 | 3 | 1912 | 5224 | 7135 | 0 | 1015 | 897 | -0.00500348 | 0.00500348 |
| NASDAQ100_INDEX | RESIDUAL | H20 | 4 | 1912 | 7136 | 9047 | 0 | 983 | 929 | -0.00235725 | 0.00235725 |
| BTCUSDT_SPOT | FACTOR | H5 | 1 | 248 | 1395 | 1642 | 0 | 136 | 112 | -0.0280966 | 0.0280966 |
| BTCUSDT_SPOT | FACTOR | H5 | 2 | 248 | 1643 | 1890 | 0 | 138 | 110 | 0.00708875 | -0.00708875 |
| BTCUSDT_SPOT | FACTOR | H5 | 3 | 247 | 1891 | 2137 | 0 | 146 | 101 | -0.0130642 | 0.0130642 |
| BTCUSDT_SPOT | FACTOR | H5 | 4 | 247 | 2138 | 2384 | 0 | 116 | 131 | 0.0115787 | -0.0115787 |
| BTCUSDT_SPOT | FACTOR | H20 | 1 | 241 | 1409 | 1649 | 0 | 121 | 120 | -0.136933 | 0.136933 |
| BTCUSDT_SPOT | FACTOR | H20 | 2 | 240 | 1650 | 1889 | 0 | 160 | 80 | -0.072714 | 0.072714 |
| BTCUSDT_SPOT | FACTOR | H20 | 3 | 240 | 1890 | 2129 | 0 | 169 | 71 | -0.142718 | 0.142718 |
| BTCUSDT_SPOT | FACTOR | H20 | 4 | 240 | 2130 | 2369 | 0 | 107 | 133 | 0.00456408 | -0.00456408 |
| BTCUSDT_SPOT | RESIDUAL | H5 | 1 | 248 | 1395 | 1642 | 0 | 98 | 150 | -0.00156243 | 0.00156243 |
| BTCUSDT_SPOT | RESIDUAL | H5 | 2 | 248 | 1643 | 1890 | 0 | 130 | 118 | 0.0226507 | -0.0226507 |
| BTCUSDT_SPOT | RESIDUAL | H5 | 3 | 247 | 1891 | 2137 | 0 | 134 | 113 | -0.0073333 | 0.0073333 |
| BTCUSDT_SPOT | RESIDUAL | H5 | 4 | 247 | 2138 | 2384 | 0 | 93 | 154 | 0.00472682 | -0.00472682 |
| BTCUSDT_SPOT | RESIDUAL | H20 | 1 | 241 | 1409 | 1649 | 0 | 90 | 151 | 0.0369752 | -0.0369752 |
| BTCUSDT_SPOT | RESIDUAL | H20 | 2 | 240 | 1650 | 1889 | 0 | 132 | 108 | 0.0983225 | -0.0983225 |
| BTCUSDT_SPOT | RESIDUAL | H20 | 3 | 240 | 1890 | 2129 | 0 | 146 | 94 | -0.04235 | 0.04235 |
| BTCUSDT_SPOT | RESIDUAL | H20 | 4 | 240 | 2130 | 2369 | 0 | 67 | 173 | 0.013936 | -0.013936 |

## Buy & Hold economic reference

Buy & Hold uses the full PIT-eligible original target interval series from the canonical decision panel, not factor-common matched component rows. It includes returns ending strictly after the first OOS decision date and no later than the final OOS decision date. It is not a classifier and is not compared by Log Loss.

| Target | OOS Start | OOS End | Intervals | Gaps | Status | Cumulative Return | CAGR | Maximum Drawdown |
|---|---|---|---:|---:|---|---:|---:|---:|
| NASDAQ100_INDEX | 1995-11-01 | 2026-11-24 | 7816 | 0 | OK | 42.6241 | 0.129239 | -0.828972 |
| BTCUSDT_SPOT | 2021-11-03 | 2026-11-19 | 1842 | 0 | OK | -0.016964 | -0.00338691 | -0.766346 |

## Registered decision gates

- OOS support >= 500 predictions per cell.
- Four chronological blocks, >= 100 predictions and >= 25 observations of each class in every block.
- Relative Log Loss improvement >= 2%.
- Holm-adjusted p < 0.05 across all eight cells.
- Improvement in >= 3 of 4 chronological blocks.
- No block deterioration > 10%, including the latest block.
- Any non-converged model fit is a technical failure, not silently accepted.
- Only SURVIVED or KILLED verdicts are emitted. Technical failures are not interpreted as evidence that the effect is absent.

## Interpretation boundary

- The matched baseline is an own-target-series Logistic Regression using the own-return blocks and sigma_60 from the Level-1 Stage-4 / Stage-2 feature pool. Features use the full PIT-eligible target series, including target-only intervals such as BTC weekends, with availability-date cutoffs and continuity resets. It does not use C9 factor/residual outcomes as feature inputs.
- Stage-4 cross-security beta/residual features require a PIT leave-one-out constituent benchmark and PIT liquidity rank is not defined for standalone macro targets; neither is replaced with an invented proxy. Stage-2 cross-sectional TOP50 ranks are not reproduced because no comparable macro TOP50 cohort exists; raw operators are used with train-only RobustScaler. The pool also has no direct downside-asymmetry coordinate, so BTC RESIDUAL uses the closest own-return block and sigma_60 coordinates.
- The component and matched models use identical labels, exact origin dates, monthly folds, purging, feature counts, fixed LR parameters and train-only RobustScaler.
- OOS association does not establish causality, tradability, portfolio utility or a Selector allocation.
- This runner is the confirmatory C9.4 execution. It must only be invoked after owner synthetic PASS and explicit OOS authorization.

## Runtime profile

| Phase | Seconds |
|---|---:|
| feature_database_load | 0.334 |
| component_database_load | 0.054 |
| full_target_series_load | 2.999 |
| feature_construction_and_alignment | 8.627 |
| monthly_walk_forward_and_checkpoint_io | 45.430 |
| inference_and_buy_hold | 0.263 |
| total_elapsed | 57.746 |