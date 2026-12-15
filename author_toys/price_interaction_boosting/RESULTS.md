# AUTHOR TOY — Price interaction boosting

> NON-RESEARCH / NON-PRODUCTION. This is an author's exploratory toy. It is not part of Global Macro Research, Stage 2, the hypothesis pool, or any trading/portfolio system.

## Question

Can a small gradient-boosting model extract useful out-of-sample information from lagged returns of the target instrument and the other three markets, and does allowing depth-2 conditional splits help over an additive depth-1 model?

## Fixed setup

- Instruments: IMOEX, Brent, CNY/RUB, RGBI. Each instrument is a separate target run.
- Features: one-observation log-return lags 1, 2, 3, 5, 10, 20 for all four instruments; no pre-imposed correlations or hand-built cross terms.
- Targets: forward cumulative log return H1, H5, H20 for each target.
- Models: own-only depth-2; all-assets depth-1 additive stumps; all-assets depth-2 interaction-capable trees.
- Chronological 70/30 split; training labels purged if target end is on/after test start.
- Fixed small GradientBoostingRegressor: 80 estimators, learning rate 0.03, min leaf 30, subsample 0.8, Huber loss, seed 29.
- No hyperparameter search, no significance claims, no portfolio/transaction-cost metrics.

## Feature coverage

- Complete feature rows: 4468
- Rejections: {"stale_or_missing_instrument": 7769, "insufficient_lag_history_or_continuity": 1247}

## OOS metrics

