# H4-A — CNY/RUB own-series trend baseline

Status: generated from the local user run; results require review.

## Frozen question

Does a simple own-series trend feature contain out-of-sample information about future CNY/RUB cumulative log return?

This is a directional/return-prediction research test, not a risk-management evaluation or a trading strategy.

## Feature modules

- momentum_20: sum of the last 20 usable close-to-close log returns
- linreg_slope_60: OLS slope of log close against time over the last 60 usable closes

Momentum and linear-regression-slope features are computed in separate modules and evaluated independently. No combined model is fitted.

## Frozen protocol

- Instrument: CNYRUB_TOM only; strict-prior features from the canonical decision calendar.
- Targets: future cumulative log returns H5, H20 and H60; H20 is primary, H5/H60 secondary.
- Monthly expanding walk-forward; minimum 756 complete training rows.
- Training rows must have decision_date before the test month and the full forward target interval must end before the test month starts.
- Each feature enters a separate one-dimensional OLS forecast with intercept; no feature scaling, tuning or OOS parameter search.
- Baselines: zero-return forecast and expanding historical mean, evaluated on the same OOS dates.
- Primary inference: paired squared-error loss, circular moving-block bootstrap (9999 reps, block 40, seed 29); Holm family size 4 across two models × two baselines at H20.
- H5/H60 metrics and loss differences are secondary/descriptive; they do not add to the confirmatory family.
- Annual metrics are descriptive stability diagnostics; no annual significance fishing.
- Any bootstrap repetition count below the frozen 9,999 is a smoke/debug run and is not inferential.

## OOS metrics

| Feature module | Horizon | Forecast | N | MSE | RMSE | MAE | Pearson IC | Directional accuracy |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| linreg_slope_60 | H5 | expanding_mean | 2134 | 0.0009895298 | 0.03145679 | 0.01793801 | -0.09529558 | 0.5178069 |
| linreg_slope_60 | H5 | trend_model | 2134 | 0.001011657 | 0.03180655 | 0.01811371 | -0.1732429 | 0.5117151 |
| linreg_slope_60 | H5 | zero | 2134 | 0.0009855062 | 0.03139277 | 0.01780766 | NA | 0.4821931 |
| linreg_slope_60 | H20 | expanding_mean | 2021 | 0.004918081 | 0.07012903 | 0.03959789 | -0.189679 | 0.5526967 |
| linreg_slope_60 | H20 | trend_model | 2021 | 0.00521763 | 0.07223316 | 0.0404674 | -0.296389 | 0.5526967 |
| linreg_slope_60 | H20 | zero | 2021 | 0.004865503 | 0.06975316 | 0.03888335 | NA | 0.4473033 |
| linreg_slope_60 | H60 | expanding_mean | 1699 | 0.01611959 | 0.126963 | 0.07847928 | -0.2173752 | 0.5797528 |
| linreg_slope_60 | H60 | trend_model | 1699 | 0.01598136 | 0.1264174 | 0.08173428 | 0.08054653 | 0.5673926 |
| linreg_slope_60 | H60 | zero | 1699 | 0.01584772 | 0.1258877 | 0.07454463 | NA | 0.4202472 |
| momentum_20 | H5 | expanding_mean | 2432 | 0.0009230811 | 0.03038225 | 0.01762855 | -0.07102044 | 0.5074013 |
| momentum_20 | H5 | trend_model | 2432 | 0.0009521314 | 0.03085663 | 0.01775602 | -0.1694147 | 0.5176809 |
| momentum_20 | H5 | zero | 2432 | 0.0009167352 | 0.03027764 | 0.01744806 | NA | 0.4925987 |
| momentum_20 | H20 | expanding_mean | 2281 | 0.004546568 | 0.06742824 | 0.03876928 | -0.1620812 | 0.5252082 |
| momentum_20 | H20 | trend_model | 2281 | 0.004997124 | 0.07069034 | 0.03884897 | -0.1171876 | 0.5225778 |
| momentum_20 | H20 | zero | 2281 | 0.004464611 | 0.06681775 | 0.03759575 | NA | 0.4747918 |
| momentum_20 | H60 | expanding_mean | 1976 | 0.01457584 | 0.1207304 | 0.07591598 | -0.2015232 | 0.5409919 |
| momentum_20 | H60 | trend_model | 1976 | 0.01534699 | 0.123883 | 0.07621853 | -0.2489008 | 0.5587045 |
| momentum_20 | H60 | zero | 1976 | 0.01418196 | 0.1190881 | 0.07130441 | NA | 0.4590081 |

