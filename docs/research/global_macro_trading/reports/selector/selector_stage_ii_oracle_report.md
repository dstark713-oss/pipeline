# Selector Stage II — Oracle report

- **Status:** COMPLETED
- **Runtime:** 1486.57 sec (24.78 min)
- **Panel rows (U10 + U7):** 458,456
- **Date-score observations:** 377,552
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

| Universe | H | Score | Dates | Mean top-1 minus cross-section | Bootstrap CI low | Bootstrap CI high | Mean top-1 return | Mean top-3 return | Mean cross-section | Best candidate negative, % | All candidates negative, % | Block length, dates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U10 | 5 | oracle_hindsight_score | 13484 | 0.03695 | 0.03538 | 0.03849 | 0.03875 | 0.01829 | 0.00181 | 13.39219 | 13.39219 | 9 |
| U10 | 5 | t4a_return_per_vol | 13484 | 0.03885 | 0.03612 | 0.04156 | 0.04066 | 0.02532 | 0.00182 | 13.29982 | 13.29982 | 9 |
| U10 | 5 | t4b_return_per_gaussian_es | 13484 | 0.03885 | 0.03625 | 0.04159 | 0.04066 | 0.02532 | 0.00182 | 13.29982 | 13.29982 | 9 |
| U10 | 5 | t4c_lambda_0.25 | 13484 | 0.04780 | 0.04498 | 0.05078 | 0.04961 | 0.02738 | 0.00182 | 13.29982 | 13.29982 | 9 |
| U10 | 5 | t4c_lambda_0.5 | 13484 | 0.04608 | 0.04328 | 0.04894 | 0.04789 | 0.02633 | 0.00182 | 13.29982 | 13.29982 | 9 |
| U10 | 5 | t4c_lambda_1 | 13484 | 0.04036 | 0.03753 | 0.04344 | 0.04217 | 0.02314 | 0.00182 | 13.29982 | 13.29982 | 9 |
| U10 | 5 | t4c_lambda_2 | 13484 | 0.02623 | 0.02353 | 0.02931 | 0.02805 | 0.01559 | 0.00182 | 13.29982 | 13.29982 | 9 |
| U10 | 20 | oracle_hindsight_score | 13484 | 0.07396 | 0.06786 | 0.08055 | 0.08098 | 0.03811 | 0.00702 | 13.78593 | 13.78593 | 32 |
| U10 | 20 | t4a_return_per_vol | 13484 | 0.08573 | 0.07656 | 0.09583 | 0.09282 | 0.05581 | 0.00709 | 13.02347 | 13.02347 | 32 |
| U10 | 20 | t4b_return_per_gaussian_es | 13484 | 0.08573 | 0.07647 | 0.09621 | 0.09282 | 0.05581 | 0.00709 | 13.02347 | 13.02347 | 32 |
| U10 | 20 | t4c_lambda_0.25 | 13484 | 0.10062 | 0.09007 | 0.11222 | 0.10771 | 0.05989 | 0.00709 | 13.02347 | 13.02347 | 32 |
| U10 | 20 | t4c_lambda_0.5 | 13484 | 0.09836 | 0.08785 | 0.11034 | 0.10544 | 0.05815 | 0.00709 | 13.02347 | 13.02347 | 32 |
| U10 | 20 | t4c_lambda_1 | 13484 | 0.09002 | 0.08012 | 0.10096 | 0.09710 | 0.05214 | 0.00709 | 13.02347 | 13.02347 | 32 |
| U10 | 20 | t4c_lambda_2 | 13484 | 0.06274 | 0.05289 | 0.07384 | 0.06982 | 0.03765 | 0.00709 | 13.02347 | 13.02347 | 32 |
| U7 | 5 | oracle_hindsight_score | 13484 | 0.03120 | 0.02975 | 0.03261 | 0.03314 | 0.01307 | 0.00194 | 15.62546 | 15.62546 | 8 |
| U7 | 5 | t4a_return_per_vol | 13484 | 0.03348 | 0.03075 | 0.03623 | 0.03526 | 0.01889 | 0.00177 | 15.21938 | 15.21938 | 8 |
| U7 | 5 | t4b_return_per_gaussian_es | 13484 | 0.03348 | 0.03079 | 0.03642 | 0.03526 | 0.01889 | 0.00177 | 15.21938 | 15.21938 | 8 |
| U7 | 5 | t4c_lambda_0.25 | 13484 | 0.04031 | 0.03760 | 0.04337 | 0.04208 | 0.02036 | 0.00177 | 15.21938 | 15.21938 | 8 |
| U7 | 5 | t4c_lambda_0.5 | 13484 | 0.03863 | 0.03589 | 0.04142 | 0.04040 | 0.01941 | 0.00177 | 15.21938 | 15.21938 | 8 |
| U7 | 5 | t4c_lambda_1 | 13484 | 0.03325 | 0.03063 | 0.03621 | 0.03502 | 0.01679 | 0.00177 | 15.21938 | 15.21938 | 8 |
| U7 | 5 | t4c_lambda_2 | 13484 | 0.02019 | 0.01764 | 0.02308 | 0.02197 | 0.01161 | 0.00177 | 15.21938 | 15.21938 | 8 |
| U7 | 20 | oracle_hindsight_score | 13484 | 0.06469 | 0.05882 | 0.07051 | 0.07249 | 0.03031 | 0.00781 | 15.11550 | 15.11550 | 32 |
| U7 | 20 | t4a_return_per_vol | 13484 | 0.07535 | 0.06520 | 0.08655 | 0.08224 | 0.04206 | 0.00688 | 15.73861 | 15.73861 | 32 |
| U7 | 20 | t4b_return_per_gaussian_es | 13484 | 0.07535 | 0.06555 | 0.08650 | 0.08224 | 0.04206 | 0.00688 | 15.73861 | 15.73861 | 32 |
| U7 | 20 | t4c_lambda_0.25 | 13484 | 0.08624 | 0.07583 | 0.09817 | 0.09312 | 0.04507 | 0.00688 | 15.73861 | 15.73861 | 32 |
| U7 | 20 | t4c_lambda_0.5 | 13484 | 0.08388 | 0.07308 | 0.09570 | 0.09076 | 0.04358 | 0.00688 | 15.73861 | 15.73861 | 32 |
| U7 | 20 | t4c_lambda_1 | 13484 | 0.07632 | 0.06572 | 0.08808 | 0.08320 | 0.03895 | 0.00688 | 15.73861 | 15.73861 | 32 |
| U7 | 20 | t4c_lambda_2 | 13484 | 0.05176 | 0.04209 | 0.06229 | 0.05865 | 0.02789 | 0.00688 | 15.73861 | 15.73861 | 32 |

