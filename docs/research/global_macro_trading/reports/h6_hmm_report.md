# H6 HMM-A / HMM-B — complete walk-forward report

## Run provenance and coverage

- Run UTC: 2026-12-22T13:07:28.332930+00:00
- Code commit: f1863bcadc1b02cf593d01367017a5854c4c19cf
- Canonical decision rows: 13484
- Monthly expanding folds: 443
- HMM hypotheses emitted: 80 / 80
- Joint tests completed: 80 / 80
- Fold/K fit records: 1772
- Converged fits: 412
- State-alignment records: 1772
- State-period support records: 800
- Final Holm(140): BLOCKED until all 40 EDA raw p-values, 40 HMM-A, 40 HMM-B and 20 M3 tests are available.
- HMM p-values below are raw and unadjusted; no family-wise significance claim is made.

## Frozen model configuration

- Gaussian emissions with diagonal covariance; K=2 and K=3.
- Deterministic initialization seeds: [29, 30, 31, 32, 33]
- Maximum EM iterations: 200; convergence tolerance: 0.0001.
- Diagonal covariance floor: 1e-06.
- Five starts are attempted; among converged starts, selection uses training log-likelihood only.
- No OOS likelihood, profile quality, stability or p-value is used to select a start.
- OOS output is filtered posterior only; no smoothing.
- Missing canonical positions split sequences; posterior recursion resets at every gap.
- EDA-States membership controls remain in every incremental regression; only HMM posterior coordinates are jointly tested.

## Statistical inference: all 80 registered HMM tests

