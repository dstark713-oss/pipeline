# H6 EDA-States — complete walk-forward report

## Run and coverage

- Run UTC: 2026-12-22T01:13:03.306176+00:00
- Code commit: 089f3d01a3136fab8edae724145f0a0a616b8c12
- Canonical decision rows: 13484
- Monthly expanding folds: 443
- EDA tests emitted: 40 / 40
- Joint tests with status TESTED: 40 / 40
- Source-state-period diagnostics: 4000
- Target-cell stability rows: 40
- Raw p-values below 0.05 (unadjusted): 33
- Holm-adjusted significance: NOT AVAILABLE; the prospective 140-test family is incomplete.
- No significance claim is made from unadjusted p-values.
- Inference is conditional association, not causality or a trading signal.
- Memberships are deterministic fuzzy ECDF weights, not posterior probabilities.

## Gate definitions

- Source support: every source-instrument/state must have Kish ESS >= 60 in at least 3 of 4 registered periods.
- Direction consistency: the dominant sign must occur in at least 2 periods.
- Positive-contribution concentration: maximum period share <= 0.60.
- 2024+ relative MSE degradation: model MSE / unconditional-baseline MSE - 1 <= 0.05.
- A target cell passes only when all four gates pass.

## Gate summary by K

| K | Cells | Support pass | Direction pass | Concentration pass | 2024+ MSE pass | All gates pass |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 20 | 20 | 20 | 12 | 11 | 6 |
| 3 | 20 | 20 | 20 | 14 | 3 | 2 |

## Statistical inference: all 40 registered EDA tests

P-values are raw and unadjusted. Coefficients follow the fixed design-column order:
- K2: high membership for each source instrument in TARGET_IDS order: IMOEX:high, RGBI:high, CNYRUB_TOM:high, SP500_INDEX:high, NASDAQ100_INDEX:high, BTCUSDT_SPOT:high, ETHUSDT_SPOT:high, BRENT_FUT_YAHOO:high, GOLD_FUT_YAHOO:high, COPPER_FUT_YAHOO:high
- K3: mid then high membership for each source instrument in TARGET_IDS order: IMOEX:mid,high, RGBI:mid,high, CNYRUB_TOM:mid,high, SP500_INDEX:mid,high, NASDAQ100_INDEX:mid,high, BTCUSDT_SPOT:mid,high, ETHUSDT_SPOT:mid,high, BRENT_FUT_YAHOO:mid,high, GOLD_FUT_YAHOO:mid,high, COPPER_FUT_YAHOO:mid,high

