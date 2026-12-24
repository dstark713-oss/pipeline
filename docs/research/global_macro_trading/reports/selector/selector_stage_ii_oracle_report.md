# Selector Stage II — Oracle report

- **Status:** COMPLETED
- **Runtime:** 1486.57 sec (24.78 min)
- **Panel rows (U10 + U7):** 458,456
- **Date-score observations:** 323,616
- **Decision panel SHA-256:** aadf24c551767bbd5a2d26e6645a5bfda90c6fe64cf7dcd88e6df1e2e768202c
- **H3-B forecasts SHA-256:** c7d32d10f7786faf0f9b962e6b255079c0acc2bbb2abc0d15b5398ea83506b02
- **Horizons:** H5, H20
- **Bootstrap:** 2,000 repetitions; seed 29

## 1. Coverage

| Universe | H | Rows | Valid price targets | Target coverage, % | H3-B forecasts | H3-B / valid targets, % | Vendor-assumption rows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| U10 | 5 | 134840 | 77187 | 57.24340 | 15763 | 20.42183 | 19295 |
| U10 | 20 | 134840 | 72878 | 54.04776 | 15397 | 21.12709 | 16511 |
| U7 | 5 | 94388 | 57892 | 61.33407 | 11377 | 19.65211 | 0 |
| U7 | 20 | 94388 | 56367 | 59.71840 | 11101 | 19.69415 | 0 |

Coverage is based on price-return targets. Yield-only observations are not converted into price returns and are not included in T1–T4. Inspect instrument-level coverage before treating U10/U7 as fully covered; RGBI may be absent from return-based diagnostics.

## 2. Hindsight ranking and risk-adjusted score diagnostics