| Branch | Target | Horizon | K | Status | N OOS | HAC lag | Wald chi-square | df | Raw p | Tested coordinates |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---|
| HMM-A | BRENT_FUT_YAHOO | 5 | 2 | TESTED | 2172 | 4 | 0.32173 | 1 | 0.57057 | ['hmm__posterior_state_0'] |
| HMM-A | BRENT_FUT_YAHOO | 20 | 2 | TESTED | 2155 | 19 | 1.9583 | 1 | 0.16169 | ['hmm__posterior_state_0'] |
| HMM-A | BTCUSDT_SPOT | 5 | 2 | TESTED | 2179 | 4 | 1.6751 | 1 | 0.19557 | ['hmm__posterior_state_0'] |
| HMM-A | BTCUSDT_SPOT | 20 | 2 | TESTED | 2179 | 19 | 3.4765 | 1 | 0.062248 | ['hmm__posterior_state_0'] |
| HMM-A | CNYRUB_TOM | 5 | 2 | TESTED | 2179 | 4 | 1.0999 | 1 | 0.29429 | ['hmm__posterior_state_0'] |
| HMM-A | CNYRUB_TOM | 20 | 2 | TESTED | 2179 | 19 | 3.7018 | 1 | 0.054354 | ['hmm__posterior_state_0'] |
| HMM-A | COPPER_FUT_YAHOO | 5 | 2 | TESTED | 2165 | 4 | 2.0402 | 1 | 0.15319 | ['hmm__posterior_state_0'] |
| HMM-A | COPPER_FUT_YAHOO | 20 | 2 | TESTED | 2134 | 19 | 4.4843 | 1 | 0.034208 | ['hmm__posterior_state_0'] |
| HMM-A | ETHUSDT_SPOT | 5 | 2 | TESTED | 2179 | 4 | 1.7134 | 1 | 0.19054 | ['hmm__posterior_state_0'] |
| HMM-A | ETHUSDT_SPOT | 20 | 2 | TESTED | 2179 | 19 | 3.142 | 1 | 0.076301 | ['hmm__posterior_state_0'] |
| HMM-A | GOLD_FUT_YAHOO | 5 | 2 | TESTED | 2172 | 4 | 1.1214 | 1 | 0.28962 | ['hmm__posterior_state_0'] |
| HMM-A | GOLD_FUT_YAHOO | 20 | 2 | TESTED | 2155 | 19 | 0.57173 | 1 | 0.44957 | ['hmm__posterior_state_0'] |
| HMM-A | IMOEX | 5 | 2 | TESTED | 2179 | 4 | 0.57758 | 1 | 0.44726 | ['hmm__posterior_state_0'] |
| HMM-A | IMOEX | 20 | 2 | TESTED | 2179 | 19 | 2.5086 | 1 | 0.11323 | ['hmm__posterior_state_0'] |
| HMM-A | NASDAQ100_INDEX | 5 | 2 | TESTED | 2179 | 4 | 0.2595 | 1 | 0.61046 | ['hmm__posterior_state_0'] |
| HMM-A | NASDAQ100_INDEX | 20 | 2 | TESTED | 2179 | 19 | 0.1209 | 1 | 0.72807 | ['hmm__posterior_state_0'] |
| HMM-A | RGBI | 5 | 2 | TESTED | 2173 | 4 | 1.3332 | 1 | 0.24824 | ['hmm__posterior_state_0'] |
| HMM-A | RGBI | 20 | 2 | TESTED | 2155 | 19 | 0.16652 | 1 | 0.68322 | ['hmm__posterior_state_0'] |
| HMM-A | SP500_INDEX | 5 | 2 | TESTED | 2179 | 4 | 0.51724 | 1 | 0.47202 | ['hmm__posterior_state_0'] |
| HMM-A | SP500_INDEX | 20 | 2 | TESTED | 2179 | 19 | 0.20187 | 1 | 0.65321 | ['hmm__posterior_state_0'] |
| HMM-A | BRENT_FUT_YAHOO | 5 | 3 | TESTED | 2172 | 4 | 24.163 | 2 | 5.6634e-06 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | BRENT_FUT_YAHOO | 20 | 3 | TESTED | 2155 | 19 | 16.627 | 2 | 0.00024522 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | BTCUSDT_SPOT | 5 | 3 | TESTED | 2179 | 4 | 4.4869 | 2 | 0.10609 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | BTCUSDT_SPOT | 20 | 3 | TESTED | 2179 | 19 | 8.4833 | 2 | 0.014384 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | CNYRUB_TOM | 5 | 3 | TESTED | 2179 | 4 | 8.2842 | 2 | 0.015889 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | CNYRUB_TOM | 20 | 3 | TESTED | 2179 | 19 | 7.1792 | 2 | 0.02761 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | COPPER_FUT_YAHOO | 5 | 3 | TESTED | 2165 | 4 | 9.6912 | 2 | 0.0078628 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | COPPER_FUT_YAHOO | 20 | 3 | TESTED | 2134 | 19 | 4.8871 | 2 | 0.086852 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | ETHUSDT_SPOT | 5 | 3 | TESTED | 2179 | 4 | 4.1231 | 2 | 0.12726 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | ETHUSDT_SPOT | 20 | 3 | TESTED | 2179 | 19 | 5.6173 | 2 | 0.060286 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | GOLD_FUT_YAHOO | 5 | 3 | TESTED | 2172 | 4 | 4.9021 | 2 | 0.086204 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | GOLD_FUT_YAHOO | 20 | 3 | TESTED | 2155 | 19 | 0.52182 | 2 | 0.77035 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | IMOEX | 5 | 3 | TESTED | 2179 | 4 | 2.3412 | 2 | 0.31018 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | IMOEX | 20 | 3 | TESTED | 2179 | 19 | 5.2913 | 2 | 0.070961 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | NASDAQ100_INDEX | 5 | 3 | TESTED | 2179 | 4 | 3.0653 | 2 | 0.21596 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | NASDAQ100_INDEX | 20 | 3 | TESTED | 2179 | 19 | 1.114 | 2 | 0.57293 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | RGBI | 5 | 3 | TESTED | 2173 | 4 | 6.784 | 2 | 0.033641 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | RGBI | 20 | 3 | TESTED | 2155 | 19 | 5.193 | 2 | 0.074533 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | SP500_INDEX | 5 | 3 | TESTED | 2179 | 4 | 4.2961 | 2 | 0.11671 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-A | SP500_INDEX | 20 | 3 | TESTED | 2179 | 19 | 2.1435 | 2 | 0.34242 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | BRENT_FUT_YAHOO | 5 | 2 | TESTED | 2179 | 4 | 2.4356 | 1 | 0.11861 | ['hmm__posterior_state_0'] |
| HMM-B | BRENT_FUT_YAHOO | 20 | 2 | TESTED | 2162 | 19 | 3.4705 | 1 | 0.062474 | ['hmm__posterior_state_0'] |
| HMM-B | BTCUSDT_SPOT | 5 | 2 | TESTED | 2186 | 4 | 3.0211 | 1 | 0.082189 | ['hmm__posterior_state_0'] |
| HMM-B | BTCUSDT_SPOT | 20 | 2 | TESTED | 2186 | 19 | 3.8194 | 1 | 0.050663 | ['hmm__posterior_state_0'] |
| HMM-B | CNYRUB_TOM | 5 | 2 | TESTED | 2186 | 4 | 5.156 | 1 | 0.023166 | ['hmm__posterior_state_0'] |
| HMM-B | CNYRUB_TOM | 20 | 2 | TESTED | 2186 | 19 | 2.9362 | 1 | 0.086614 | ['hmm__posterior_state_0'] |
| HMM-B | COPPER_FUT_YAHOO | 5 | 2 | TESTED | 2172 | 4 | 2.1061 | 1 | 0.14672 | ['hmm__posterior_state_0'] |
| HMM-B | COPPER_FUT_YAHOO | 20 | 2 | TESTED | 2141 | 19 | 1.9584 | 1 | 0.16168 | ['hmm__posterior_state_0'] |
| HMM-B | ETHUSDT_SPOT | 5 | 2 | TESTED | 2186 | 4 | 0.28301 | 1 | 0.59473 | ['hmm__posterior_state_0'] |
| HMM-B | ETHUSDT_SPOT | 20 | 2 | TESTED | 2186 | 19 | 0.073284 | 1 | 0.78661 | ['hmm__posterior_state_0'] |
| HMM-B | GOLD_FUT_YAHOO | 5 | 2 | TESTED | 2179 | 4 | 1.0662 | 1 | 0.30182 | ['hmm__posterior_state_0'] |
| HMM-B | GOLD_FUT_YAHOO | 20 | 2 | TESTED | 2162 | 19 | 2.254 | 1 | 0.13327 | ['hmm__posterior_state_0'] |
| HMM-B | IMOEX | 5 | 2 | TESTED | 2186 | 4 | 1.1748 | 1 | 0.27841 | ['hmm__posterior_state_0'] |
| HMM-B | IMOEX | 20 | 2 | TESTED | 2186 | 19 | 2.6584 | 1 | 0.103 | ['hmm__posterior_state_0'] |
| HMM-B | NASDAQ100_INDEX | 5 | 2 | TESTED | 2186 | 4 | 2.2413 | 1 | 0.13437 | ['hmm__posterior_state_0'] |
| HMM-B | NASDAQ100_INDEX | 20 | 2 | TESTED | 2186 | 19 | 1.1545 | 1 | 0.28262 | ['hmm__posterior_state_0'] |
| HMM-B | RGBI | 5 | 2 | TESTED | 2180 | 4 | 3.6251 | 1 | 0.056915 | ['hmm__posterior_state_0'] |
| HMM-B | RGBI | 20 | 2 | TESTED | 2162 | 19 | 3.9629 | 1 | 0.046515 | ['hmm__posterior_state_0'] |
| HMM-B | SP500_INDEX | 5 | 2 | TESTED | 2186 | 4 | 2.6849 | 1 | 0.1013 | ['hmm__posterior_state_0'] |
| HMM-B | SP500_INDEX | 20 | 2 | TESTED | 2186 | 19 | 0.69323 | 1 | 0.40507 | ['hmm__posterior_state_0'] |
| HMM-B | BRENT_FUT_YAHOO | 5 | 3 | TESTED | 2179 | 4 | 1.8928 | 2 | 0.38813 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | BRENT_FUT_YAHOO | 20 | 3 | TESTED | 2162 | 19 | 3.2943 | 2 | 0.1926 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | BTCUSDT_SPOT | 5 | 3 | TESTED | 2186 | 4 | 3.648 | 2 | 0.16138 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | BTCUSDT_SPOT | 20 | 3 | TESTED | 2186 | 19 | 4.85 | 2 | 0.088476 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | CNYRUB_TOM | 5 | 3 | TESTED | 2186 | 4 | 4.0118 | 2 | 0.13454 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | CNYRUB_TOM | 20 | 3 | TESTED | 2186 | 19 | 3.9317 | 2 | 0.14004 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | COPPER_FUT_YAHOO | 5 | 3 | TESTED | 2172 | 4 | 0.318 | 2 | 0.85299 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | COPPER_FUT_YAHOO | 20 | 3 | TESTED | 2141 | 19 | 3.1712 | 2 | 0.20483 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | ETHUSDT_SPOT | 5 | 3 | TESTED | 2186 | 4 | 5.8365 | 2 | 0.054029 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | ETHUSDT_SPOT | 20 | 3 | TESTED | 2186 | 19 | 6.4417 | 2 | 0.03992 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | GOLD_FUT_YAHOO | 5 | 3 | TESTED | 2179 | 4 | 0.47932 | 2 | 0.7869 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | GOLD_FUT_YAHOO | 20 | 3 | TESTED | 2162 | 19 | 0.0079177 | 2 | 0.99605 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | IMOEX | 5 | 3 | TESTED | 2186 | 4 | 0.50717 | 2 | 0.77602 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | IMOEX | 20 | 3 | TESTED | 2186 | 19 | 1.0866 | 2 | 0.58083 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | NASDAQ100_INDEX | 5 | 3 | TESTED | 2186 | 4 | 2.3332 | 2 | 0.31142 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | NASDAQ100_INDEX | 20 | 3 | TESTED | 2186 | 19 | 1.3566 | 2 | 0.50747 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | RGBI | 5 | 3 | TESTED | 2180 | 4 | 6.1618 | 2 | 0.045917 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | RGBI | 20 | 3 | TESTED | 2162 | 19 | 6.6224 | 2 | 0.036472 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | SP500_INDEX | 5 | 3 | TESTED | 2186 | 4 | 1.2604 | 2 | 0.5325 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |
| HMM-B | SP500_INDEX | 20 | 3 | TESTED | 2186 | 19 | 0.20599 | 2 | 0.90213 | ['hmm__posterior_state_0' 'hmm__posterior_state_1'] |