## Paired incremental loss: trend model minus baseline

Negative ΔMSE favors the trend model. Primary H20 tests use block-bootstrap intervals and Holm correction; secondary horizons are descriptive.

| Feature module | H | Baseline | valid N | timeline N | median bootstrap N | ΔMSE | 95% block CI | raw p | Holm p (family=4) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| linreg_slope_60 | H5 | expanding_mean | 2134 | 2526 | NA | 2.212713e-05 | secondary | NA | NA |
| linreg_slope_60 | H5 | zero | 2134 | 2526 | NA | 2.615074e-05 | secondary | NA | NA |
| linreg_slope_60 | H20 | expanding_mean | 2021 | 2503 | 2023 | 0.0002995489 | [6.742999e-06, 0.0007116435] | 0.0875 | 0.35 |
| linreg_slope_60 | H20 | zero | 2021 | 2503 | 2027 | 0.000352127 | [-0.0001342374, 0.001027941] | 0.2419 | 0.7257 |
| linreg_slope_60 | H60 | expanding_mean | 1699 | 2421 | NA | -0.0001382364 | secondary | NA | NA |
| linreg_slope_60 | H60 | zero | 1699 | 2421 | NA | 0.000133638 | secondary | NA | NA |
| momentum_20 | H5 | expanding_mean | 2432 | 2612 | NA | 2.905023e-05 | secondary | NA | NA |
| momentum_20 | H5 | zero | 2432 | 2612 | NA | 3.539618e-05 | secondary | NA | NA |
| momentum_20 | H20 | expanding_mean | 2281 | 2568 | 2286 | 0.0004505565 | [-0.0004196544, 0.001808107] | 0.4285 | 0.775 |
| momentum_20 | H20 | zero | 2281 | 2568 | 2286 | 0.0005325133 | [-0.0003101324, 0.001923873] | 0.3875 | 0.775 |
| momentum_20 | H60 | expanding_mean | 1976 | 2503 | NA | 0.0007711447 | secondary | NA | NA |
| momentum_20 | H60 | zero | 1976 | 2503 | NA | 0.001165021 | secondary | NA | NA |

## Annual stability

Annual metrics are descriptive and must be read with their sample sizes. They are not independent confirmations.