| Universe | H | Score | Valid dates | Mean instruments/date | Selected top-1 minus matched cross-section | Bootstrap CI low | Bootstrap CI high | Mean selected top-1 | Matched hindsight top-1 | Matched hindsight headroom | Headroom CI low | Headroom CI high | Selection regret vs hindsight | Regret CI low | Regret CI high | Mean top-3 | Matched cross-section mean | Selected top-1 negative, % | All candidates negative, % | Block length, dates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U10 | 5 | oracle_hindsight_score | 13478 | 5.72689 | 0.03695 | 0.03538 | 0.03849 | 0.03875 | 0.03875 | 0.03695 | 0.03549 | 0.03862 | 0.00000 | 0.00000 | 0.00000 | 0.01829 | 0.00181 | 13.39219 | 13.39219 | 9 |
| U10 | 5 | t4a_return_per_vol | 2188 | 7.20430 | 0.03885 | 0.03612 | 0.04156 | 0.04066 | 0.05010 | 0.04829 | 0.04553 | 0.05136 | 0.00944 | 0.00818 | 0.01074 | 0.02532 | 0.00182 | 13.29982 | 13.29982 | 9 |
| U10 | 5 | t4c_lambda_0.25 | 2188 | 7.20430 | 0.04780 | 0.04501 | 0.05082 | 0.04961 | 0.05010 | 0.04829 | 0.04548 | 0.05120 | 0.00049 | 0.00040 | 0.00058 | 0.02738 | 0.00182 | 13.80256 | 13.29982 | 9 |
| U10 | 5 | t4c_lambda_0.5 | 2188 | 7.20430 | 0.04608 | 0.04321 | 0.04909 | 0.04789 | 0.05010 | 0.04829 | 0.04561 | 0.05136 | 0.00221 | 0.00189 | 0.00255 | 0.02633 | 0.00182 | 14.39671 | 13.29982 | 9 |
| U10 | 5 | t4c_lambda_1 | 2188 | 7.20430 | 0.04036 | 0.03764 | 0.04326 | 0.04217 | 0.05010 | 0.04829 | 0.04547 | 0.05108 | 0.00793 | 0.00707 | 0.00883 | 0.02314 | 0.00182 | 16.68190 | 13.29982 | 9 |
| U10 | 5 | t4c_lambda_2 | 2188 | 7.20430 | 0.02623 | 0.02347 | 0.02909 | 0.02805 | 0.05010 | 0.04829 | 0.04548 | 0.05124 | 0.02206 | 0.02015 | 0.02403 | 0.01559 | 0.00182 | 25.95978 | 13.29982 | 9 |
| U10 | 20 | oracle_hindsight_score | 13463 | 5.41321 | 0.07396 | 0.06782 | 0.08056 | 0.08098 | 0.08098 | 0.07396 | 0.06786 | 0.08064 | 0.00000 | 0.00000 | 0.00000 | 0.03811 | 0.00702 | 13.78593 | 13.78593 | 32 |
| U10 | 20 | t4a_return_per_vol | 2173 | 7.08560 | 0.08573 | 0.07644 | 0.09660 | 0.09282 | 0.10866 | 0.10157 | 0.09123 | 0.11278 | 0.01584 | 0.01180 | 0.02019 | 0.05581 | 0.00709 | 13.02347 | 13.02347 | 32 |
| U10 | 20 | t4c_lambda_0.25 | 2173 | 7.08560 | 0.10062 | 0.09028 | 0.11191 | 0.10771 | 0.10866 | 0.10157 | 0.09116 | 0.11325 | 0.00095 | 0.00074 | 0.00118 | 0.05989 | 0.00709 | 13.25357 | 13.02347 | 32 |
| U10 | 20 | t4c_lambda_0.5 | 2173 | 7.08560 | 0.09836 | 0.08812 | 0.10998 | 0.10544 | 0.10866 | 0.10157 | 0.09093 | 0.11252 | 0.00322 | 0.00258 | 0.00385 | 0.05815 | 0.00709 | 13.62172 | 13.02347 | 32 |
| U10 | 20 | t4c_lambda_1 | 2173 | 7.08560 | 0.09002 | 0.08000 | 0.10114 | 0.09710 | 0.10866 | 0.10157 | 0.09123 | 0.11318 | 0.01156 | 0.00932 | 0.01404 | 0.05214 | 0.00709 | 15.18638 | 13.02347 | 32 |
| U10 | 20 | t4c_lambda_2 | 2173 | 7.08560 | 0.06274 | 0.05323 | 0.07340 | 0.06982 | 0.10866 | 0.10157 | 0.09067 | 0.11320 | 0.03883 | 0.03197 | 0.04684 | 0.03765 | 0.00709 | 22.64151 | 13.02347 | 32 |
| U7 | 5 | oracle_hindsight_score | 13478 | 4.29530 | 0.03120 | 0.02985 | 0.03273 | 0.03314 | 0.03314 | 0.03120 | 0.02986 | 0.03255 | 0.00000 | 0.00000 | 0.00000 | 0.01307 | 0.00194 | 15.62546 | 15.62546 | 8 |
| U7 | 5 | t4a_return_per_vol | 2188 | 5.19973 | 0.03348 | 0.03086 | 0.03616 | 0.03526 | 0.04263 | 0.04086 | 0.03802 | 0.04373 | 0.00738 | 0.00634 | 0.00853 | 0.01889 | 0.00177 | 15.21938 | 15.21938 | 8 |
| U7 | 5 | t4c_lambda_0.25 | 2188 | 5.19973 | 0.04031 | 0.03761 | 0.04324 | 0.04208 | 0.04263 | 0.04086 | 0.03817 | 0.04375 | 0.00055 | 0.00044 | 0.00067 | 0.02036 | 0.00177 | 15.85923 | 15.21938 | 8 |
| U7 | 5 | t4c_lambda_0.5 | 2188 | 5.19973 | 0.03863 | 0.03590 | 0.04142 | 0.04040 | 0.04263 | 0.04086 | 0.03818 | 0.04363 | 0.00223 | 0.00191 | 0.00260 | 0.01941 | 0.00177 | 16.77331 | 15.21938 | 8 |
| U7 | 5 | t4c_lambda_1 | 2188 | 5.19973 | 0.03325 | 0.03052 | 0.03629 | 0.03502 | 0.04263 | 0.04086 | 0.03817 | 0.04383 | 0.00761 | 0.00673 | 0.00851 | 0.01679 | 0.00177 | 20.65814 | 15.21938 | 8 |
| U7 | 5 | t4c_lambda_2 | 2188 | 5.19973 | 0.02019 | 0.01760 | 0.02294 | 0.02197 | 0.04263 | 0.04086 | 0.03814 | 0.04382 | 0.02067 | 0.01867 | 0.02269 | 0.01161 | 0.00177 | 31.26143 | 15.21938 | 8 |
| U7 | 20 | oracle_hindsight_score | 13463 | 4.18681 | 0.06469 | 0.05889 | 0.07061 | 0.07249 | 0.07249 | 0.06469 | 0.05911 | 0.07081 | 0.00000 | 0.00000 | 0.00000 | 0.03031 | 0.00781 | 15.11550 | 15.11550 | 32 |
| U7 | 20 | t4a_return_per_vol | 2173 | 5.10861 | 0.07535 | 0.06532 | 0.08603 | 0.08224 | 0.09422 | 0.08734 | 0.07682 | 0.09921 | 0.01198 | 0.00906 | 0.01506 | 0.04206 | 0.00688 | 15.73861 | 15.73861 | 32 |
| U7 | 20 | t4c_lambda_0.25 | 2173 | 5.10861 | 0.08624 | 0.07575 | 0.09795 | 0.09312 | 0.09422 | 0.08734 | 0.07741 | 0.09920 | 0.00110 | 0.00081 | 0.00142 | 0.04507 | 0.00688 | 15.96871 | 15.73861 | 32 |
| U7 | 20 | t4c_lambda_0.5 | 2173 | 5.10861 | 0.08388 | 0.07334 | 0.09536 | 0.09076 | 0.09422 | 0.08734 | 0.07752 | 0.09905 | 0.00346 | 0.00264 | 0.00431 | 0.04358 | 0.00688 | 16.79705 | 15.73861 | 32 |
| U7 | 20 | t4c_lambda_1 | 2173 | 5.10861 | 0.07632 | 0.06574 | 0.08761 | 0.08320 | 0.09422 | 0.08734 | 0.07673 | 0.09898 | 0.01102 | 0.00866 | 0.01362 | 0.03895 | 0.00688 | 18.49977 | 15.73861 | 32 |
| U7 | 20 | t4c_lambda_2 | 2173 | 5.10861 | 0.05176 | 0.04180 | 0.06229 | 0.05865 | 0.09422 | 0.08734 | 0.07654 | 0.09854 | 0.03558 | 0.02892 | 0.04331 | 0.02789 | 0.00688 | 26.92131 | 15.73861 | 32 |