## Stability gates: all 80 target cells

| Branch | K | Target | H | State support | Direction (+/-) | Direction gate | Max positive share | Concentration gate | 2024 model MSE | Baseline MSE | Relative degradation | 2024 gate | ALL |
|---|---:|---|---:|---|---:|---|---:|---|---:|---:|---:|---|---|
| HMM-A | 2 | BRENT_FUT_YAHOO | 5 | 2/2 (PASS) | 2/2 | PASS | 0.58244 | PASS | 0.002848 | 0.0026838 | 0.061174 | FAIL | FAIL |
| HMM-A | 2 | BRENT_FUT_YAHOO | 20 | 2/2 (PASS) | 0/4 | PASS | 0.47135 | PASS | 0.012015 | 0.011504 | 0.044395 | PASS | PASS |
| HMM-A | 2 | BTCUSDT_SPOT | 5 | 2/2 (PASS) | 0/4 | PASS | 1 | FAIL | 0.0035625 | 0.0032003 | 0.11318 | FAIL | FAIL |
| HMM-A | 2 | BTCUSDT_SPOT | 20 | 2/2 (PASS) | 0/4 | PASS | 0.7925 | FAIL | 0.021347 | 0.014035 | 0.52097 | FAIL | FAIL |
| HMM-A | 2 | CNYRUB_TOM | 5 | 2/2 (PASS) | 1/3 | PASS | 0.61347 | FAIL | 0.00055075 | 0.00047549 | 0.15827 | FAIL | FAIL |
| HMM-A | 2 | CNYRUB_TOM | 20 | 2/2 (PASS) | 2/2 | PASS | 0.68978 | FAIL | 0.0026946 | 0.0020575 | 0.30965 | FAIL | FAIL |
| HMM-A | 2 | COPPER_FUT_YAHOO | 5 | 2/2 (PASS) | 1/3 | PASS | 0.54721 | PASS | 0.0015355 | 0.0014473 | 0.06092 | FAIL | FAIL |
| HMM-A | 2 | COPPER_FUT_YAHOO | 20 | 2/2 (PASS) | 3/1 | PASS | 0.46012 | PASS | 0.0051614 | 0.0041086 | 0.25625 | FAIL | FAIL |
| HMM-A | 2 | ETHUSDT_SPOT | 5 | 2/2 (PASS) | 1/3 | PASS | 0.94296 | FAIL | 0.0068144 | 0.0068181 | -0.00055135 | PASS | FAIL |
| HMM-A | 2 | ETHUSDT_SPOT | 20 | 2/2 (PASS) | 1/3 | PASS | 0.8934 | FAIL | 0.029265 | 0.029081 | 0.0063185 | PASS | FAIL |
| HMM-A | 2 | GOLD_FUT_YAHOO | 5 | 2/2 (PASS) | 3/1 | PASS | 0.714 | FAIL | 0.0008845 | 0.00089222 | -0.0086514 | PASS | FAIL |
| HMM-A | 2 | GOLD_FUT_YAHOO | 20 | 2/2 (PASS) | 4/0 | PASS | 0.63839 | FAIL | 0.002629 | 0.0029638 | -0.11296 | PASS | FAIL |
| HMM-A | 2 | IMOEX | 5 | 2/2 (PASS) | 1/3 | PASS | 0.55676 | PASS | 0.0010541 | 0.0010111 | 0.042542 | PASS | PASS |
| HMM-A | 2 | IMOEX | 20 | 2/2 (PASS) | 1/3 | PASS | 0.81934 | FAIL | 0.0049555 | 0.0040208 | 0.23248 | FAIL | FAIL |
| HMM-A | 2 | NASDAQ100_INDEX | 5 | 2/2 (PASS) | 1/3 | PASS | 0.46299 | PASS | 0.00086747 | 0.00083704 | 0.036351 | PASS | PASS |
| HMM-A | 2 | NASDAQ100_INDEX | 20 | 2/2 (PASS) | 3/1 | PASS | 0.32693 | PASS | 0.0033751 | 0.0034154 | -0.011814 | PASS | PASS |
| HMM-A | 2 | RGBI | 5 | 2/2 (PASS) | 0/4 | PASS | 0.67977 | FAIL | 0.00021042 | 0.00020194 | 0.041963 | PASS | FAIL |
| HMM-A | 2 | RGBI | 20 | 2/2 (PASS) | 0/4 | PASS | 0.63788 | FAIL | 0.0010163 | 0.0008727 | 0.16455 | FAIL | FAIL |
| HMM-A | 2 | SP500_INDEX | 5 | 2/2 (PASS) | 1/3 | PASS | 0.40956 | PASS | 0.00051166 | 0.00048748 | 0.049614 | PASS | PASS |
| HMM-A | 2 | SP500_INDEX | 20 | 2/2 (PASS) | 2/2 | PASS | 0.41478 | PASS | 0.0019499 | 0.0018534 | 0.052041 | FAIL | FAIL |
| HMM-A | 3 | BRENT_FUT_YAHOO | 5 | 3/3 (PASS) | 2/2 | PASS | 0.37581 | PASS | 0.0034295 | 0.0026838 | 0.27788 | FAIL | FAIL |
| HMM-A | 3 | BRENT_FUT_YAHOO | 20 | 3/3 (PASS) | 1/3 | PASS | 0.41534 | PASS | 0.015111 | 0.011504 | 0.31349 | FAIL | FAIL |
| HMM-A | 3 | BTCUSDT_SPOT | 5 | 3/3 (PASS) | 0/4 | PASS | 0.70697 | FAIL | 0.003709 | 0.0032003 | 0.15895 | FAIL | FAIL |
| HMM-A | 3 | BTCUSDT_SPOT | 20 | 3/3 (PASS) | 0/4 | PASS | 0.59262 | PASS | 0.022465 | 0.014035 | 0.60063 | FAIL | FAIL |
| HMM-A | 3 | CNYRUB_TOM | 5 | 3/3 (PASS) | 2/2 | PASS | 0.46248 | PASS | 0.00059916 | 0.00047549 | 0.26009 | FAIL | FAIL |
| HMM-A | 3 | CNYRUB_TOM | 20 | 3/3 (PASS) | 2/2 | PASS | 0.6197 | FAIL | 0.0023991 | 0.0020575 | 0.16604 | FAIL | FAIL |
| HMM-A | 3 | COPPER_FUT_YAHOO | 5 | 3/3 (PASS) | 2/2 | PASS | 0.54652 | PASS | 0.0015982 | 0.0014473 | 0.10422 | FAIL | FAIL |
| HMM-A | 3 | COPPER_FUT_YAHOO | 20 | 3/3 (PASS) | 3/1 | PASS | 0.47511 | PASS | 0.0050481 | 0.0041086 | 0.22868 | FAIL | FAIL |
| HMM-A | 3 | ETHUSDT_SPOT | 5 | 3/3 (PASS) | 1/3 | PASS | 0.83407 | FAIL | 0.0074741 | 0.0068181 | 0.096206 | FAIL | FAIL |
| HMM-A | 3 | ETHUSDT_SPOT | 20 | 3/3 (PASS) | 1/3 | PASS | 0.74871 | FAIL | 0.033349 | 0.029081 | 0.14675 | FAIL | FAIL |
| HMM-A | 3 | GOLD_FUT_YAHOO | 5 | 3/3 (PASS) | 4/0 | PASS | 0.73891 | FAIL | 0.00091554 | 0.00089222 | 0.026131 | PASS | FAIL |
| HMM-A | 3 | GOLD_FUT_YAHOO | 20 | 3/3 (PASS) | 4/0 | PASS | 0.67033 | FAIL | 0.0034918 | 0.0029638 | 0.17817 | FAIL | FAIL |
| HMM-A | 3 | IMOEX | 5 | 3/3 (PASS) | 1/3 | PASS | 0.42248 | PASS | 0.0013186 | 0.0010111 | 0.3042 | FAIL | FAIL |
| HMM-A | 3 | IMOEX | 20 | 3/3 (PASS) | 1/3 | PASS | 0.5428 | PASS | 0.0059823 | 0.0040208 | 0.48785 | FAIL | FAIL |
| HMM-A | 3 | NASDAQ100_INDEX | 5 | 3/3 (PASS) | 1/3 | PASS | 0.5333 | PASS | 0.00085175 | 0.00083704 | 0.017565 | PASS | PASS |
| HMM-A | 3 | NASDAQ100_INDEX | 20 | 3/3 (PASS) | 2/2 | PASS | 0.42054 | PASS | 0.0038413 | 0.0034154 | 0.12469 | FAIL | FAIL |
| HMM-A | 3 | RGBI | 5 | 3/3 (PASS) | 0/4 | PASS | 0.61922 | FAIL | 0.00025875 | 0.00020194 | 0.28132 | FAIL | FAIL |
| HMM-A | 3 | RGBI | 20 | 3/3 (PASS) | 0/4 | PASS | 0.47978 | PASS | 0.0013643 | 0.0008727 | 0.56328 | FAIL | FAIL |
| HMM-A | 3 | SP500_INDEX | 5 | 3/3 (PASS) | 2/2 | PASS | 0.57269 | PASS | 0.00055096 | 0.00048748 | 0.13023 | FAIL | FAIL |
| HMM-A | 3 | SP500_INDEX | 20 | 3/3 (PASS) | 2/2 | PASS | 0.49053 | PASS | 0.0023634 | 0.0018534 | 0.27517 | FAIL | FAIL |
| HMM-B | 2 | BRENT_FUT_YAHOO | 5 | 2/2 (PASS) | 1/3 | PASS | 0.40968 | PASS | 0.0027303 | 0.0026838 | 0.017345 | PASS | PASS |
| HMM-B | 2 | BRENT_FUT_YAHOO | 20 | 2/2 (PASS) | 2/2 | PASS | 0.41514 | PASS | 0.012057 | 0.011504 | 0.048027 | PASS | PASS |
| HMM-B | 2 | BTCUSDT_SPOT | 5 | 2/2 (PASS) | 1/3 | PASS | 0.51161 | PASS | 0.0035888 | 0.0032003 | 0.12142 | FAIL | FAIL |
| HMM-B | 2 | BTCUSDT_SPOT | 20 | 2/2 (PASS) | 1/3 | PASS | 0.45456 | PASS | 0.020111 | 0.014035 | 0.43288 | FAIL | FAIL |
| HMM-B | 2 | CNYRUB_TOM | 5 | 2/2 (PASS) | 1/3 | PASS | 0.86578 | FAIL | 0.00053801 | 0.00047549 | 0.13149 | FAIL | FAIL |
| HMM-B | 2 | CNYRUB_TOM | 20 | 2/2 (PASS) | 1/3 | PASS | 0.84983 | FAIL | 0.0027532 | 0.0020575 | 0.33813 | FAIL | FAIL |
| HMM-B | 2 | COPPER_FUT_YAHOO | 5 | 2/2 (PASS) | 3/1 | PASS | 0.57487 | PASS | 0.0015141 | 0.0014473 | 0.046103 | PASS | PASS |
| HMM-B | 2 | COPPER_FUT_YAHOO | 20 | 2/2 (PASS) | 3/1 | PASS | 0.59351 | PASS | 0.0050039 | 0.0041086 | 0.21792 | FAIL | FAIL |
| HMM-B | 2 | ETHUSDT_SPOT | 5 | 2/2 (PASS) | 1/3 | PASS | 0.7398 | FAIL | 0.0068685 | 0.0068181 | 0.007392 | PASS | FAIL |
| HMM-B | 2 | ETHUSDT_SPOT | 20 | 2/2 (PASS) | 1/3 | PASS | 0.67415 | FAIL | 0.028074 | 0.029081 | -0.034643 | PASS | FAIL |
| HMM-B | 2 | GOLD_FUT_YAHOO | 5 | 2/2 (PASS) | 3/1 | PASS | 0.48121 | PASS | 0.00087656 | 0.00089222 | -0.017559 | PASS | PASS |
| HMM-B | 2 | GOLD_FUT_YAHOO | 20 | 2/2 (PASS) | 4/0 | PASS | 0.47145 | PASS | 0.0025361 | 0.0029638 | -0.14432 | PASS | PASS |
| HMM-B | 2 | IMOEX | 5 | 2/2 (PASS) | 2/2 | PASS | 0.68252 | FAIL | 0.0010398 | 0.0010111 | 0.028468 | PASS | FAIL |
| HMM-B | 2 | IMOEX | 20 | 2/2 (PASS) | 2/2 | PASS | 0.65012 | FAIL | 0.0052286 | 0.0040208 | 0.3004 | FAIL | FAIL |
| HMM-B | 2 | NASDAQ100_INDEX | 5 | 2/2 (PASS) | 1/3 | PASS | 0.8436 | FAIL | 0.00088711 | 0.00083704 | 0.05981 | FAIL | FAIL |
| HMM-B | 2 | NASDAQ100_INDEX | 20 | 2/2 (PASS) | 2/2 | PASS | 0.54644 | PASS | 0.0032031 | 0.0034154 | -0.062149 | PASS | PASS |
| HMM-B | 2 | RGBI | 5 | 2/2 (PASS) | 1/3 | PASS | 0.75455 | FAIL | 0.00020786 | 0.00020194 | 0.029311 | PASS | FAIL |
| HMM-B | 2 | RGBI | 20 | 2/2 (PASS) | 1/3 | PASS | 0.54531 | PASS | 0.0010342 | 0.0008727 | 0.18502 | FAIL | FAIL |
| HMM-B | 2 | SP500_INDEX | 5 | 2/2 (PASS) | 2/2 | PASS | 0.75897 | FAIL | 0.00052603 | 0.00048748 | 0.079091 | FAIL | FAIL |
| HMM-B | 2 | SP500_INDEX | 20 | 2/2 (PASS) | 2/2 | PASS | 0.50898 | PASS | 0.0017728 | 0.0018534 | -0.043475 | PASS | PASS |
| HMM-B | 3 | BRENT_FUT_YAHOO | 5 | 3/3 (PASS) | 1/3 | PASS | 0.47171 | PASS | 0.0036507 | 0.0026838 | 0.36027 | FAIL | FAIL |
| HMM-B | 3 | BRENT_FUT_YAHOO | 20 | 3/3 (PASS) | 2/2 | PASS | 0.5267 | PASS | 0.018001 | 0.011504 | 0.56474 | FAIL | FAIL |
| HMM-B | 3 | BTCUSDT_SPOT | 5 | 3/3 (PASS) | 2/2 | PASS | 0.45011 | PASS | 0.0038524 | 0.0032003 | 0.20377 | FAIL | FAIL |
| HMM-B | 3 | BTCUSDT_SPOT | 20 | 3/3 (PASS) | 3/1 | PASS | 0.45051 | PASS | 0.024926 | 0.014035 | 0.77595 | FAIL | FAIL |
| HMM-B | 3 | CNYRUB_TOM | 5 | 3/3 (PASS) | 2/2 | PASS | 0.84168 | FAIL | 0.00063426 | 0.00047549 | 0.33391 | FAIL | FAIL |
| HMM-B | 3 | CNYRUB_TOM | 20 | 3/3 (PASS) | 2/2 | PASS | 0.8423 | FAIL | 0.0041915 | 0.0020575 | 1.0372 | FAIL | FAIL |
| HMM-B | 3 | COPPER_FUT_YAHOO | 5 | 3/3 (PASS) | 3/1 | PASS | 0.68953 | FAIL | 0.0015966 | 0.0014473 | 0.10314 | FAIL | FAIL |
| HMM-B | 3 | COPPER_FUT_YAHOO | 20 | 3/3 (PASS) | 3/1 | PASS | 0.54628 | PASS | 0.0062244 | 0.0041086 | 0.51498 | FAIL | FAIL |
| HMM-B | 3 | ETHUSDT_SPOT | 5 | 3/3 (PASS) | 2/2 | PASS | 0.6333 | FAIL | 0.007341 | 0.0068181 | 0.076684 | FAIL | FAIL |
| HMM-B | 3 | ETHUSDT_SPOT | 20 | 3/3 (PASS) | 2/2 | PASS | 0.64281 | FAIL | 0.033971 | 0.029081 | 0.16812 | FAIL | FAIL |
| HMM-B | 3 | GOLD_FUT_YAHOO | 5 | 3/3 (PASS) | 4/0 | PASS | 0.5001 | PASS | 0.0009099 | 0.00089222 | 0.019818 | PASS | PASS |
| HMM-B | 3 | GOLD_FUT_YAHOO | 20 | 3/3 (PASS) | 4/0 | PASS | 0.52087 | PASS | 0.0036583 | 0.0029638 | 0.23434 | FAIL | FAIL |
| HMM-B | 3 | IMOEX | 5 | 3/3 (PASS) | 1/3 | PASS | 0.64993 | FAIL | 0.001411 | 0.0010111 | 0.39552 | FAIL | FAIL |
| HMM-B | 3 | IMOEX | 20 | 3/3 (PASS) | 1/3 | PASS | 0.45941 | PASS | 0.0073155 | 0.0040208 | 0.81944 | FAIL | FAIL |
| HMM-B | 3 | NASDAQ100_INDEX | 5 | 3/3 (PASS) | 1/3 | PASS | 0.72849 | FAIL | 0.00086617 | 0.00083704 | 0.034797 | PASS | FAIL |
| HMM-B | 3 | NASDAQ100_INDEX | 20 | 3/3 (PASS) | 3/1 | PASS | 0.59845 | PASS | 0.0038103 | 0.0034154 | 0.11563 | FAIL | FAIL |
| HMM-B | 3 | RGBI | 5 | 3/3 (PASS) | 1/3 | PASS | 0.74834 | FAIL | 0.00027242 | 0.00020194 | 0.349 | FAIL | FAIL |
| HMM-B | 3 | RGBI | 20 | 3/3 (PASS) | 1/3 | PASS | 0.6655 | FAIL | 0.0013431 | 0.0008727 | 0.53907 | FAIL | FAIL |
| HMM-B | 3 | SP500_INDEX | 5 | 3/3 (PASS) | 2/2 | PASS | 0.76181 | FAIL | 0.0005502 | 0.00048748 | 0.12868 | FAIL | FAIL |
| HMM-B | 3 | SP500_INDEX | 20 | 3/3 (PASS) | 3/1 | PASS | 0.45385 | PASS | 0.0021515 | 0.0018534 | 0.16081 | FAIL | FAIL |