| Feature module | H | Forecast | Year | N | MSE | RMSE | Pearson IC | Directional accuracy |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| linreg_slope_60 | H5 | expanding_mean | 2016 | 23 | 0.0006529784 | 0.02555344 | 1.828061e-16 | 0.173913 |
| linreg_slope_60 | H5 | expanding_mean | 2017 | 252 | 0.0001691602 | 0.01300616 | -0.2104649 | 0.5238095 |
| linreg_slope_60 | H5 | expanding_mean | 2018 | 154 | 0.0004347418 | 0.02085046 | -0.2567388 | 0.6038961 |
| linreg_slope_60 | H5 | expanding_mean | 2019 | 192 | 0.0001189084 | 0.01090451 | -0.06965405 | 0.4166667 |
| linreg_slope_60 | H5 | expanding_mean | 2020 | 250 | 0.0005428222 | 0.02329855 | -0.3409191 | 0.568 |
| linreg_slope_60 | H5 | expanding_mean | 2021 | 190 | 0.0001458117 | 0.01207525 | -0.2000322 | 0.4210526 |
| linreg_slope_60 | H5 | expanding_mean | 2022 | 252 | 0.005884326 | 0.07670936 | -0.1729095 | 0.4603175 |
| linreg_slope_60 | H5 | expanding_mean | 2023 | 254 | 0.0004463458 | 0.0211269 | -0.1976429 | 0.5669291 |
| linreg_slope_60 | H5 | expanding_mean | 2024 | 144 | 0.0002783132 | 0.01668272 | -0.1151123 | 0.6805556 |
| linreg_slope_60 | H5 | expanding_mean | 2025 | 196 | 0.0003063267 | 0.01750219 | -0.1850813 | 0.5 |
| linreg_slope_60 | H5 | expanding_mean | 2026 | 227 | 0.0004602647 | 0.02145378 | -0.2768911 | 0.5198238 |
| linreg_slope_60 | H5 | trend_model | 2016 | 23 | 0.0005615005 | 0.023696 | -0.4043288 | 0.173913 |
| linreg_slope_60 | H5 | trend_model | 2017 | 252 | 0.0001608877 | 0.01268415 | 0.07287655 | 0.4920635 |
| linreg_slope_60 | H5 | trend_model | 2018 | 154 | 0.0004457687 | 0.02111324 | -0.1718205 | 0.5974026 |
| linreg_slope_60 | H5 | trend_model | 2019 | 192 | 0.0001081221 | 0.01039818 | -0.2895811 | 0.4166667 |
| linreg_slope_60 | H5 | trend_model | 2020 | 250 | 0.0005784222 | 0.02405041 | -0.217073 | 0.536 |
| linreg_slope_60 | H5 | trend_model | 2021 | 190 | 0.0001454533 | 0.0120604 | -0.1378765 | 0.4210526 |
| linreg_slope_60 | H5 | trend_model | 2022 | 252 | 0.006056364 | 0.07782265 | -0.2719733 | 0.4761905 |
| linreg_slope_60 | H5 | trend_model | 2023 | 254 | 0.0004448939 | 0.02109251 | -0.03479301 | 0.5669291 |
| linreg_slope_60 | H5 | trend_model | 2024 | 144 | 0.0002776749 | 0.01666358 | 0.03942341 | 0.6805556 |
| linreg_slope_60 | H5 | trend_model | 2025 | 196 | 0.0003036277 | 0.01742492 | 0.05604231 | 0.5 |
| linreg_slope_60 | H5 | trend_model | 2026 | 227 | 0.0004628416 | 0.02151375 | -0.1430656 | 0.5198238 |
| linreg_slope_60 | H5 | zero | 2016 | 23 | 0.0005008358 | 0.02237936 | NA | 0.826087 |
| linreg_slope_60 | H5 | zero | 2017 | 252 | 0.0001591859 | 0.01261689 | NA | 0.4761905 |
| linreg_slope_60 | H5 | zero | 2018 | 154 | 0.00044269 | 0.0210402 | NA | 0.3961039 |
| linreg_slope_60 | H5 | zero | 2019 | 192 | 9.744825e-05 | 0.009871588 | NA | 0.5833333 |
| linreg_slope_60 | H5 | zero | 2020 | 250 | 0.0005603718 | 0.02367217 | NA | 0.432 |
| linreg_slope_60 | H5 | zero | 2021 | 190 | 0.0001426285 | 0.01194272 | NA | 0.5789474 |
| linreg_slope_60 | H5 | zero | 2022 | 252 | 0.005852597 | 0.07650227 | NA | 0.5396825 |
| linreg_slope_60 | H5 | zero | 2023 | 254 | 0.000458109 | 0.02140348 | NA | 0.4330709 |
| linreg_slope_60 | H5 | zero | 2024 | 144 | 0.0002952809 | 0.01718374 | NA | 0.3194444 |
| linreg_slope_60 | H5 | zero | 2025 | 196 | 0.0002985212 | 0.01727777 | NA | 0.5 |
| linreg_slope_60 | H5 | zero | 2026 | 227 | 0.0004630603 | 0.02151884 | NA | 0.4801762 |
| linreg_slope_60 | H20 | expanding_mean | 2017 | 252 | 0.0007213538 | 0.02685803 | -0.4850368 | 0.4761905 |
| linreg_slope_60 | H20 | expanding_mean | 2018 | 124 | 0.001188711 | 0.03447769 | -0.5226074 | 0.6451613 |
| linreg_slope_60 | H20 | expanding_mean | 2019 | 192 | 0.0005862399 | 0.02421239 | -0.2497037 | 0.34375 |
| linreg_slope_60 | H20 | expanding_mean | 2020 | 250 | 0.003192773 | 0.05650463 | -0.5919697 | 0.668 |
| linreg_slope_60 | H20 | expanding_mean | 2021 | 175 | 0.0005886504 | 0.02426212 | -0.4008763 | 0.5314286 |
| linreg_slope_60 | H20 | expanding_mean | 2022 | 252 | 0.02921296 | 0.170918 | -0.3811681 | 0.5039683 |
| linreg_slope_60 | H20 | expanding_mean | 2023 | 254 | 0.001834945 | 0.04283626 | -0.4558565 | 0.6811024 |
| linreg_slope_60 | H20 | expanding_mean | 2024 | 114 | 0.00135672 | 0.03683368 | -0.1276091 | 0.8421053 |
| linreg_slope_60 | H20 | expanding_mean | 2025 | 196 | 0.0008656501 | 0.02942193 | -0.3236469 | 0.4234694 |
| linreg_slope_60 | H20 | expanding_mean | 2026 | 212 | 0.002096318 | 0.04578556 | -0.6040256 | 0.5283019 |
| linreg_slope_60 | H20 | trend_model | 2017 | 252 | 0.0006246207 | 0.02499241 | 0.008654727 | 0.4761905 |
| linreg_slope_60 | H20 | trend_model | 2018 | 124 | 0.001272009 | 0.03566524 | -0.3310648 | 0.6451613 |
| linreg_slope_60 | H20 | trend_model | 2019 | 192 | 0.0004683463 | 0.02164131 | -0.5262084 | 0.34375 |
| linreg_slope_60 | H20 | trend_model | 2020 | 250 | 0.003635534 | 0.06029539 | -0.5549355 | 0.668 |
| linreg_slope_60 | H20 | trend_model | 2021 | 175 | 0.000570918 | 0.02389389 | 0.03141366 | 0.5314286 |
| linreg_slope_60 | H20 | trend_model | 2022 | 252 | 0.03127979 | 0.1768609 | -0.2963207 | 0.5039683 |
| linreg_slope_60 | H20 | trend_model | 2023 | 254 | 0.001889207 | 0.04346501 | -0.3407038 | 0.6811024 |
| linreg_slope_60 | H20 | trend_model | 2024 | 114 | 0.001350818 | 0.03675348 | -0.08384084 | 0.8421053 |
| linreg_slope_60 | H20 | trend_model | 2025 | 196 | 0.0008889981 | 0.02981607 | -0.2684432 | 0.4234694 |
| linreg_slope_60 | H20 | trend_model | 2026 | 212 | 0.002077256 | 0.04557692 | 0.04190577 | 0.5283019 |
| linreg_slope_60 | H20 | zero | 2017 | 252 | 0.0005134161 | 0.02265869 | NA | 0.5238095 |
| linreg_slope_60 | H20 | zero | 2018 | 124 | 0.001338664 | 0.03658775 | NA | 0.3548387 |
| linreg_slope_60 | H20 | zero | 2019 | 192 | 0.0002678126 | 0.01636498 | NA | 0.65625 |
| linreg_slope_60 | H20 | zero | 2020 | 250 | 0.003467619 | 0.05888649 | NA | 0.332 |
| linreg_slope_60 | H20 | zero | 2021 | 175 | 0.000610064 | 0.02469947 | NA | 0.4685714 |
| linreg_slope_60 | H20 | zero | 2022 | 252 | 0.02856468 | 0.1690109 | NA | 0.4960317 |
| linreg_slope_60 | H20 | zero | 2023 | 254 | 0.002000522 | 0.0447272 | NA | 0.3188976 |
| linreg_slope_60 | H20 | zero | 2024 | 114 | 0.001791136 | 0.04232182 | NA | 0.1578947 |
| linreg_slope_60 | H20 | zero | 2025 | 196 | 0.0007194943 | 0.02682339 | NA | 0.5765306 |
| linreg_slope_60 | H20 | zero | 2026 | 212 | 0.002174899 | 0.04663581 | NA | 0.4716981 |
| linreg_slope_60 | H60 | expanding_mean | 2017 | 170 | 0.001393304 | 0.03732699 | 0.4535956 | 0.8235294 |
| linreg_slope_60 | H60 | expanding_mean | 2018 | 44 | 0.0034255 | 0.05852777 | 0.7470228 | 0.6590909 |
| linreg_slope_60 | H60 | expanding_mean | 2019 | 192 | 0.005327907 | 0.07299251 | -0.6163237 | 0.1979167 |
| linreg_slope_60 | H60 | expanding_mean | 2020 | 224 | 0.0066749 | 0.08170006 | 0.03711483 | 0.6651786 |
| linreg_slope_60 | H60 | expanding_mean | 2021 | 161 | 0.0193068 | 0.1389489 | -0.771869 | 0.6583851 |
| linreg_slope_60 | H60 | expanding_mean | 2022 | 252 | 0.07238204 | 0.2690391 | -0.6461871 | 0.4642857 |
| linreg_slope_60 | H60 | expanding_mean | 2023 | 254 | 0.005453172 | 0.07384559 | -0.6099045 | 0.6692913 |
| linreg_slope_60 | H60 | expanding_mean | 2024 | 34 | 0.004806835 | 0.06933134 | -0.8970392 | 0.9705882 |
| linreg_slope_60 | H60 | expanding_mean | 2025 | 196 | 0.00219397 | 0.04683984 | 0.09853193 | 0.505102 |
| linreg_slope_60 | H60 | expanding_mean | 2026 | 172 | 0.006710729 | 0.08191904 | -0.2478824 | 0.6046512 |
| linreg_slope_60 | H60 | trend_model | 2017 | 170 | 0.001306448 | 0.03614482 | 0.7787316 | 0.8235294 |
| linreg_slope_60 | H60 | trend_model | 2018 | 44 | 0.003081178 | 0.05550836 | 0.7037277 | 0.6590909 |
| linreg_slope_60 | H60 | trend_model | 2019 | 192 | 0.005884887 | 0.07671301 | -0.4992932 | 0.1979167 |
| linreg_slope_60 | H60 | trend_model | 2020 | 224 | 0.005433335 | 0.07371116 | 0.7924481 | 0.6651786 |
| linreg_slope_60 | H60 | trend_model | 2021 | 161 | 0.01980462 | 0.1407289 | -0.7676987 | 0.6583851 |
| linreg_slope_60 | H60 | trend_model | 2022 | 252 | 0.07069022 | 0.2658763 | 0.2303361 | 0.5357143 |
| linreg_slope_60 | H60 | trend_model | 2023 | 254 | 0.00702024 | 0.08378687 | -0.3149113 | 0.488189 |
| linreg_slope_60 | H60 | trend_model | 2024 | 34 | 0.003774916 | 0.06144035 | 0.785866 | 0.9705882 |
| linreg_slope_60 | H60 | trend_model | 2025 | 196 | 0.002908577 | 0.05393122 | -0.02010446 | 0.505102 |
| linreg_slope_60 | H60 | trend_model | 2026 | 172 | 0.005602586 | 0.07485042 | 0.581277 | 0.6453488 |
| linreg_slope_60 | H60 | zero | 2017 | 170 | 0.001007886 | 0.03174722 | NA | 0.1764706 |
| linreg_slope_60 | H60 | zero | 2018 | 44 | 0.00478371 | 0.06916437 | NA | 0.3409091 |
| linreg_slope_60 | H60 | zero | 2019 | 192 | 0.004002817 | 0.06326782 | NA | 0.8020833 |
| linreg_slope_60 | H60 | zero | 2020 | 224 | 0.008861078 | 0.0941333 | NA | 0.3348214 |
| linreg_slope_60 | H60 | zero | 2021 | 161 | 0.02266282 | 0.1505418 | NA | 0.3416149 |
| linreg_slope_60 | H60 | zero | 2022 | 252 | 0.06566695 | 0.2562556 | NA | 0.5357143 |
| linreg_slope_60 | H60 | zero | 2023 | 254 | 0.006602559 | 0.08125613 | NA | 0.3307087 |
| linreg_slope_60 | H60 | zero | 2024 | 34 | 0.008034335 | 0.08963445 | NA | 0.02941176 |
| linreg_slope_60 | H60 | zero | 2025 | 196 | 0.001635204 | 0.04043765 | NA | 0.494898 |
| linreg_slope_60 | H60 | zero | 2026 | 172 | 0.007689096 | 0.08768749 | NA | 0.3953488 |
| momentum_20 | H5 | expanding_mean | 2016 | 109 | 0.0003788813 | 0.01946487 | 0.04682077 | 0.3486239 |
| momentum_20 | H5 | expanding_mean | 2017 | 252 | 0.0001670919 | 0.0129264 | -0.2183479 | 0.5238095 |
| momentum_20 | H5 | expanding_mean | 2018 | 196 | 0.0004257881 | 0.02063463 | -0.1918797 | 0.622449 |
| momentum_20 | H5 | expanding_mean | 2019 | 231 | 0.0001202696 | 0.01096675 | 0.02202023 | 0.4285714 |
| momentum_20 | H5 | expanding_mean | 2020 | 250 | 0.0005427456 | 0.0232969 | -0.3399574 | 0.568 |
| momentum_20 | H5 | expanding_mean | 2021 | 229 | 0.0001437366 | 0.01198902 | -0.1711346 | 0.4104803 |
| momentum_20 | H5 | expanding_mean | 2022 | 252 | 0.005882278 | 0.07669601 | -0.1734632 | 0.4603175 |
| momentum_20 | H5 | expanding_mean | 2023 | 254 | 0.0004464796 | 0.02113006 | -0.1982025 | 0.5669291 |
| momentum_20 | H5 | expanding_mean | 2024 | 197 | 0.0003957472 | 0.0198934 | -0.2449327 | 0.6040609 |
| momentum_20 | H5 | expanding_mean | 2025 | 235 | 0.0004405059 | 0.02098823 | -0.3397689 | 0.4680851 |
| momentum_20 | H5 | expanding_mean | 2026 | 227 | 0.0004602129 | 0.02145257 | -0.2598049 | 0.5198238 |
| momentum_20 | H5 | trend_model | 2016 | 109 | 0.0003546737 | 0.01883278 | -0.1650632 | 0.3853211 |
| momentum_20 | H5 | trend_model | 2017 | 252 | 0.0001678808 | 0.01295688 | -0.08605339 | 0.5119048 |
| momentum_20 | H5 | trend_model | 2018 | 196 | 0.0004357897 | 0.02087558 | -0.06627825 | 0.6377551 |
| momentum_20 | H5 | trend_model | 2019 | 231 | 0.0001151086 | 0.01072887 | -0.1717398 | 0.4329004 |
| momentum_20 | H5 | trend_model | 2020 | 250 | 0.0005382584 | 0.0232004 | 0.06414757 | 0.584 |
| momentum_20 | H5 | trend_model | 2021 | 229 | 0.0001487944 | 0.01219813 | -0.2034075 | 0.4104803 |
| momentum_20 | H5 | trend_model | 2022 | 252 | 0.006177194 | 0.07859513 | -0.2758245 | 0.5 |
| momentum_20 | H5 | trend_model | 2023 | 254 | 0.0004476982 | 0.02115888 | -0.08347375 | 0.5669291 |
| momentum_20 | H5 | trend_model | 2024 | 197 | 0.0003945574 | 0.01986347 | 0.03518725 | 0.6040609 |
| momentum_20 | H5 | trend_model | 2025 | 235 | 0.0004332482 | 0.02081461 | 0.0411489 | 0.4680851 |
| momentum_20 | H5 | trend_model | 2026 | 227 | 0.0004584379 | 0.02141116 | 0.04480387 | 0.5462555 |
| momentum_20 | H5 | zero | 2016 | 109 | 0.0003025139 | 0.01739293 | NA | 0.6513761 |
| momentum_20 | H5 | zero | 2017 | 252 | 0.0001591859 | 0.01261689 | NA | 0.4761905 |
| momentum_20 | H5 | zero | 2018 | 196 | 0.000442153 | 0.02102743 | NA | 0.377551 |
| momentum_20 | H5 | zero | 2019 | 231 | 0.0001015115 | 0.01007529 | NA | 0.5714286 |
| momentum_20 | H5 | zero | 2020 | 250 | 0.0005603718 | 0.02367217 | NA | 0.432 |
| momentum_20 | H5 | zero | 2021 | 229 | 0.0001387864 | 0.01178076 | NA | 0.5895197 |
| momentum_20 | H5 | zero | 2022 | 252 | 0.005852597 | 0.07650227 | NA | 0.5396825 |
| momentum_20 | H5 | zero | 2023 | 254 | 0.000458109 | 0.02140348 | NA | 0.4330709 |
| momentum_20 | H5 | zero | 2024 | 197 | 0.0003985509 | 0.01996374 | NA | 0.3959391 |
| momentum_20 | H5 | zero | 2025 | 235 | 0.0004237516 | 0.02058523 | NA | 0.5319149 |
| momentum_20 | H5 | zero | 2026 | 227 | 0.0004630603 | 0.02151884 | NA | 0.4801762 |
| momentum_20 | H20 | expanding_mean | 2016 | 65 | 0.002361969 | 0.04860009 | 0.6300802 | 0.3384615 |
| momentum_20 | H20 | expanding_mean | 2017 | 252 | 0.0006782924 | 0.02604405 | -0.5075467 | 0.4761905 |
| momentum_20 | H20 | expanding_mean | 2018 | 163 | 0.001350421 | 0.03674807 | -0.4368604 | 0.6687117 |
| momentum_20 | H20 | expanding_mean | 2019 | 231 | 0.0005508428 | 0.02347004 | -0.1875986 | 0.3333333 |
| momentum_20 | H20 | expanding_mean | 2020 | 250 | 0.00320147 | 0.05658154 | -0.5834473 | 0.668 |
| momentum_20 | H20 | expanding_mean | 2021 | 214 | 0.0005817353 | 0.02411919 | -0.4325402 | 0.453271 |
| momentum_20 | H20 | expanding_mean | 2022 | 252 | 0.0291461 | 0.1707223 | -0.3832751 | 0.5039683 |
| momentum_20 | H20 | expanding_mean | 2023 | 254 | 0.001842387 | 0.04292304 | -0.4588577 | 0.6811024 |
| momentum_20 | H20 | expanding_mean | 2024 | 153 | 0.001241611 | 0.03523651 | -0.3428775 | 0.7189542 |
| momentum_20 | H20 | expanding_mean | 2025 | 235 | 0.001387769 | 0.03725277 | -0.607005 | 0.3574468 |
| momentum_20 | H20 | expanding_mean | 2026 | 212 | 0.002099842 | 0.04582404 | -0.5867677 | 0.5283019 |
| momentum_20 | H20 | trend_model | 2016 | 65 | 0.001954236 | 0.04420674 | -0.5651514 | 0.3384615 |
| momentum_20 | H20 | trend_model | 2017 | 252 | 0.0006035883 | 0.02456803 | 0.1144879 | 0.4722222 |
| momentum_20 | H20 | trend_model | 2018 | 163 | 0.00189081 | 0.04348345 | -0.3672081 | 0.5460123 |
| momentum_20 | H20 | trend_model | 2019 | 231 | 0.0004391835 | 0.02095671 | -0.4053858 | 0.3246753 |
| momentum_20 | H20 | trend_model | 2020 | 250 | 0.0035459 | 0.05954746 | -0.03491607 | 0.632 |
| momentum_20 | H20 | trend_model | 2021 | 214 | 0.0006613881 | 0.02571747 | -0.2463182 | 0.4299065 |
| momentum_20 | H20 | trend_model | 2022 | 252 | 0.03292881 | 0.181463 | -0.1744107 | 0.5277778 |
| momentum_20 | H20 | trend_model | 2023 | 254 | 0.001835739 | 0.04284553 | -0.0361308 | 0.6692913 |
| momentum_20 | H20 | trend_model | 2024 | 153 | 0.001204184 | 0.03470136 | 0.1942591 | 0.6993464 |
| momentum_20 | H20 | trend_model | 2025 | 235 | 0.001232866 | 0.03511219 | 0.2044675 | 0.4382979 |
| momentum_20 | H20 | trend_model | 2026 | 212 | 0.002091243 | 0.04573011 | 0.04363886 | 0.5849057 |
| momentum_20 | H20 | zero | 2016 | 65 | 0.001352932 | 0.03678222 | NA | 0.6615385 |
| momentum_20 | H20 | zero | 2017 | 252 | 0.0005134161 | 0.02265869 | NA | 0.5238095 |
| momentum_20 | H20 | zero | 2018 | 163 | 0.001606439 | 0.04008041 | NA | 0.3312883 |
| momentum_20 | H20 | zero | 2019 | 231 | 0.0002546672 | 0.01595829 | NA | 0.6666667 |
| momentum_20 | H20 | zero | 2020 | 250 | 0.003467619 | 0.05888649 | NA | 0.332 |
| momentum_20 | H20 | zero | 2021 | 214 | 0.0005392622 | 0.02322202 | NA | 0.546729 |
| momentum_20 | H20 | zero | 2022 | 252 | 0.02856468 | 0.1690109 | NA | 0.4960317 |
| momentum_20 | H20 | zero | 2023 | 254 | 0.002000522 | 0.0447272 | NA | 0.3188976 |
| momentum_20 | H20 | zero | 2024 | 153 | 0.001497932 | 0.03870312 | NA | 0.2810458 |
| momentum_20 | H20 | zero | 2025 | 235 | 0.001135226 | 0.03369311 | NA | 0.6425532 |
| momentum_20 | H20 | zero | 2026 | 212 | 0.002174899 | 0.04663581 | NA | 0.4716981 |
| momentum_20 | H60 | expanding_mean | 2017 | 252 | 0.002528883 | 0.050288 | -0.4896508 | 0.6825397 |
| momentum_20 | H60 | expanding_mean | 2018 | 83 | 0.002759755 | 0.05253337 | 0.6937686 | 0.6144578 |
| momentum_20 | H60 | expanding_mean | 2019 | 231 | 0.004984213 | 0.07059896 | -0.5849053 | 0.1645022 |
| momentum_20 | H60 | expanding_mean | 2020 | 224 | 0.006896645 | 0.08304604 | -0.004493094 | 0.6651786 |
| momentum_20 | H60 | expanding_mean | 2021 | 200 | 0.01646935 | 0.128333 | -0.7013288 | 0.53 |
| momentum_20 | H60 | expanding_mean | 2022 | 252 | 0.07115092 | 0.2667413 | -0.6430013 | 0.4642857 |
| momentum_20 | H60 | expanding_mean | 2023 | 254 | 0.00557301 | 0.07465259 | -0.615429 | 0.6692913 |
| momentum_20 | H60 | expanding_mean | 2024 | 73 | 0.005427353 | 0.07367057 | -0.4018686 | 0.8630137 |
| momentum_20 | H60 | expanding_mean | 2025 | 235 | 0.004410463 | 0.06641132 | -0.5139865 | 0.4212766 |
| momentum_20 | H60 | expanding_mean | 2026 | 172 | 0.006786158 | 0.08237814 | -0.226167 | 0.6046512 |
| momentum_20 | H60 | trend_model | 2017 | 252 | 0.002369406 | 0.04867655 | -0.2808963 | 0.6825397 |
| momentum_20 | H60 | trend_model | 2018 | 83 | 0.003871301 | 0.06221978 | -0.5858317 | 0.6144578 |
| momentum_20 | H60 | trend_model | 2019 | 231 | 0.004800193 | 0.06928342 | -0.5272626 | 0.1645022 |
| momentum_20 | H60 | trend_model | 2020 | 224 | 0.008791962 | 0.09376546 | -0.529097 | 0.6607143 |
| momentum_20 | H60 | trend_model | 2021 | 200 | 0.01636651 | 0.1279316 | -0.01596955 | 0.53 |
| momentum_20 | H60 | trend_model | 2022 | 252 | 0.07525791 | 0.2743317 | -0.3636972 | 0.6071429 |
| momentum_20 | H60 | trend_model | 2023 | 254 | 0.005747422 | 0.07581175 | -0.4232052 | 0.6692913 |
| momentum_20 | H60 | trend_model | 2024 | 73 | 0.005323257 | 0.07296065 | -0.360343 | 0.8630137 |
| momentum_20 | H60 | trend_model | 2025 | 235 | 0.004634695 | 0.06807859 | -0.5394289 | 0.4212766 |
| momentum_20 | H60 | trend_model | 2026 | 172 | 0.006704076 | 0.08187842 | 0.2219369 | 0.6046512 |
| momentum_20 | H60 | zero | 2017 | 252 | 0.001578835 | 0.03973455 | NA | 0.3174603 |
| momentum_20 | H60 | zero | 2018 | 83 | 0.002915978 | 0.05399979 | NA | 0.3855422 |
| momentum_20 | H60 | zero | 2019 | 231 | 0.003601663 | 0.06001386 | NA | 0.8354978 |
| momentum_20 | H60 | zero | 2020 | 224 | 0.008861078 | 0.0941333 | NA | 0.3348214 |
| momentum_20 | H60 | zero | 2021 | 200 | 0.01836119 | 0.1355035 | NA | 0.47 |
| momentum_20 | H60 | zero | 2022 | 252 | 0.06566695 | 0.2562556 | NA | 0.5357143 |
| momentum_20 | H60 | zero | 2023 | 254 | 0.006602559 | 0.08125613 | NA | 0.3307087 |
| momentum_20 | H60 | zero | 2024 | 73 | 0.008186537 | 0.09047948 | NA | 0.1369863 |
| momentum_20 | H60 | zero | 2025 | 235 | 0.003188517 | 0.05646696 | NA | 0.5787234 |
| momentum_20 | H60 | zero | 2026 | 172 | 0.007689096 | 0.08768749 | NA | 0.3953488 |

## Interpretation guardrails

- A lower point MSE is not sufficient for survival; use the paired interval and Holm-adjusted primary p-value.
- A result concentrated in one calendar period is not robust evidence of persistent trend information.
- No high-volatility interaction, autocorrelation, path-quality feature, classifier, tree or boosting model is included in H4-A.
- No strategy returns, position sizing, risk-module or portfolio conclusions are produced.
- OOS prediction rows: 12543.