| Target | Horizon | Model | Train N | Test N | MSE | MAE | R² | Direction accuracy |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| IMOEX | H1 | OWN_ONLY_DEPTH2 | 3117 | 1338 | 0.00019426509 | 0.0098692266 | 0.0015 | 0.524 |
| IMOEX | H1 | ALL_ASSETS_ADDITIVE_DEPTH1 | 3117 | 1338 | 0.00019396527 | 0.009872829 | 0.0031 | 0.528 |
| IMOEX | H1 | ALL_ASSETS_INTERACTION_DEPTH2 | 3117 | 1338 | 0.00019382508 | 0.0098797087 | 0.0038 | 0.522 |
| IMOEX | H5 | OWN_ONLY_DEPTH2 | 3110 | 1337 | 0.0010017351 | 0.022756478 | -0.0003 | 0.541 |
| IMOEX | H5 | ALL_ASSETS_ADDITIVE_DEPTH1 | 3110 | 1337 | 0.0009989731 | 0.022701054 | 0.0025 | 0.539 |
| IMOEX | H5 | ALL_ASSETS_INTERACTION_DEPTH2 | 3110 | 1337 | 0.0010035994 | 0.022786443 | -0.0021 | 0.538 |
| IMOEX | H20 | OWN_ONLY_DEPTH2 | 3085 | 1335 | 0.0040693719 | 0.048685025 | -0.0202 | 0.540 |
| IMOEX | H20 | ALL_ASSETS_ADDITIVE_DEPTH1 | 3085 | 1335 | 0.0040438833 | 0.048162188 | -0.0138 | 0.555 |
| IMOEX | H20 | ALL_ASSETS_INTERACTION_DEPTH2 | 3085 | 1335 | 0.0040738559 | 0.048472299 | -0.0213 | 0.550 |
| BRENT | H1 | OWN_ONLY_DEPTH2 | 3096 | 1328 | 0.00053682554 | 0.01639797 | 0.0083 | 0.516 |
| BRENT | H1 | ALL_ASSETS_ADDITIVE_DEPTH1 | 3096 | 1328 | 0.00053955894 | 0.0164164 | 0.0032 | 0.517 |
| BRENT | H1 | ALL_ASSETS_INTERACTION_DEPTH2 | 3096 | 1328 | 0.0005409119 | 0.016464661 | 0.0007 | 0.509 |
| BRENT | H5 | OWN_ONLY_DEPTH2 | 3046 | 1308 | 0.0024792666 | 0.036647259 | -0.0199 | 0.479 |
| BRENT | H5 | ALL_ASSETS_ADDITIVE_DEPTH1 | 3046 | 1308 | 0.0024401173 | 0.036353141 | -0.0038 | 0.526 |
| BRENT | H5 | ALL_ASSETS_INTERACTION_DEPTH2 | 3046 | 1308 | 0.0024503508 | 0.036390976 | -0.0080 | 0.518 |
| BRENT | H20 | OWN_ONLY_DEPTH2 | 2877 | 1246 | 0.0087476175 | 0.066767347 | -0.0199 | 0.497 |
| BRENT | H20 | ALL_ASSETS_ADDITIVE_DEPTH1 | 2877 | 1246 | 0.0087017212 | 0.066502862 | -0.0145 | 0.450 |
| BRENT | H20 | ALL_ASSETS_INTERACTION_DEPTH2 | 2877 | 1246 | 0.0088489841 | 0.067345937 | -0.0317 | 0.437 |
| CNYRUB | H1 | OWN_ONLY_DEPTH2 | 3124 | 1340 | 0.00010027829 | 0.0072076179 | -0.0063 | 0.518 |
| CNYRUB | H1 | ALL_ASSETS_ADDITIVE_DEPTH1 | 3124 | 1340 | 9.9572363e-05 | 0.0071776115 | 0.0008 | 0.518 |
| CNYRUB | H1 | ALL_ASSETS_INTERACTION_DEPTH2 | 3124 | 1340 | 0.00010029994 | 0.0072054174 | -0.0065 | 0.514 |
| CNYRUB | H5 | OWN_ONLY_DEPTH2 | 3120 | 1340 | 0.00049576955 | 0.016719096 | -0.0267 | 0.494 |
| CNYRUB | H5 | ALL_ASSETS_ADDITIVE_DEPTH1 | 3120 | 1340 | 0.00049147671 | 0.016582157 | -0.0178 | 0.511 |
| CNYRUB | H5 | ALL_ASSETS_INTERACTION_DEPTH2 | 3120 | 1340 | 0.00049846507 | 0.016719312 | -0.0323 | 0.511 |
| CNYRUB | H20 | OWN_ONLY_DEPTH2 | 3095 | 1339 | 0.0020347677 | 0.034915646 | 0.0050 | 0.537 |
| CNYRUB | H20 | ALL_ASSETS_ADDITIVE_DEPTH1 | 3095 | 1339 | 0.0019815974 | 0.03423696 | 0.0310 | 0.571 |
| CNYRUB | H20 | ALL_ASSETS_INTERACTION_DEPTH2 | 3095 | 1339 | 0.0019860685 | 0.034284139 | 0.0288 | 0.568 |
| RGBI | H1 | OWN_ONLY_DEPTH2 | 3103 | 1332 | 2.0024312e-05 | 0.002759248 | 0.0092 | 0.513 |
| RGBI | H1 | ALL_ASSETS_ADDITIVE_DEPTH1 | 3103 | 1332 | 2.0185157e-05 | 0.0027623444 | 0.0013 | 0.500 |
| RGBI | H1 | ALL_ASSETS_INTERACTION_DEPTH2 | 3103 | 1332 | 2.0334095e-05 | 0.0027714199 | -0.0061 | 0.531 |
| RGBI | H5 | OWN_ONLY_DEPTH2 | 3082 | 1325 | 0.00014619796 | 0.0083925146 | -0.0227 | 0.446 |
| RGBI | H5 | ALL_ASSETS_ADDITIVE_DEPTH1 | 3082 | 1325 | 0.00014412825 | 0.0083627389 | -0.0083 | 0.423 |
| RGBI | H5 | ALL_ASSETS_INTERACTION_DEPTH2 | 3082 | 1325 | 0.0001439991 | 0.0083686314 | -0.0073 | 0.545 |
| RGBI | H20 | OWN_ONLY_DEPTH2 | 3043 | 1317 | 0.00064112232 | 0.019308418 | -0.0320 | 0.555 |
| RGBI | H20 | ALL_ASSETS_ADDITIVE_DEPTH1 | 3043 | 1317 | 0.0006272298 | 0.019080282 | -0.0096 | 0.582 |
| RGBI | H20 | ALL_ASSETS_INTERACTION_DEPTH2 | 3043 | 1317 | 0.00062768203 | 0.01906793 | -0.0103 | 0.578 |