Each score is evaluated only on dates and instruments where that score is available. The matched hindsight top-1 is recalculated on exactly that same cross-section. Therefore selected top-1 cannot exceed its matched hindsight top-1; the difference is reported as selection regret. Valid dates and mean instruments/date expose the smaller H3-B-covered sample. These are hindsight diagnostics, not forecast skill or tradable strategy results.

## 3. Target-class diagnostics

| Universe | H | Dates | Mean positive-return fraction | Exact-zero observations | Mean T2 top-minus-bottom return | All instruments negative, % |
| --- | --- | --- | --- | --- | --- | --- |
| U10 | 5 | 13478 | 0.54707 | 118 | 0.06019 | 13.39219 |
| U10 | 20 | 13463 | 0.58209 | 51 | 0.12178 | 13.78593 |
| U7 | 5 | 13478 | 0.55136 | 79 | 0.06144 | 15.62546 |
| U7 | 20 | 13463 | 0.59049 | 28 | 0.12577 | 15.11550 |

## 4. Rank agreement

| Score A | Score B | Dates | Mean Spearman | Median Spearman | Mean Kendall |
| --- | --- | --- | --- | --- | --- |
| t4a_return_per_vol | t4c_lambda_0.25 | 1553 | 0.83184 | 0.89286 | 0.72569 |
| t4a_return_per_vol | t4c_lambda_0.5 | 1553 | 0.79941 | 0.86667 | 0.69277 |
| t4a_return_per_vol | t4c_lambda_1 | 1553 | 0.69416 | 0.78571 | 0.58619 |
| t4a_return_per_vol | t4c_lambda_2 | 1553 | 0.45844 | 0.53571 | 0.36834 |
| t4c_lambda_0.25 | t4c_lambda_0.5 | 1553 | 0.94741 | 0.96429 | 0.89370 |
| t4c_lambda_0.25 | t4c_lambda_1 | 1553 | 0.80845 | 0.89091 | 0.71344 |
| t4c_lambda_0.25 | t4c_lambda_2 | 1553 | 0.56144 | 0.67857 | 0.46950 |
| t4c_lambda_0.5 | t4c_lambda_1 | 1553 | 0.89593 | 0.95076 | 0.81974 |
| t4c_lambda_0.5 | t4c_lambda_2 | 1553 | 0.67338 | 0.78571 | 0.57580 |
| t4c_lambda_1 | t4c_lambda_2 | 1553 | 0.84332 | 0.91515 | 0.75606 |

T4b Gaussian ES is a fixed positive multiple of the same EWMA sigma used by T4a. Its ranking is mathematically identical, so it is excluded from separate score comparisons and inference.

## 5. Non-overlapping origin sensitivity