## Branch summary by K

| Branch | K | Cells | State support | Direction | Concentration | 2024+ MSE | All stability gates |
|---|---:|---:|---:|---:|---:|---:|---:|
| HMM-A | 2 | 20 | 20 | 20 | 9 | 10 | 5 |
| HMM-A | 3 | 20 | 20 | 20 | 13 | 2 | 1 |
| HMM-B | 2 | 20 | 20 | 20 | 11 | 11 | 7 |
| HMM-B | 3 | 20 | 20 | 20 | 10 | 2 | 1 |

## Support and invalid-fit diagnostics

- State-period support rows: 800.
- Failed state-period ESS>=60 rows: 60.
- Each HMM state must reach Kish ESS>=60 in at least 3 of 4 registered periods for a target cell to pass support.
- Invalid fold/K fits: 1360.
- Train-state posterior mass and Kish ESS are stored in fold_hmm_fits.
- Train-state support failures (mass < 0.05 or ESS < 60.0): 1418.
- Train-state support is reported as a fold/K diagnostic; no state is deleted and no model is refit to a reduced K.
- Full Hungarian cost matrices and current-to-canonical assignments are stored in state_alignment.

## Owner-reviewed outcome and phase status

**Verdict: HMM-A and HMM-B are KILLED** for the registered specifications. Across the 80 target cells, no cell simultaneously passes every local stability gate and has raw joint-test p < 0.05. Stability pass counts are HMM-A K2 5/20, HMM-A K3 1/20, HMM-B K2 7/20 and HMM-B K3 1/20. The strongest nominal p-values occur in cells that fail stability, including Brent K3 in HMM-A, where 2024+ relative MSE degradation fails the registered gate.