## Top features by impurity importance

Importance is a model-internal ranking, not a causal or inferential measure.

### BRENT H1 / ALL_ASSETS_ADDITIVE_DEPTH1
- rgbi_ret_lag20: 0.2020
- brent_ret_lag1: 0.1341
- cnyrub_ret_lag10: 0.1149
- rgbi_ret_lag1: 0.0995
- cnyrub_ret_lag2: 0.0940
- imoex_ret_lag3: 0.0922
- brent_ret_lag20: 0.0835
- cnyrub_ret_lag5: 0.0537

### BRENT H1 / ALL_ASSETS_INTERACTION_DEPTH2
- rgbi_ret_lag20: 0.1230
- cnyrub_ret_lag2: 0.1056
- brent_ret_lag1: 0.1043
- cnyrub_ret_lag10: 0.0800
- rgbi_ret_lag1: 0.0777
- imoex_ret_lag3: 0.0717
- brent_ret_lag20: 0.0540
- cnyrub_ret_lag5: 0.0518

### BRENT H5 / ALL_ASSETS_ADDITIVE_DEPTH1
- cnyrub_ret_lag20: 0.1769
- rgbi_ret_lag10: 0.1389
- rgbi_ret_lag1: 0.1111
- cnyrub_ret_lag3: 0.1074
- brent_ret_lag20: 0.1044
- brent_ret_lag10: 0.1026
- imoex_ret_lag1: 0.0970
- rgbi_ret_lag5: 0.0466

### BRENT H5 / ALL_ASSETS_INTERACTION_DEPTH2
- cnyrub_ret_lag20: 0.1092
- brent_ret_lag20: 0.1028
- imoex_ret_lag1: 0.1016
- rgbi_ret_lag1: 0.0849
- rgbi_ret_lag10: 0.0807
- cnyrub_ret_lag3: 0.0724
- brent_ret_lag10: 0.0652
- rgbi_ret_lag5: 0.0524

### BRENT H20 / ALL_ASSETS_ADDITIVE_DEPTH1
- brent_ret_lag10: 0.2245
- cnyrub_ret_lag1: 0.1193
- brent_ret_lag3: 0.1167
- cnyrub_ret_lag10: 0.1094
- brent_ret_lag20: 0.1066
- brent_ret_lag2: 0.0714
- cnyrub_ret_lag2: 0.0518
- rgbi_ret_lag1: 0.0411

### BRENT H20 / ALL_ASSETS_INTERACTION_DEPTH2
- brent_ret_lag10: 0.1304
- cnyrub_ret_lag10: 0.1000
- brent_ret_lag20: 0.0978
- cnyrub_ret_lag1: 0.0904
- brent_ret_lag2: 0.0811
- brent_ret_lag3: 0.0723
- rgbi_ret_lag20: 0.0436
- cnyrub_ret_lag2: 0.0435

### CNYRUB H1 / ALL_ASSETS_ADDITIVE_DEPTH1
- cnyrub_ret_lag20: 0.4057
- cnyrub_ret_lag3: 0.2409
- brent_ret_lag1: 0.1267
- imoex_ret_lag3: 0.0905
- imoex_ret_lag2: 0.0475
- rgbi_ret_lag2: 0.0249
- brent_ret_lag3: 0.0180
- rgbi_ret_lag10: 0.0164