The hindsight score uses realized future returns to select the winner. Its top-1 result is a mechanical upper-bound / selection-headroom diagnostic, not forecast skill or a tradable strategy result. T4 scores use ex-ante H3-B expanding OOS volatility estimates, but realized performance remains an Oracle diagnostic.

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

T4b Gaussian ES is a fixed positive multiple of the same EWMA sigma used by T4a. Its ranking is mathematically identical to T4a; it is retained as a target-scale diagnostic, not an independent candidate.

## 5. Non-overlapping origin sensitivity

| Universe | H | Score | Calendar stride, days | Origins | Mean top-1 minus cross-section |
| --- | --- | --- | --- | --- | --- |
| U10 | 5 | oracle_hindsight_score | 9 | 1497 | 0.03708 |
| U10 | 5 | t4a_return_per_vol | 9 | 243 | 0.04039 |
| U10 | 5 | t4b_return_per_gaussian_es | 9 | 243 | 0.04039 |
| U10 | 5 | t4c_lambda_0.25 | 9 | 243 | 0.04799 |
| U10 | 5 | t4c_lambda_0.5 | 9 | 243 | 0.04687 |
| U10 | 5 | t4c_lambda_1 | 9 | 243 | 0.04230 |
| U10 | 5 | t4c_lambda_2 | 9 | 243 | 0.02695 |
| U10 | 20 | oracle_hindsight_score | 32 | 420 | 0.07270 |
| U10 | 20 | t4a_return_per_vol | 32 | 68 | 0.08642 |
| U10 | 20 | t4b_return_per_gaussian_es | 32 | 68 | 0.08642 |
| U10 | 20 | t4c_lambda_0.25 | 32 | 68 | 0.09922 |
| U10 | 20 | t4c_lambda_0.5 | 32 | 68 | 0.09804 |
| U10 | 20 | t4c_lambda_1 | 32 | 68 | 0.09329 |
| U10 | 20 | t4c_lambda_2 | 32 | 68 | 0.06740 |
| U7 | 5 | oracle_hindsight_score | 8 | 1684 | 0.03158 |
| U7 | 5 | t4a_return_per_vol | 8 | 273 | 0.03530 |
| U7 | 5 | t4b_return_per_gaussian_es | 8 | 273 | 0.03530 |
| U7 | 5 | t4c_lambda_0.25 | 8 | 273 | 0.04141 |
| U7 | 5 | t4c_lambda_0.5 | 8 | 273 | 0.04002 |
| U7 | 5 | t4c_lambda_1 | 8 | 273 | 0.03432 |
| U7 | 5 | t4c_lambda_2 | 8 | 273 | 0.02112 |
| U7 | 20 | oracle_hindsight_score | 32 | 420 | 0.06406 |
| U7 | 20 | t4a_return_per_vol | 32 | 68 | 0.07611 |
| U7 | 20 | t4b_return_per_gaussian_es | 32 | 68 | 0.07611 |
| U7 | 20 | t4c_lambda_0.25 | 32 | 68 | 0.08835 |
| U7 | 20 | t4c_lambda_0.5 | 32 | 68 | 0.08404 |
| U7 | 20 | t4c_lambda_1 | 32 | 68 | 0.08003 |
| U7 | 20 | t4c_lambda_2 | 32 | 68 | 0.05527 |