| Test | Status | N OOS | HAC lag | Wald chi-square | df | Raw p | Coefficients |
|---|---|---:|---:|---:|---:|---:|---|
| EDA|BRENT_FUT_YAHOO|H5|K2 | TESTED | 2239 | 4 | 23.18 | 10 | 0.01012 | [0.00615, -0.0149, -0.0111, -0.0638, 0.0453, 0.00955, -0.00967, 0.0249, -0.00997, 0.0353] |
| EDA|BRENT_FUT_YAHOO|H20|K2 | TESTED | 2222 | 19 | 24.17 | 10 | 0.007158 | [0.0358, -0.00963, -0.0777, -0.233, 0.225, 0.048, -0.046, 0.0581, -0.00608, 0.163] |
| EDA|BTCUSDT_SPOT|H5|K2 | TESTED | 2246 | 4 | 16.78 | 10 | 0.07929 | [0.00231, -0.0307, -0.00329, 0.035, -0.0537, -0.00946, 0.0234, 0.0291, -0.00214, 0.00228] |
| EDA|BTCUSDT_SPOT|H20|K2 | TESTED | 2246 | 19 | 19.9 | 10 | 0.03018 | [0.003, -0.112, 0.00159, 0.155, -0.222, -0.0232, 0.121, 0.11, 0.00864, -0.0301] |
| EDA|CNYRUB_TOM|H5|K2 | TESTED | 2246 | 4 | 17.71 | 10 | 0.06 | [0.002, -0.00567, 0.000792, 0.0163, 0.00176, -0.00877, 0.00811, -0.0229, -0.00268, -0.00384] |
| EDA|CNYRUB_TOM|H20|K2 | TESTED | 2246 | 19 | 20.74 | 10 | 0.02301 | [0.0216, -0.0229, -0.0207, 0.108, -0.033, -0.0212, 0.0168, -0.0937, -0.0168, 0.0117] |
| EDA|COPPER_FUT_YAHOO|H5|K2 | TESTED | 2232 | 4 | 6.912 | 10 | 0.7337 | [-0.00738, 0.0108, -0.00227, -2.58e-05, 0.0099, 0.000417, -0.000815, -0.00767, 0.00792, 0.000862] |
| EDA|COPPER_FUT_YAHOO|H20|K2 | TESTED | 2201 | 19 | 9.004 | 10 | 0.5318 | [-0.0267, 0.0426, 0.00352, -0.0329, 0.0287, -0.00165, 0.0148, 0.0109, 0.0289, -0.0198] |
| EDA|ETHUSDT_SPOT|H5|K2 | TESTED | 2246 | 4 | 28.34 | 10 | 0.001594 | [-0.0169, -0.016, -0.0292, 0.0285, -0.0301, 0.0336, -0.00949, 0.0581, 0.000491, 0.0253] |
| EDA|ETHUSDT_SPOT|H20|K2 | TESTED | 2246 | 19 | 37.09 | 10 | 5.467e-05 | [-0.0866, -0.0488, -0.086, 0.205, -0.18, 0.12, 0.0322, 0.191, 0.00544, 0.0528] |
| EDA|GOLD_FUT_YAHOO|H5|K2 | TESTED | 2239 | 4 | 18.67 | 10 | 0.0447 | [0.00136, 0.0101, -0.00203, 0.00231, 0.00724, 0.00625, -0.00611, -0.0136, 0.00173, -0.00113] |
| EDA|GOLD_FUT_YAHOO|H20|K2 | TESTED | 2222 | 19 | 44.54 | 10 | 2.636e-06 | [0.019, 0.0319, -0.00811, -0.0013, 0.0236, 0.00911, -0.0265, -0.0406, -0.0052, -0.0163] |
| EDA|IMOEX|H5|K2 | TESTED | 2246 | 4 | 28.52 | 10 | 0.001492 | [-0.027, 0.00529, 0.0136, -0.0382, 0.0246, 0.00672, -0.00328, 0.0136, 0.0141, -0.00447] |
| EDA|IMOEX|H20|K2 | TESTED | 2246 | 19 | 36.62 | 10 | 6.593e-05 | [-0.103, 0.0141, 0.0675, -0.161, 0.116, 0.0104, 0.0112, 0.0418, 0.0467, -0.0352] |
| EDA|NASDAQ100_INDEX|H5|K2 | TESTED | 2246 | 4 | 30.74 | 10 | 0.0006474 | [-0.00527, -0.000282, -0.0146, 0.0102, -0.00863, 0.0182, -0.00547, 0.00918, 0.00817, 0.0149] |
| EDA|NASDAQ100_INDEX|H20|K2 | TESTED | 2246 | 19 | 50.88 | 10 | 1.836e-07 | [-0.0169, 0.0066, -0.0356, 0.0425, -0.0501, 0.0661, 0.00374, 0.0392, 0.0373, 0.0296] |
| EDA|RGBI|H5|K2 | TESTED | 2240 | 4 | 37.45 | 10 | 4.729e-05 | [-0.00591, 0.00424, 0.00667, -0.014, 0.00377, 0.00413, -0.000563, 0.0125, 0.00467, -0.00127] |
| EDA|RGBI|H20|K2 | TESTED | 2222 | 19 | 27.52 | 10 | 0.002153 | [-0.00893, 0.0112, 0.0205, -0.043, 0.023, 0.00979, -0.00531, 0.0348, 0.0109, -0.00732] |
| EDA|SP500_INDEX|H5|K2 | TESTED | 2246 | 4 | 20.87 | 10 | 0.02203 | [-0.00447, 0.00461, -0.0117, -0.00124, 0.00164, 0.0114, -0.00508, 0.00647, 0.00506, 0.0143] |
| EDA|SP500_INDEX|H20|K2 | TESTED | 2246 | 19 | 36.08 | 10 | 8.154e-05 | [-0.017, 0.0273, -0.0266, -0.0115, -0.00346, 0.0398, 0.00343, 0.0335, 0.0228, 0.0331] |
| EDA|BRENT_FUT_YAHOO|H5|K3 | TESTED | 2239 | 4 | 47.45 | 20 | 0.000507 | [-0.0139, 0.0348, 0.0269, 0.0132, 0.021, -0.0257, -0.029, -0.0359, 0.0357, 0.0145, 0.00839, 0.0313, -0.0218, -0.0221, 0.00393, 0.0152, -0.00229, -0.00737, 0.0268, 0.0449] |
| EDA|BRENT_FUT_YAHOO|H20|K3 | TESTED | 2222 | 19 | 51.61 | 20 | 0.0001298 | [-0.0083, 0.118, 0.0711, 0.0311, 0.0034, -0.113, -0.0845, -0.193, 0.107, 0.208, 0.0298, 0.138, -0.0707, -0.0785, 0.0238, 0.0115, 0.0125, 0.0294, 0.216, 0.241] |
| EDA|BTCUSDT_SPOT|H5|K3 | TESTED | 2246 | 4 | 27.22 | 20 | 0.1291 | [0.012, 0.00402, 0.00542, -0.0205, -0.00442, 0.00184, 0.0139, 0.0162, -0.0215, -0.0278, 0.0132, -0.0164, -0.000467, 0.0203, 0.0311, 0.0309, -0.00429, 0.00132, 0.0236, 0.00544] |
| EDA|BTCUSDT_SPOT|H20|K3 | TESTED | 2246 | 19 | 42.13 | 20 | 0.00266 | [0.0284, -0.0141, 0.0567, -0.062, -0.0232, 0.0353, 0.0161, 0.0887, -0.0686, -0.142, 0.0234, -0.0045, 0.0208, 0.0905, 0.147, 0.101, -0.0398, 0.0329, 0.133, 0.0367] |
| EDA|CNYRUB_TOM|H5|K3 | TESTED | 2246 | 4 | 36.4 | 20 | 0.0138 | [0.0117, 0.0114, -0.00916, -0.0076, 0.00232, 0.00164, 0.0122, 0.00305, -0.00807, 0.0141, -0.00306, -0.00258, 0.00303, 0.0117, 0.0161, -0.017, -0.000204, 0.00273, -0.00653, -0.0102] |
| EDA|CNYRUB_TOM|H20|K3 | TESTED | 2246 | 19 | 37.27 | 20 | 0.01087 | [0.0236, 0.077, -0.0393, -0.00873, 0.0302, -0.0462, 0.0539, 0.109, -0.0289, -0.0548, 0.0104, 0.00453, 0.0148, 0.0191, 0.0529, -0.059, 0.0121, 0.000423, -0.0239, -0.0136] |
| EDA|COPPER_FUT_YAHOO|H5|K3 | TESTED | 2232 | 4 | 17.68 | 20 | 0.6087 | [0.00277, 0.00158, 0.0137, 0.0148, 0.00667, -0.0035, 0.0159, -0.0045, -0.00936, 0.0155, 0.00033, 0.00847, 0.00217, -0.00556, -3.83e-05, -0.00713, 0.00504, 0.0121, -0.0034, -0.00495] |
| EDA|COPPER_FUT_YAHOO|H20|K3 | TESTED | 2201 | 19 | 29.69 | 20 | 0.07512 | [0.0417, -0.0164, -0.00981, 0.00818, -0.00353, 0.00454, 0.0363, -0.0498, -0.0427, 0.0789, -0.0282, 0.0263, 0.0121, 0.0303, 0.0148, 0.00239, 0.0509, 0.0599, -0.0143, -0.0264] |
| EDA|ETHUSDT_SPOT|H5|K3 | TESTED | 2246 | 4 | 33.33 | 20 | 0.03103 | [0.00823, -0.0148, -0.0273, -0.028, -0.0215, -0.0362, 0.0224, 0.0233, -0.0198, -0.0116, 0.00985, 0.0489, 0.00419, -0.00692, 0.0416, 0.0643, 0.0282, 0.0168, 0.0243, 0.0318] |
| EDA|ETHUSDT_SPOT|H20|K3 | TESTED | 2246 | 19 | 59.01 | 20 | 1.014e-05 | [-0.0422, -0.139, -0.0159, -0.057, -0.0987, -0.0682, 0.0332, 0.168, -0.0599, -0.148, 0.0185, 0.194, 0.0607, 0.00189, 0.184, 0.198, -0.0137, 0.0421, 0.16, 0.148] |
| EDA|GOLD_FUT_YAHOO|H5|K3 | TESTED | 2239 | 4 | 33.37 | 20 | 0.03074 | [0.000361, 0.00325, 0.00785, 0.0108, 0.0018, 0.00201, 0.0046, -0.00343, -0.00336, 0.00822, 0.00419, 0.00162, -0.00389, -0.00506, -0.00469, -0.013, -0.00739, -0.00284, -0.0138, -0.0107] |
| EDA|GOLD_FUT_YAHOO|H20|K3 | TESTED | 2222 | 19 | 57.24 | 20 | 1.887e-05 | [0.024, 0.0195, 0.00714, 0.0212, -0.00214, 0.000177, 0.0124, -0.0141, -0.0141, 0.0374, 0.00814, -0.00559, -0.0139, -0.0173, -0.0164, -0.0404, -0.00794, -0.00772, -0.0296, -0.036] |
| EDA|IMOEX|H5|K3 | TESTED | 2246 | 4 | 43.06 | 20 | 0.002005 | [-0.00525, -0.035, -0.00858, -0.00194, -0.00915, 0.014, 8.75e-05, -0.0482, 0.0116, 0.0489, 0.0109, -0.00455, -0.00658, 0.000648, -0.00957, 0.00942, 0.00432, 0.013, 0.0155, 0.00033] |
| EDA|IMOEX|H20|K3 | TESTED | 2246 | 19 | 78 | 20 | 8.557e-09 | [-0.00368, -0.149, -0.00151, 0.00809, -0.0371, 0.0855, -0.0252, -0.232, 0.0726, 0.236, 0.0379, -0.0281, -0.0147, 0.0149, 0.00266, 0.0358, -0.0116, 0.0454, 0.0621, -0.0142] |
| EDA|NASDAQ100_INDEX|H5|K3 | TESTED | 2246 | 4 | 69.3 | 20 | 2.365e-07 | [0.0128, 0.00115, -0.00926, -0.00618, -0.012, -0.0193, 0.0316, 0.00525, -0.0109, 0.0161, 0.0184, 0.0104, -0.0149, 0.00185, -0.011, 0.00439, 0.0169, 0.0124, 0.0156, 0.0123] |
| EDA|NASDAQ100_INDEX|H20|K3 | TESTED | 2246 | 19 | 104.2 | 20 | 2.21e-13 | [0.044, -0.0159, -0.0539, -0.0363, -0.04, -0.0471, 0.083, 0.0393, -0.057, 0.0136, 0.0481, 0.0412, -0.0178, 0.0334, -0.0279, 0.0224, 0.067, 0.057, 0.053, 0.0344] |
| EDA|RGBI|H5|K3 | TESTED | 2240 | 4 | 66.41 | 20 | 6.949e-07 | [-0.000924, -0.0132, -0.00127, 0.00272, -0.00166, 0.00886, -0.00367, -0.0129, 0.00532, 0.00455, -0.000914, -0.0013, -0.00167, 0.00202, -0.00409, 0.0104, -0.00191, 0.00133, -0.00658, -0.00319] |
| EDA|RGBI|H20|K3 | TESTED | 2222 | 19 | 75.6 | 20 | 2.167e-08 | [0.00918, -0.0315, 0.0127, 0.0147, 0.000203, 0.0352, -0.0172, -0.0435, 0.0195, 0.0254, 0.000256, -0.0102, -0.0158, 0.00208, -0.00296, 0.0256, -0.0222, 0.000213, -0.0199, -0.0151] |
| EDA|SP500_INDEX|H5|K3 | TESTED | 2246 | 4 | 53.3 | 20 | 7.339e-05 | [0.00884, 0.00205, -0.00359, 0.00206, -0.00796, -0.017, 0.0186, -0.00172, -0.00154, 0.0177, 0.0142, 0.00604, -0.0139, 0.000252, -0.00909, 0.00211, 0.0132, 0.00879, 0.016, 0.014] |
| EDA|SP500_INDEX|H20|K3 | TESTED | 2246 | 19 | 76.35 | 20 | 1.62e-08 | [0.0302, -0.0138, -0.0244, -0.0018, -0.0353, -0.039, 0.0379, -0.0128, -0.0161, 0.0504, 0.0301, 0.0349, -0.0185, 0.0222, -0.0137, 0.0162, 0.0518, 0.0455, 0.0759, 0.0562] |