Fit diagnostics are also material: 412 converged fits from 1,772 fold/K records; 1,360 invalid fits; 1,418 train-state support-failure diagnostics. These do not justify deleting states or changing K after seeing results.

This is a specification-level KILLED verdict, not a universal claim about all HMMs. The 80 raw HMM p-values remain in the prospective 140-hypothesis family. Final Holm(140) is still blocked until the 20 M3 hypotheses are available; no family-level rejection claim is made here.

## Interpretation constraints

- TESTED means the joint incremental HAC calculation completed; it does not mean the null was rejected.
- HMM null: all K-1 filtered-posterior coefficients jointly zero, conditional on all EDA-States membership controls.
- This is conditional association, not causality, trading utility, or evidence of incremental value for a Selector.
- EDA-States K2/K3 branch-level KILLED verdicts do not authorize dropping EDA membership controls.
- HMM branch-level survival is not declared here: statistical gate status remains pending the registered Holm(140) family. Stability-only counts are descriptive, not a survival verdict.
- Invalid fits and missing inputs remain explicit gaps; no interpolation or state deletion.
- The 80 HMM tests are not a complete multiplicity family; use raw EDA and HMM p-values in the eventual Holm(140).

## Machine-readable artifacts

- oos_filtered_posteriors.parquet (or .csv)
- fold_hmm_fits.parquet (or .csv)
- fold_transforms.parquet (or .csv)
- state_alignment.parquet (or .csv)
- target_cell_inference.csv
- source_state_support.csv
- target_cell_stability.csv
- run_metadata.json