### CNYRUB H1 / ALL_ASSETS_INTERACTION_DEPTH2
- cnyrub_ret_lag20: 0.2315
- cnyrub_ret_lag3: 0.1516
- brent_ret_lag1: 0.0996
- imoex_ret_lag3: 0.0884
- cnyrub_ret_lag10: 0.0681
- rgbi_ret_lag1: 0.0552
- rgbi_ret_lag2: 0.0384
- imoex_ret_lag2: 0.0371

### CNYRUB H5 / ALL_ASSETS_ADDITIVE_DEPTH1
- rgbi_ret_lag2: 0.1484
- cnyrub_ret_lag20: 0.1369
- brent_ret_lag3: 0.1190
- imoex_ret_lag2: 0.1087
- brent_ret_lag10: 0.1063
- rgbi_ret_lag3: 0.1040
- rgbi_ret_lag10: 0.0937
- rgbi_ret_lag5: 0.0617

### CNYRUB H5 / ALL_ASSETS_INTERACTION_DEPTH2
- imoex_ret_lag2: 0.1216
- cnyrub_ret_lag20: 0.1133
- rgbi_ret_lag2: 0.1018
- brent_ret_lag3: 0.0953
- brent_ret_lag10: 0.0896
- rgbi_ret_lag3: 0.0877
- rgbi_ret_lag10: 0.0711
- rgbi_ret_lag5: 0.0567

### CNYRUB H20 / ALL_ASSETS_ADDITIVE_DEPTH1
- brent_ret_lag3: 0.2809
- cnyrub_ret_lag20: 0.1305
- brent_ret_lag10: 0.1120
- brent_ret_lag2: 0.0959
- rgbi_ret_lag2: 0.0798
- rgbi_ret_lag1: 0.0676
- brent_ret_lag5: 0.0648
- brent_ret_lag1: 0.0550

### CNYRUB H20 / ALL_ASSETS_INTERACTION_DEPTH2
- brent_ret_lag3: 0.2013
- brent_ret_lag10: 0.1308
- cnyrub_ret_lag20: 0.0927
- brent_ret_lag2: 0.0841
- rgbi_ret_lag2: 0.0820
- brent_ret_lag1: 0.0667
- brent_ret_lag5: 0.0638
- rgbi_ret_lag1: 0.0633

### IMOEX H1 / ALL_ASSETS_ADDITIVE_DEPTH1
- rgbi_ret_lag5: 0.3315
- brent_ret_lag1: 0.1204
- imoex_ret_lag3: 0.0965
- cnyrub_ret_lag3: 0.0890
- brent_ret_lag5: 0.0738
- rgbi_ret_lag1: 0.0525
- cnyrub_ret_lag1: 0.0484
- rgbi_ret_lag20: 0.0417

### IMOEX H1 / ALL_ASSETS_INTERACTION_DEPTH2
- rgbi_ret_lag5: 0.1920
- brent_ret_lag5: 0.0968
- brent_ret_lag1: 0.0886
- imoex_ret_lag3: 0.0691
- rgbi_ret_lag1: 0.0615
- cnyrub_ret_lag1: 0.0609
- cnyrub_ret_lag3: 0.0607
- rgbi_ret_lag20: 0.0513

### IMOEX H5 / ALL_ASSETS_ADDITIVE_DEPTH1
- cnyrub_ret_lag10: 0.4435
- rgbi_ret_lag1: 0.2533
- brent_ret_lag1: 0.1174
- imoex_ret_lag10: 0.0661
- rgbi_ret_lag10: 0.0511
- brent_ret_lag2: 0.0205
- brent_ret_lag5: 0.0113
- imoex_ret_lag2: 0.0110

### IMOEX H5 / ALL_ASSETS_INTERACTION_DEPTH2
- cnyrub_ret_lag10: 0.2301
- rgbi_ret_lag1: 0.1348
- brent_ret_lag1: 0.0979
- rgbi_ret_lag20: 0.0839
- imoex_ret_lag10: 0.0698
- rgbi_ret_lag10: 0.0394
- brent_ret_lag2: 0.0346
- cnyrub_ret_lag1: 0.0329