## Target-cell gate metrics: all 40 cells

| K | Target | H | Source states passed / total | Failed states | Min periods passed | Min ESS | Support | Direction (+ / -) | Direction gate | Max positive share | Concentration gate | 2024 model MSE | Baseline MSE | Relative degradation | 2024 gate | ALL |
|---:|---|---:|---:|---:|---:|---:|---|---:|---|---:|---|---:|---:|---:|---|---|
| 2 | BRENT_FUT_YAHOO | 5 | 20/20 | 0 | 4 | 345.5 | PASS | 1 / 3 | PASS | 0.4654 | PASS | 0.002609 | 0.002684 | -0.02796 | PASS | PASS |
| 2 | BRENT_FUT_YAHOO | 20 | 20/20 | 0 | 4 | 345.5 | PASS | 2 / 2 | PASS | 0.7 | FAIL | 0.01108 | 0.0115 | -0.03722 | PASS | FAIL |
| 2 | BTCUSDT_SPOT | 5 | 20/20 | 0 | 4 | 345.5 | PASS | 2 / 2 | PASS | 0.7911 | FAIL | 0.003524 | 0.0032 | 0.1012 | FAIL | FAIL |
| 2 | BTCUSDT_SPOT | 20 | 20/20 | 0 | 4 | 345.5 | PASS | 2 / 2 | PASS | 0.7665 | FAIL | 0.02001 | 0.01404 | 0.426 | FAIL | FAIL |
| 2 | CNYRUB_TOM | 5 | 20/20 | 0 | 4 | 345.5 | PASS | 1 / 3 | PASS | 0.486 | PASS | 0.0005239 | 0.0004755 | 0.1018 | FAIL | FAIL |
| 2 | CNYRUB_TOM | 20 | 20/20 | 0 | 4 | 345.5 | PASS | 1 / 3 | PASS | 0.4645 | PASS | 0.002583 | 0.002058 | 0.2555 | FAIL | FAIL |
| 2 | COPPER_FUT_YAHOO | 5 | 20/20 | 0 | 4 | 345.5 | PASS | 2 / 2 | PASS | 0.5017 | PASS | 0.001504 | 0.001447 | 0.03912 | PASS | PASS |
| 2 | COPPER_FUT_YAHOO | 20 | 20/20 | 0 | 4 | 345.5 | PASS | 3 / 1 | PASS | 0.4307 | PASS | 0.004956 | 0.004109 | 0.2062 | FAIL | FAIL |
| 2 | ETHUSDT_SPOT | 5 | 20/20 | 0 | 4 | 295.2 | PASS | 1 / 3 | PASS | 0.9859 | FAIL | 0.006771 | 0.006818 | -0.006846 | PASS | FAIL |
| 2 | ETHUSDT_SPOT | 20 | 20/20 | 0 | 4 | 295.2 | PASS | 1 / 3 | PASS | 0.9787 | FAIL | 0.02769 | 0.02908 | -0.048 | PASS | FAIL |
| 2 | GOLD_FUT_YAHOO | 5 | 20/20 | 0 | 4 | 345.5 | PASS | 4 / 0 | PASS | 0.4574 | PASS | 0.0008771 | 0.0008922 | -0.01691 | PASS | PASS |
| 2 | GOLD_FUT_YAHOO | 20 | 20/20 | 0 | 4 | 345.5 | PASS | 4 / 0 | PASS | 0.4528 | PASS | 0.002625 | 0.002964 | -0.1144 | PASS | PASS |
| 2 | IMOEX | 5 | 20/20 | 0 | 4 | 345.5 | PASS | 1 / 3 | PASS | 0.7947 | FAIL | 0.001033 | 0.001011 | 0.02213 | PASS | FAIL |
| 2 | IMOEX | 20 | 20/20 | 0 | 4 | 345.5 | PASS | 0 / 4 | PASS | 0.878 | FAIL | 0.005198 | 0.004021 | 0.2927 | FAIL | FAIL |
| 2 | NASDAQ100_INDEX | 5 | 20/20 | 0 | 4 | 345.5 | PASS | 3 / 1 | PASS | 0.3981 | PASS | 0.0008796 | 0.000837 | 0.05088 | FAIL | FAIL |
| 2 | NASDAQ100_INDEX | 20 | 20/20 | 0 | 4 | 345.5 | PASS | 3 / 1 | PASS | 0.3604 | PASS | 0.003257 | 0.003415 | -0.04625 | PASS | PASS |
| 2 | RGBI | 5 | 20/20 | 0 | 4 | 345.5 | PASS | 1 / 3 | PASS | 0.8051 | FAIL | 0.000207 | 0.0002019 | 0.02519 | PASS | FAIL |
| 2 | RGBI | 20 | 20/20 | 0 | 4 | 345.5 | PASS | 0 / 4 | PASS | 0.5695 | PASS | 0.001027 | 0.0008727 | 0.1772 | FAIL | FAIL |
| 2 | SP500_INDEX | 5 | 20/20 | 0 | 4 | 345.5 | PASS | 3 / 1 | PASS | 0.3943 | PASS | 0.0005228 | 0.0004875 | 0.07253 | FAIL | FAIL |
| 2 | SP500_INDEX | 20 | 20/20 | 0 | 4 | 345.5 | PASS | 3 / 1 | PASS | 0.3292 | PASS | 0.00186 | 0.001853 | 0.003753 | PASS | PASS |
| 3 | BRENT_FUT_YAHOO | 5 | 30/30 | 0 | 3 | 14.97 | PASS | 1 / 3 | PASS | 0.3956 | PASS | 0.00311 | 0.002684 | 0.1586 | FAIL | FAIL |
| 3 | BRENT_FUT_YAHOO | 20 | 30/30 | 0 | 3 | 14.97 | PASS | 1 / 3 | PASS | 0.5524 | PASS | 0.01333 | 0.0115 | 0.1591 | FAIL | FAIL |
| 3 | BTCUSDT_SPOT | 5 | 30/30 | 0 | 3 | 14.97 | PASS | 2 / 2 | PASS | 0.7361 | FAIL | 0.003612 | 0.0032 | 0.1287 | FAIL | FAIL |
| 3 | BTCUSDT_SPOT | 20 | 30/30 | 0 | 3 | 14.97 | PASS | 2 / 2 | PASS | 0.6937 | FAIL | 0.02312 | 0.01404 | 0.6469 | FAIL | FAIL |
| 3 | CNYRUB_TOM | 5 | 30/30 | 0 | 3 | 14.97 | PASS | 1 / 3 | PASS | 0.4875 | PASS | 0.0005521 | 0.0004755 | 0.161 | FAIL | FAIL |
| 3 | CNYRUB_TOM | 20 | 30/30 | 0 | 3 | 14.97 | PASS | 1 / 3 | PASS | 0.4403 | PASS | 0.002646 | 0.002058 | 0.2861 | FAIL | FAIL |
| 3 | COPPER_FUT_YAHOO | 5 | 30/30 | 0 | 3 | 14.97 | PASS | 3 / 1 | PASS | 0.4786 | PASS | 0.001537 | 0.001447 | 0.06184 | FAIL | FAIL |
| 3 | COPPER_FUT_YAHOO | 20 | 30/30 | 0 | 3 | 14.97 | PASS | 3 / 1 | PASS | 0.4266 | PASS | 0.005612 | 0.004109 | 0.3659 | FAIL | FAIL |
| 3 | ETHUSDT_SPOT | 5 | 30/30 | 0 | 3 | 0 | PASS | 1 / 3 | PASS | 0.8792 | FAIL | 0.006989 | 0.006818 | 0.02513 | PASS | FAIL |
| 3 | ETHUSDT_SPOT | 20 | 30/30 | 0 | 3 | 0 | PASS | 1 / 3 | PASS | 0.8619 | FAIL | 0.0324 | 0.02908 | 0.114 | FAIL | FAIL |
| 3 | GOLD_FUT_YAHOO | 5 | 30/30 | 0 | 3 | 14.97 | PASS | 4 / 0 | PASS | 0.4359 | PASS | 0.000906 | 0.0008922 | 0.01545 | PASS | PASS |
| 3 | GOLD_FUT_YAHOO | 20 | 30/30 | 0 | 3 | 14.97 | PASS | 4 / 0 | PASS | 0.4446 | PASS | 0.003465 | 0.002964 | 0.169 | FAIL | FAIL |
| 3 | IMOEX | 5 | 30/30 | 0 | 3 | 14.97 | PASS | 0 / 4 | PASS | 0.7009 | FAIL | 0.00135 | 0.001011 | 0.3357 | FAIL | FAIL |
| 3 | IMOEX | 20 | 30/30 | 0 | 3 | 14.97 | PASS | 0 / 4 | PASS | 0.7884 | FAIL | 0.006615 | 0.004021 | 0.6452 | FAIL | FAIL |
| 3 | NASDAQ100_INDEX | 5 | 30/30 | 0 | 3 | 14.97 | PASS | 3 / 1 | PASS | 0.3974 | PASS | 0.0008602 | 0.000837 | 0.0277 | PASS | PASS |
| 3 | NASDAQ100_INDEX | 20 | 30/30 | 0 | 3 | 14.97 | PASS | 3 / 1 | PASS | 0.3517 | PASS | 0.003693 | 0.003415 | 0.08142 | FAIL | FAIL |
| 3 | RGBI | 5 | 30/30 | 0 | 3 | 14.97 | PASS | 0 / 4 | PASS | 0.5362 | PASS | 0.0002412 | 0.0002019 | 0.1944 | FAIL | FAIL |
| 3 | RGBI | 20 | 30/30 | 0 | 3 | 14.97 | PASS | 1 / 3 | PASS | 0.4373 | PASS | 0.001095 | 0.0008727 | 0.2546 | FAIL | FAIL |
| 3 | SP500_INDEX | 5 | 30/30 | 0 | 3 | 14.97 | PASS | 3 / 1 | PASS | 0.4099 | PASS | 0.0005431 | 0.0004875 | 0.1141 | FAIL | FAIL |
| 3 | SP500_INDEX | 20 | 30/30 | 0 | 3 | 14.97 | PASS | 3 / 1 | PASS | 0.3418 | PASS | 0.002165 | 0.001853 | 0.168 | FAIL | FAIL |

## Source-state support failures

- Failed source-state groups: 0; each group is one source instrument/state within one target × horizon × K cell.
- A group fails when it reaches ESS >= 60 in fewer than 3 of 4 periods.

| K | Target | H | Source instrument | State | Periods passed | Pre-2020 ESS | 2020–21 ESS | 2022–23 ESS | 2024+ ESS | Min ESS | Max ESS |
|---:|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| — | — | — | — | — | — | — | — | — | — | — | — |

## Interpretation constraints

- TESTED means the joint HAC calculation completed; it does not mean the null was rejected.
- Unadjusted p < 0.05 is descriptive only and is not confirmatory evidence.
- A stability pass is a conjunction of support, direction, concentration and 2024+ MSE gates; it is not statistical significance.
- K2/K3 are fixed fuzzy partitions from train-only ECDF ranks, not discovered natural clusters.
- H5/H20 future targets are excluded from descriptor and membership construction.
- This report does not authorize HMM execution or Selector integration.

## Machine-readable source artifacts

- target_cell_inference.csv
- target_cell_stability.csv
- source_state_support.parquet (or .csv fallback)
- run_metadata.json
- fold_memberships.parquet and fold_train_profiles.parquet