## 6. Method and interpretation limits

- Targets are gross close-to-close research labels. No execution price, fees, spread, slippage, market impact, or fill model is included.
- H5/H20 count usable observations, not equal calendar holding periods.
- U10 includes vendor-continuous commodity assumptions; U7 excludes those instruments.
- H3-B risk inputs are expanding walk-forward OOS forecasts and have limited coverage.
- Circular moving-block bootstrap intervals are descriptive and do not establish predictability.
- Overlapping target windows remain dependent; interpret bootstrap and non-overlap sensitivity together.
- This Oracle uses realized future outcomes for hindsight diagnostics. It does not authorize a Selector architecture or source admission.

## 7. Source and run configuration

- Target source: C:\Users\Danil\Desktop\pipeline\data\gm_dataset\global_macro_decision_panel.sqlite
- H3-B source: C:\Users\Danil\Desktop\pipeline\data\gm_dataset\h3_b_volatility\oos_predictions.csv
- U10: IMOEX, BTCUSDT_SPOT, ETHUSDT_SPOT, NASDAQ100_INDEX, SP500_INDEX, COPPER_FUT_YAHOO, BRENT_FUT_YAHOO, GOLD_FUT_YAHOO, RGBI, CNYRUB_TOM
- U7: IMOEX, BTCUSDT_SPOT, ETHUSDT_SPOT, NASDAQ100_INDEX, SP500_INDEX, RGBI, CNYRUB_TOM
- Risk model: EWMA_0_94, expanding OOS
- T4c lambda grid: [0.25, 0.5, 1.0, 2.0]