| Universe | H | Score | Calendar stride, days | Valid origins | Selected top-1 minus matched cross-section | Matched hindsight headroom | Selection regret |
| --- | --- | --- | --- | --- | --- | --- | --- |
| U10 | 5 | oracle_hindsight_score | 9 | 1498 | 0.03744 | 0.03744 | 0.00000 |
| U10 | 5 | t4a_return_per_vol | 9 | 244 | 0.03646 | 0.04574 | 0.00928 |
| U10 | 5 | t4c_lambda_0.25 | 9 | 244 | 0.04519 | 0.04574 | 0.00055 |
| U10 | 5 | t4c_lambda_0.5 | 9 | 244 | 0.04359 | 0.04574 | 0.00215 |
| U10 | 5 | t4c_lambda_1 | 9 | 244 | 0.03748 | 0.04574 | 0.00826 |
| U10 | 5 | t4c_lambda_2 | 9 | 244 | 0.02201 | 0.04574 | 0.02373 |
| U10 | 20 | oracle_hindsight_score | 32 | 421 | 0.07373 | 0.07373 | 0.00000 |
| U10 | 20 | t4a_return_per_vol | 32 | 68 | 0.08120 | 0.10192 | 0.02072 |
| U10 | 20 | t4c_lambda_0.25 | 32 | 68 | 0.10113 | 0.10192 | 0.00079 |
| U10 | 20 | t4c_lambda_0.5 | 32 | 68 | 0.09950 | 0.10192 | 0.00242 |
| U10 | 20 | t4c_lambda_1 | 32 | 68 | 0.09168 | 0.10192 | 0.01024 |
| U10 | 20 | t4c_lambda_2 | 32 | 68 | 0.04227 | 0.10192 | 0.05965 |
| U7 | 5 | oracle_hindsight_score | 8 | 1685 | 0.03132 | 0.03132 | 0.00000 |
| U7 | 5 | t4a_return_per_vol | 8 | 274 | 0.03487 | 0.04196 | 0.00709 |
| U7 | 5 | t4c_lambda_0.25 | 8 | 274 | 0.04147 | 0.04196 | 0.00050 |
| U7 | 5 | t4c_lambda_0.5 | 8 | 274 | 0.03957 | 0.04196 | 0.00240 |
| U7 | 5 | t4c_lambda_1 | 8 | 274 | 0.03313 | 0.04196 | 0.00884 |
| U7 | 5 | t4c_lambda_2 | 8 | 274 | 0.02024 | 0.04196 | 0.02173 |
| U7 | 20 | oracle_hindsight_score | 32 | 421 | 0.06343 | 0.06343 | 0.00000 |
| U7 | 20 | t4a_return_per_vol | 32 | 68 | 0.07550 | 0.08846 | 0.01296 |
| U7 | 20 | t4c_lambda_0.25 | 32 | 68 | 0.08773 | 0.08846 | 0.00074 |
| U7 | 20 | t4c_lambda_0.5 | 32 | 68 | 0.08605 | 0.08846 | 0.00241 |
| U7 | 20 | t4c_lambda_1 | 32 | 68 | 0.08002 | 0.08846 | 0.00845 |
| U7 | 20 | t4c_lambda_2 | 32 | 68 | 0.03909 | 0.08846 | 0.04937 |

## 6. Method and interpretation limits

- Targets are gross close-to-close research labels. No execution price, fees, spread, slippage, market impact, or fill model is included.
- H5/H20 count usable observations, not equal calendar holding periods.
- U10 includes vendor-continuous commodity assumptions; U7 excludes those instruments.
- H3-B risk inputs are expanding walk-forward OOS forecasts and have limited coverage.
- Circular moving-block bootstrap intervals are descriptive and do not establish predictability.
- Overlapping target windows remain dependent; interpret bootstrap and non-overlap sensitivity together.
- This Oracle uses realized future outcomes for hindsight diagnostics. It does not authorize a Selector architecture or source admission.

## 7. Source and run configuration

- Target source: data/gm_dataset/global_macro_decision_panel.sqlite
- H3-B source: data/gm_dataset/h3_b_volatility/oos_predictions.csv
- U10: IMOEX, BTCUSDT_SPOT, ETHUSDT_SPOT, NASDAQ100_INDEX, SP500_INDEX, COPPER_FUT_YAHOO, BRENT_FUT_YAHOO, GOLD_FUT_YAHOO, RGBI, CNYRUB_TOM
- U7: IMOEX, BTCUSDT_SPOT, ETHUSDT_SPOT, NASDAQ100_INDEX, SP500_INDEX, RGBI, CNYRUB_TOM
- Risk model: EWMA_0_94, expanding OOS
- T4c lambda grid: [0.25, 0.5, 1.0, 2.0]