### IMOEX H20 / ALL_ASSETS_ADDITIVE_DEPTH1
- cnyrub_ret_lag10: 0.4125
- cnyrub_ret_lag5: 0.2434
- cnyrub_ret_lag3: 0.0709
- brent_ret_lag10: 0.0678
- rgbi_ret_lag2: 0.0472
- rgbi_ret_lag10: 0.0373
- imoex_ret_lag1: 0.0341
- rgbi_ret_lag5: 0.0243

### IMOEX H20 / ALL_ASSETS_INTERACTION_DEPTH2
- cnyrub_ret_lag10: 0.1688
- cnyrub_ret_lag5: 0.1181
- imoex_ret_lag2: 0.0868
- rgbi_ret_lag5: 0.0808
- cnyrub_ret_lag20: 0.0680
- rgbi_ret_lag2: 0.0677
- cnyrub_ret_lag3: 0.0661
- imoex_ret_lag1: 0.0479

### RGBI H1 / ALL_ASSETS_ADDITIVE_DEPTH1
- rgbi_ret_lag1: 0.3700
- brent_ret_lag1: 0.1574
- imoex_ret_lag5: 0.1111
- imoex_ret_lag3: 0.0780
- rgbi_ret_lag3: 0.0695
- rgbi_ret_lag10: 0.0524
- cnyrub_ret_lag20: 0.0398
- brent_ret_lag5: 0.0396

### RGBI H1 / ALL_ASSETS_INTERACTION_DEPTH2
- rgbi_ret_lag1: 0.2062
- brent_ret_lag1: 0.1045
- rgbi_ret_lag10: 0.0777
- imoex_ret_lag5: 0.0738
- imoex_ret_lag3: 0.0630
- rgbi_ret_lag2: 0.0595
- cnyrub_ret_lag20: 0.0465
- brent_ret_lag10: 0.0458

### RGBI H5 / ALL_ASSETS_ADDITIVE_DEPTH1
- brent_ret_lag10: 0.1856
- cnyrub_ret_lag20: 0.1290
- rgbi_ret_lag1: 0.1206
- brent_ret_lag3: 0.1083
- brent_ret_lag1: 0.0919
- brent_ret_lag2: 0.0821
- cnyrub_ret_lag2: 0.0540
- brent_ret_lag5: 0.0463

### RGBI H5 / ALL_ASSETS_INTERACTION_DEPTH2
- brent_ret_lag10: 0.1231
- brent_ret_lag3: 0.1033
- rgbi_ret_lag1: 0.0991
- brent_ret_lag2: 0.0888
- cnyrub_ret_lag20: 0.0883
- brent_ret_lag1: 0.0707
- brent_ret_lag5: 0.0608
- cnyrub_ret_lag2: 0.0515

### RGBI H20 / ALL_ASSETS_ADDITIVE_DEPTH1
- cnyrub_ret_lag10: 0.1639
- brent_ret_lag3: 0.1554
- cnyrub_ret_lag3: 0.1027
- rgbi_ret_lag20: 0.1021
- cnyrub_ret_lag2: 0.0991
- brent_ret_lag10: 0.0741
- brent_ret_lag5: 0.0723
- cnyrub_ret_lag1: 0.0589

### RGBI H20 / ALL_ASSETS_INTERACTION_DEPTH2
- brent_ret_lag3: 0.1283
- cnyrub_ret_lag10: 0.1046
- brent_ret_lag5: 0.0839
- cnyrub_ret_lag3: 0.0760
- rgbi_ret_lag20: 0.0710
- brent_ret_lag10: 0.0708
- cnyrub_ret_lag1: 0.0705
- cnyrub_ret_lag2: 0.0687

## Cross-instrument conditional split diagnostics

A path is counted when a depth-2 tree first splits on one instrument and a child split uses another instrument. This says the fitted trees used conditional partitions; it does not prove a robust economic interaction.

- IMOEX H1: cross-instrument two-split paths 87/109 (79.8%); pairs={"brent|imoex": 20, "brent|rgbi": 20, "cnyrub|rgbi": 18, "imoex|rgbi": 12, "brent|cnyrub": 10, "cnyrub|imoex": 7}
- IMOEX H5: cross-instrument two-split paths 91/118 (77.1%); pairs={"cnyrub|rgbi": 24, "brent|cnyrub": 19, "brent|rgbi": 15, "imoex|rgbi": 15, "cnyrub|imoex": 11, "brent|imoex": 7}
- IMOEX H20: cross-instrument two-split paths 100/131 (76.3%); pairs={"cnyrub|rgbi": 39, "cnyrub|imoex": 26, "brent|cnyrub": 15, "brent|imoex": 12, "brent|rgbi": 4, "imoex|rgbi": 4}
- BRENT H1: cross-instrument two-split paths 100/134 (74.6%); pairs={"brent|rgbi": 31, "cnyrub|rgbi": 22, "brent|cnyrub": 17, "brent|imoex": 10, "cnyrub|imoex": 10, "imoex|rgbi": 10}
- BRENT H5: cross-instrument two-split paths 93/124 (75.0%); pairs={"brent|rgbi": 21, "brent|imoex": 18, "cnyrub|rgbi": 16, "imoex|rgbi": 16, "brent|cnyrub": 12, "cnyrub|imoex": 10}
- BRENT H20: cross-instrument two-split paths 107/143 (74.8%); pairs={"brent|cnyrub": 50, "brent|rgbi": 26, "brent|imoex": 14, "cnyrub|imoex": 9, "cnyrub|rgbi": 6, "imoex|rgbi": 2}
- CNYRUB H1: cross-instrument two-split paths 94/124 (75.8%); pairs={"cnyrub|rgbi": 27, "brent|cnyrub": 18, "cnyrub|imoex": 17, "brent|rgbi": 13, "brent|imoex": 10, "imoex|rgbi": 9}
- CNYRUB H5: cross-instrument two-split paths 88/119 (73.9%); pairs={"brent|rgbi": 23, "cnyrub|rgbi": 17, "cnyrub|imoex": 15, "brent|cnyrub": 12, "imoex|rgbi": 11, "brent|imoex": 10}
- CNYRUB H20: cross-instrument two-split paths 79/125 (63.2%); pairs={"brent|cnyrub": 36, "brent|rgbi": 25, "cnyrub|rgbi": 14, "cnyrub|imoex": 2, "brent|imoex": 1, "imoex|rgbi": 1}
- RGBI H1: cross-instrument two-split paths 103/135 (76.3%); pairs={"brent|rgbi": 28, "cnyrub|rgbi": 21, "imoex|rgbi": 21, "brent|imoex": 20, "cnyrub|imoex": 8, "brent|cnyrub": 5}
- RGBI H5: cross-instrument two-split paths 87/139 (62.6%); pairs={"brent|cnyrub": 26, "brent|rgbi": 21, "brent|imoex": 16, "cnyrub|rgbi": 13, "cnyrub|imoex": 6, "imoex|rgbi": 5}
- RGBI H20: cross-instrument two-split paths 98/136 (72.1%); pairs={"brent|cnyrub": 49, "brent|rgbi": 23, "cnyrub|rgbi": 15, "cnyrub|imoex": 7, "brent|imoex": 3, "imoex|rgbi": 1}

## Interpretation limits

- Better test MSE for depth-2 than depth-1 is exploratory evidence that conditional nonlinear splits may help in this one chronological holdout.
- It is not proof of causality, stable alpha, a market regime, or tradable profitability.
- A single holdout and fixed model are deliberately used to keep this a toy, not a research program.
- Do not move results into Global Macro Research or the hypothesis pool without a separately approved research design.
