# Level 1 Stage 4 — Model Training & Incremental Feature Value

Date-level OOS metrics are averaged across formation dates. The date is the evaluation unit; securities within a date are not treated as independent temporal observations.

A constant no-skill baseline and frozen RS 240/60 external rank reference are included. RS is never an ML input. Family-only models are the first gate; combined-pool, leave-one-family-out and two-family nonlinear joint-information tests follow. Standalone feature IC is not a feature admission gate.

The Stage 3 final block is a frozen evaluation block. Because its period was already inspected in the Stage 3 baseline review, it is not an untouched independent confirmation sample. No statistical significance or economic portfolio value is claimed here.

## Model performance

| Fold | Block | H | Target | Algorithm | Feature spec | Dates | Spearman | Top10 lift | AP | ROC-AUC | Log loss | Top10 precision |
|---|---|---:|:---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| final_lockbox | lockbox_90_100 | 5.000 | A | constant_baseline | constant_baseline | 545.000 |  | 0.00000 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | external_reference | frozen_rs_240_60 | 545.000 | 0.05018 | 0.00064 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | combined_all | 545.000 | 0.02402 | -0.00199 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | ablation_without__cross_security | 545.000 | 0.04594 | 0.00090 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | ablation_without__past_returns | 545.000 | 0.01161 | -0.00155 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 545.000 | 0.03471 | -0.00129 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | ablation_without__risk_control | 545.000 | 0.02838 | -0.00089 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | family_only__cross_security | 545.000 | 0.00673 | -0.00209 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | family_only__past_returns | 545.000 | 0.04014 | 0.00036 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 545.000 | 0.00070 | -0.00030 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | family_only__risk_control | 545.000 | -0.01437 | -0.00126 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 545.000 | 0.00848 | -0.00219 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 545.000 | 0.00961 | -0.00217 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 545.000 | 0.03402 | -0.00060 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 545.000 | 0.03426 | -0.00005 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 545.000 | 0.05235 | 0.00117 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 545.000 | -0.02999 | -0.00190 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | ridge | combined_all | 545.000 | 0.05924 | 0.00091 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | ridge | ablation_without__cross_security | 545.000 | 0.07113 | 0.00189 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | ridge | ablation_without__past_returns | 545.000 | 0.05242 | 0.00005 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | ridge | ablation_without__pit_liquidity | 545.000 | 0.05698 | 0.00111 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | ridge | ablation_without__risk_control | 545.000 | 0.05331 | 0.00065 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | ridge | family_only__cross_security | 545.000 | 0.03811 | -0.00010 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | ridge | family_only__past_returns | 545.000 | 0.06115 | 0.00137 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | ridge | family_only__pit_liquidity | 545.000 | 0.01631 | 0.00208 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | A | ridge | family_only__risk_control | 545.000 | 0.08165 | 0.00355 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | constant_baseline | constant_baseline | 545.000 |  | 0.00000 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | external_reference | frozen_rs_240_60 | 545.000 | 0.05018 | 0.01675 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | combined_all | 545.000 | 0.03853 | 0.01101 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | ablation_without__cross_security | 545.000 | 0.05500 | 0.02230 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | ablation_without__past_returns | 545.000 | 0.03384 | 0.00901 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 545.000 | 0.04833 | 0.01433 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | ablation_without__risk_control | 545.000 | 0.03055 | 0.00923 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | family_only__cross_security | 545.000 | 0.01935 | 0.00014 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | family_only__past_returns | 545.000 | 0.06034 | 0.02149 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 545.000 | 0.00186 | -0.00741 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | family_only__risk_control | 545.000 | 0.01872 | -0.00020 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 545.000 | 0.03048 | 0.00507 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 545.000 | 0.04241 | 0.01243 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 545.000 | 0.04526 | 0.01186 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 545.000 | 0.04526 | 0.01744 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 545.000 | 0.05552 | 0.01692 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 545.000 | 0.01203 | 0.00860 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | ridge | combined_all | 545.000 | 0.07492 | 0.02510 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | ridge | ablation_without__cross_security | 545.000 | 0.07867 | 0.02412 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | ridge | ablation_without__past_returns | 545.000 | 0.06596 | 0.02553 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | ridge | ablation_without__pit_liquidity | 545.000 | 0.07518 | 0.02610 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | ridge | ablation_without__risk_control | 545.000 | 0.05947 | 0.02384 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | ridge | family_only__cross_security | 545.000 | 0.04041 | 0.01053 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | ridge | family_only__past_returns | 545.000 | 0.05673 | 0.02000 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | ridge | family_only__pit_liquidity | 545.000 | 0.01631 | 0.02011 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | B | ridge | family_only__risk_control | 545.000 | 0.08165 | 0.03978 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 5.000 | C | constant_baseline | constant_baseline | 545.000 |  | 0.00000 | 0.19650 | 0.50000 | 0.49571 | 0.19650 |
| final_lockbox | lockbox_90_100 | 5.000 | C | external_reference | frozen_rs_240_60 | 545.000 | 0.01343 | 0.02644 | 0.28242 | 0.51026 |  | 0.22294 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | combined_all | 545.000 | 0.05898 | 0.03782 | 0.28855 | 0.54259 | 0.49478 | 0.23431 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | ablation_without__cross_security | 545.000 | 0.06435 | 0.04607 | 0.29426 | 0.54638 | 0.49396 | 0.24257 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | ablation_without__past_returns | 545.000 | 0.05418 | 0.03231 | 0.28412 | 0.53903 | 0.49555 | 0.22881 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 545.000 | 0.06382 | 0.04919 | 0.29353 | 0.54601 | 0.49421 | 0.24569 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | ablation_without__risk_control | 545.000 | 0.06499 | 0.03672 | 0.29027 | 0.54742 | 0.49420 | 0.23321 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | family_only__cross_security | 545.000 | 0.05381 | 0.03598 | 0.28621 | 0.53938 | 0.49513 | 0.23248 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | family_only__past_returns | 545.000 | 0.06644 | 0.04130 | 0.29295 | 0.54859 | 0.49382 | 0.23780 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 545.000 | -0.01003 | -0.00310 | 0.25474 | 0.49232 | 0.49609 | 0.19339 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | family_only__risk_control | 545.000 | 0.04048 | 0.03488 | 0.28492 | 0.52843 | 0.49663 | 0.23138 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 545.000 | 0.05545 | 0.02754 | 0.28321 | 0.54046 | 0.49490 | 0.22404 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 545.000 | 0.05703 | 0.03763 | 0.28913 | 0.54123 | 0.49517 | 0.23413 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 545.000 | 0.06440 | 0.03965 | 0.28935 | 0.54692 | 0.49416 | 0.23615 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 545.000 | 0.06478 | 0.03378 | 0.29136 | 0.54739 | 0.49396 | 0.23028 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 545.000 | 0.06801 | 0.04149 | 0.29477 | 0.54900 | 0.49356 | 0.23798 |
| final_lockbox | lockbox_90_100 | 5.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 545.000 | 0.03223 | 0.02442 | 0.28199 | 0.52250 | 0.49753 | 0.22092 |
| final_lockbox | lockbox_90_100 | 5.000 | C | ridge | combined_all | 545.000 | 0.06391 | 0.04626 | 0.29743 | 0.54578 | 0.49352 | 0.24275 |
| final_lockbox | lockbox_90_100 | 5.000 | C | ridge | ablation_without__cross_security | 545.000 | 0.06135 | 0.04461 | 0.30068 | 0.54399 | 0.49342 | 0.24110 |
| final_lockbox | lockbox_90_100 | 5.000 | C | ridge | ablation_without__past_returns | 545.000 | 0.06150 | 0.04259 | 0.29426 | 0.54412 | 0.49376 | 0.23908 |
| final_lockbox | lockbox_90_100 | 5.000 | C | ridge | ablation_without__pit_liquidity | 545.000 | 0.06215 | 0.04240 | 0.29699 | 0.54455 | 0.49350 | 0.23890 |
| final_lockbox | lockbox_90_100 | 5.000 | C | ridge | ablation_without__risk_control | 545.000 | 0.03542 | 0.02736 | 0.28638 | 0.52565 | 0.49533 | 0.22385 |
| final_lockbox | lockbox_90_100 | 5.000 | C | ridge | family_only__cross_security | 545.000 | 0.03490 | 0.02681 | 0.28352 | 0.52531 | 0.49537 | 0.22330 |
| final_lockbox | lockbox_90_100 | 5.000 | C | ridge | family_only__past_returns | 545.000 | 0.04104 | 0.03360 | 0.29131 | 0.53091 | 0.49544 | 0.23009 |
| final_lockbox | lockbox_90_100 | 5.000 | C | ridge | family_only__pit_liquidity | 545.000 | 0.00296 | 0.01415 | 0.25480 | 0.50178 | 0.49569 | 0.21064 |
| final_lockbox | lockbox_90_100 | 5.000 | C | ridge | family_only__risk_control | 545.000 | 0.04811 | 0.04167 | 0.29826 | 0.53401 | 0.49528 | 0.23817 |
| final_lockbox | lockbox_90_100 | 20.000 | A | constant_baseline | constant_baseline | 530.000 |  | 0.00000 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | external_reference | frozen_rs_240_60 | 530.000 | 0.06977 | 0.00218 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | combined_all | 530.000 | 0.01978 | -0.00711 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | ablation_without__cross_security | 530.000 | 0.04568 | -0.00132 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | ablation_without__past_returns | 530.000 | 0.01309 | -0.00710 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 530.000 | 0.02074 | -0.00497 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | ablation_without__risk_control | 530.000 | 0.02803 | -0.00533 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | family_only__cross_security | 530.000 | 0.00290 | -0.00420 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | family_only__past_returns | 530.000 | 0.06783 | 0.00146 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 530.000 | -0.00103 | 0.00069 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | family_only__risk_control | 530.000 | -0.04513 | -0.00489 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 530.000 | 0.01771 | -0.00312 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 530.000 | 0.00547 | -0.00478 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 530.000 | 0.02534 | -0.00398 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 530.000 | 0.06112 | 0.00232 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 530.000 | 0.04350 | -0.00197 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 530.000 | -0.03753 | -0.00914 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | ridge | combined_all | 530.000 | 0.06696 | 0.00037 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | ridge | ablation_without__cross_security | 530.000 | 0.06388 | 0.00148 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | ridge | ablation_without__past_returns | 530.000 | 0.05151 | -0.00180 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | ridge | ablation_without__pit_liquidity | 530.000 | 0.06162 | -0.00138 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | ridge | ablation_without__risk_control | 530.000 | 0.06158 | -0.00066 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | ridge | family_only__cross_security | 530.000 | 0.02963 | -0.00356 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | ridge | family_only__past_returns | 530.000 | 0.04886 | -0.00072 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | ridge | family_only__pit_liquidity | 530.000 | 0.02804 | 0.00599 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | A | ridge | family_only__risk_control | 530.000 | 0.09841 | 0.01128 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | constant_baseline | constant_baseline | 530.000 |  | 0.00000 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | external_reference | frozen_rs_240_60 | 530.000 | 0.06977 | 0.01551 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | combined_all | 530.000 | 0.04602 | 0.00508 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | ablation_without__cross_security | 530.000 | 0.05776 | 0.01588 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | ablation_without__past_returns | 530.000 | 0.02841 | -0.00469 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 530.000 | 0.05264 | 0.00585 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | ablation_without__risk_control | 530.000 | 0.04624 | 0.00608 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | family_only__cross_security | 530.000 | 0.00914 | -0.00387 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | family_only__past_returns | 530.000 | 0.06706 | 0.01254 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 530.000 | 0.00600 | 0.00737 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | family_only__risk_control | 530.000 | -0.02002 | -0.00938 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 530.000 | 0.01601 | -0.00730 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 530.000 | 0.02747 | 0.00646 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 530.000 | 0.03948 | -0.00091 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 530.000 | 0.05928 | 0.01018 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 530.000 | 0.06304 | 0.01815 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 530.000 | 0.00291 | 0.00005 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | ridge | combined_all | 530.000 | 0.07944 | 0.02613 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | ridge | ablation_without__cross_security | 530.000 | 0.07889 | 0.02691 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | ridge | ablation_without__past_returns | 530.000 | 0.06436 | 0.01574 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | ridge | ablation_without__pit_liquidity | 530.000 | 0.07442 | 0.00726 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | ridge | ablation_without__risk_control | 530.000 | 0.06854 | 0.02080 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | ridge | family_only__cross_security | 530.000 | 0.03069 | 0.00103 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | ridge | family_only__past_returns | 530.000 | 0.05118 | 0.00802 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | ridge | family_only__pit_liquidity | 530.000 | 0.02804 | 0.02953 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | B | ridge | family_only__risk_control | 530.000 | 0.09841 | 0.05087 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 20.000 | C | constant_baseline | constant_baseline | 530.000 |  | 0.00000 | 0.19513 | 0.50000 | 0.49385 | 0.19513 |
| final_lockbox | lockbox_90_100 | 20.000 | C | external_reference | frozen_rs_240_60 | 530.000 | 0.03992 | 0.02600 | 0.29934 | 0.52902 |  | 0.22113 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | combined_all | 530.000 | 0.02851 | 0.02732 | 0.28131 | 0.51956 | 0.49551 | 0.22245 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | ablation_without__cross_security | 530.000 | 0.03587 | 0.01619 | 0.28157 | 0.52489 | 0.49560 | 0.21132 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | ablation_without__past_returns | 530.000 | 0.01912 | 0.02336 | 0.27903 | 0.51346 | 0.49746 | 0.21849 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 530.000 | 0.03807 | 0.02826 | 0.28684 | 0.52691 | 0.49476 | 0.22340 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | ablation_without__risk_control | 530.000 | 0.05487 | 0.03958 | 0.29565 | 0.53952 | 0.49300 | 0.23472 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | family_only__cross_security | 530.000 | 0.01948 | 0.01600 | 0.27325 | 0.51478 | 0.49653 | 0.21113 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | family_only__past_returns | 530.000 | 0.05414 | 0.02317 | 0.27987 | 0.53951 | 0.49334 | 0.21830 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 530.000 | -0.02789 | -0.00589 | 0.25159 | 0.47939 | 0.49602 | 0.18925 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | family_only__risk_control | 530.000 | 0.00720 | 0.00487 | 0.27141 | 0.50374 | 0.49872 | 0.20000 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 530.000 | 0.03132 | 0.02600 | 0.27761 | 0.52310 | 0.49540 | 0.22113 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 530.000 | 0.01559 | 0.02034 | 0.27844 | 0.51117 | 0.49765 | 0.21547 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 530.000 | 0.05381 | 0.03713 | 0.28722 | 0.53896 | 0.49350 | 0.23226 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 530.000 | 0.04015 | 0.02298 | 0.27947 | 0.52895 | 0.49461 | 0.21811 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 530.000 | 0.04921 | 0.02279 | 0.28630 | 0.53455 | 0.49415 | 0.21792 |
| final_lockbox | lockbox_90_100 | 20.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 530.000 | -0.02029 | -0.00589 | 0.25868 | 0.48372 | 0.50055 | 0.18925 |
| final_lockbox | lockbox_90_100 | 20.000 | C | ridge | combined_all | 530.000 | 0.04238 | 0.02506 | 0.28464 | 0.53062 | 0.49364 | 0.22019 |
| final_lockbox | lockbox_90_100 | 20.000 | C | ridge | ablation_without__cross_security | 530.000 | 0.03423 | 0.02015 | 0.28645 | 0.52464 | 0.49395 | 0.21528 |
| final_lockbox | lockbox_90_100 | 20.000 | C | ridge | ablation_without__past_returns | 530.000 | 0.03181 | 0.03091 | 0.28048 | 0.52308 | 0.49468 | 0.22604 |
| final_lockbox | lockbox_90_100 | 20.000 | C | ridge | ablation_without__pit_liquidity | 530.000 | 0.04154 | 0.02392 | 0.28396 | 0.53001 | 0.49370 | 0.21906 |
| final_lockbox | lockbox_90_100 | 20.000 | C | ridge | ablation_without__risk_control | 530.000 | 0.03433 | 0.02223 | 0.28567 | 0.52520 | 0.49438 | 0.21736 |
| final_lockbox | lockbox_90_100 | 20.000 | C | ridge | family_only__cross_security | 530.000 | 0.02829 | 0.02336 | 0.28348 | 0.52091 | 0.49473 | 0.21849 |
| final_lockbox | lockbox_90_100 | 20.000 | C | ridge | family_only__past_returns | 530.000 | 0.03344 | 0.02204 | 0.28996 | 0.52551 | 0.49461 | 0.21717 |
| final_lockbox | lockbox_90_100 | 20.000 | C | ridge | family_only__pit_liquidity | 530.000 | 0.02755 | 0.03826 | 0.27470 | 0.51929 | 0.49384 | 0.23340 |
| final_lockbox | lockbox_90_100 | 20.000 | C | ridge | family_only__risk_control | 530.000 | 0.01723 | 0.02581 | 0.28950 | 0.51123 | 0.49550 | 0.22094 |
| final_lockbox | lockbox_90_100 | 60.000 | A | constant_baseline | constant_baseline | 490.000 |  | 0.00000 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | external_reference | frozen_rs_240_60 | 490.000 | 0.11650 | 0.00189 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | combined_all | 490.000 | 0.06853 | 0.00331 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | ablation_without__cross_security | 490.000 | 0.04746 | 0.00582 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | ablation_without__past_returns | 490.000 | 0.06873 | 0.00256 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 490.000 | 0.05597 | 0.00392 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | ablation_without__risk_control | 490.000 | 0.06390 | 0.00538 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | family_only__cross_security | 490.000 | 0.04182 | 0.00237 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | family_only__past_returns | 490.000 | 0.08522 | 0.01162 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 490.000 | -0.02953 | -0.00381 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | family_only__risk_control | 490.000 | -0.02522 | -0.00593 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 490.000 | 0.03805 | -0.00143 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 490.000 | 0.05370 | 0.00268 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 490.000 | 0.06862 | 0.00718 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 490.000 | 0.06737 | 0.00650 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 490.000 | 0.07712 | 0.00592 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 490.000 | -0.04042 | -0.00654 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | ridge | combined_all | 490.000 | 0.10901 | 0.01170 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | ridge | ablation_without__cross_security | 490.000 | 0.10461 | 0.01544 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | ridge | ablation_without__past_returns | 490.000 | 0.09080 | 0.01140 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | ridge | ablation_without__pit_liquidity | 490.000 | 0.10305 | 0.01060 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | ridge | ablation_without__risk_control | 490.000 | 0.09880 | 0.00848 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | ridge | family_only__cross_security | 490.000 | 0.06403 | 0.00648 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | ridge | family_only__past_returns | 490.000 | 0.08295 | 0.00811 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | ridge | family_only__pit_liquidity | 490.000 | 0.04673 | 0.01707 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | A | ridge | family_only__risk_control | 490.000 | 0.09855 | 0.02453 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | constant_baseline | constant_baseline | 490.000 |  | 0.00000 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | external_reference | frozen_rs_240_60 | 490.000 | 0.11650 | 0.01694 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | combined_all | 490.000 | 0.05895 | 0.01148 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | ablation_without__cross_security | 490.000 | 0.07306 | 0.01841 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | ablation_without__past_returns | 490.000 | 0.05574 | 0.01262 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 490.000 | 0.05129 | 0.02413 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | ablation_without__risk_control | 490.000 | 0.06846 | 0.01346 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | family_only__cross_security | 490.000 | 0.02376 | 0.00270 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | family_only__past_returns | 490.000 | 0.09133 | 0.03834 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 490.000 | -0.01216 | -0.00726 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | family_only__risk_control | 490.000 | -0.00899 | -0.00960 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 490.000 | 0.03526 | 0.00050 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 490.000 | 0.04409 | 0.01573 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 490.000 | 0.05119 | 0.02428 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 490.000 | 0.08584 | 0.02139 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 490.000 | 0.09110 | 0.03668 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 490.000 | -0.00725 | 0.00612 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | ridge | combined_all | 490.000 | 0.11550 | 0.03918 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | ridge | ablation_without__cross_security | 490.000 | 0.10703 | 0.03969 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | ridge | ablation_without__past_returns | 490.000 | 0.09865 | 0.03362 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | ridge | ablation_without__pit_liquidity | 490.000 | 0.10759 | 0.03408 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | ridge | ablation_without__risk_control | 490.000 | 0.10120 | 0.03068 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | ridge | family_only__cross_security | 490.000 | 0.06559 | 0.01859 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | ridge | family_only__past_returns | 490.000 | 0.08419 | 0.01912 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | ridge | family_only__pit_liquidity | 490.000 | 0.04673 | 0.05210 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | B | ridge | family_only__risk_control | 490.000 | 0.09855 | 0.04394 |  |  |  |  |
| final_lockbox | lockbox_90_100 | 60.000 | C | constant_baseline | constant_baseline | 490.000 |  | 0.00000 | 0.19453 | 0.50000 | 0.49312 | 0.19453 |
| final_lockbox | lockbox_90_100 | 60.000 | C | external_reference | frozen_rs_240_60 | 490.000 | 0.06326 | 0.02078 | 0.29529 | 0.54697 |  | 0.21531 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | combined_all | 490.000 | 0.00168 | -0.00004 | 0.25787 | 0.50103 | 0.50251 | 0.19449 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | ablation_without__cross_security | 490.000 | 0.00909 | 0.01364 | 0.26470 | 0.50717 | 0.50156 | 0.20816 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | ablation_without__past_returns | 490.000 | 0.00673 | 0.01364 | 0.27577 | 0.50405 | 0.50268 | 0.20816 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 490.000 | 0.01236 | 0.01711 | 0.27286 | 0.50891 | 0.50016 | 0.21163 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | ablation_without__risk_control | 490.000 | 0.00143 | 0.00303 | 0.25542 | 0.50141 | 0.50292 | 0.19755 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | family_only__cross_security | 490.000 | 0.01643 | 0.01833 | 0.26993 | 0.51253 | 0.49943 | 0.21286 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | family_only__past_returns | 490.000 | 0.03435 | 0.01731 | 0.27552 | 0.52609 | 0.49661 | 0.21184 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 490.000 | -0.03993 | -0.02085 | 0.22450 | 0.47100 | 0.50028 | 0.17367 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | family_only__risk_control | 490.000 | -0.02414 | -0.01126 | 0.24527 | 0.48150 | 0.49941 | 0.18327 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 490.000 | 0.00148 | 0.00976 | 0.26277 | 0.50096 | 0.50562 | 0.20429 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 490.000 | 0.00038 | 0.00711 | 0.26023 | 0.49985 | 0.50260 | 0.20163 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 490.000 | 0.04902 | 0.03303 | 0.28806 | 0.53626 | 0.49524 | 0.22755 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 490.000 | 0.00193 | -0.00922 | 0.25589 | 0.50248 | 0.50323 | 0.18531 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 490.000 | 0.01140 | 0.00486 | 0.26322 | 0.50876 | 0.49899 | 0.19939 |
| final_lockbox | lockbox_90_100 | 60.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 490.000 | -0.01350 | 0.00160 | 0.26206 | 0.48941 | 0.50434 | 0.19612 |
| final_lockbox | lockbox_90_100 | 60.000 | C | ridge | combined_all | 490.000 | 0.05094 | 0.02303 | 0.28825 | 0.53730 | 0.49326 | 0.21755 |
| final_lockbox | lockbox_90_100 | 60.000 | C | ridge | ablation_without__cross_security | 490.000 | 0.03661 | 0.00792 | 0.28513 | 0.52713 | 0.49396 | 0.20245 |
| final_lockbox | lockbox_90_100 | 60.000 | C | ridge | ablation_without__past_returns | 490.000 | 0.04114 | 0.02731 | 0.28179 | 0.53009 | 0.49429 | 0.22184 |
| final_lockbox | lockbox_90_100 | 60.000 | C | ridge | ablation_without__pit_liquidity | 490.000 | 0.05104 | 0.02282 | 0.28852 | 0.53737 | 0.49326 | 0.21735 |
| final_lockbox | lockbox_90_100 | 60.000 | C | ridge | ablation_without__risk_control | 490.000 | 0.05655 | 0.03568 | 0.29621 | 0.54201 | 0.49318 | 0.23020 |
| final_lockbox | lockbox_90_100 | 60.000 | C | ridge | family_only__cross_security | 490.000 | 0.04963 | 0.03813 | 0.29240 | 0.53710 | 0.49388 | 0.23265 |
| final_lockbox | lockbox_90_100 | 60.000 | C | ridge | family_only__past_returns | 490.000 | 0.04355 | 0.03547 | 0.28202 | 0.53282 | 0.49497 | 0.23000 |
| final_lockbox | lockbox_90_100 | 60.000 | C | ridge | family_only__pit_liquidity | 490.000 | -0.01400 | 0.02507 | 0.25321 | 0.48957 | 0.49312 | 0.21959 |
| final_lockbox | lockbox_90_100 | 60.000 | C | ridge | family_only__risk_control | 490.000 | 0.00841 | 0.00894 | 0.28019 | 0.50436 | 0.49500 | 0.20347 |
| wf1 | oos_50_60 | 5.000 | A | constant_baseline | constant_baseline | 549.000 |  | 0.00000 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | external_reference | frozen_rs_240_60 | 549.000 | 0.03032 | 0.00101 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | combined_all | 549.000 | 0.02197 | 0.00125 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | ablation_without__cross_security | 549.000 | 0.01211 | 0.00160 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | ablation_without__past_returns | 549.000 | 0.02323 | 0.00161 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 549.000 | 0.01940 | 0.00164 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | ablation_without__risk_control | 549.000 | 0.01783 | 0.00183 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | family_only__cross_security | 549.000 | 0.02589 | 0.00161 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | family_only__past_returns | 549.000 | 0.00530 | 0.00065 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 549.000 | -0.01015 | -0.00081 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | family_only__risk_control | 549.000 | 0.01965 | 0.00118 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 549.000 | 0.02369 | 0.00057 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 549.000 | 0.02546 | 0.00165 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 549.000 | 0.01681 | 0.00120 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 549.000 | 0.01314 | 0.00100 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 549.000 | 0.00655 | 0.00004 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 549.000 | 0.00210 | 0.00029 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | ridge | combined_all | 549.000 | 0.01811 | 0.00046 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | ridge | ablation_without__cross_security | 549.000 | 0.02698 | 0.00107 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | ridge | ablation_without__past_returns | 549.000 | 0.03863 | 0.00221 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | ridge | ablation_without__pit_liquidity | 549.000 | 0.01886 | 0.00094 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | ridge | ablation_without__risk_control | 549.000 | 0.01791 | 0.00101 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | ridge | family_only__cross_security | 549.000 | 0.03696 | 0.00161 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | ridge | family_only__past_returns | 549.000 | 0.02629 | 0.00119 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | ridge | family_only__pit_liquidity | 549.000 | 0.01100 | -0.00148 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | A | ridge | family_only__risk_control | 549.000 | -0.00717 | -0.00160 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | constant_baseline | constant_baseline | 549.000 |  | 0.00000 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | external_reference | frozen_rs_240_60 | 549.000 | 0.03032 | 0.00922 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | combined_all | 549.000 | 0.01834 | 0.00953 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | ablation_without__cross_security | 549.000 | 0.01381 | 0.01178 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | ablation_without__past_returns | 549.000 | 0.00264 | 0.00859 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 549.000 | 0.02206 | 0.01170 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | ablation_without__risk_control | 549.000 | 0.01697 | 0.01161 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | family_only__cross_security | 549.000 | 0.02294 | 0.00660 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | family_only__past_returns | 549.000 | 0.01977 | 0.00654 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 549.000 | -0.00128 | -0.00470 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | family_only__risk_control | 549.000 | 0.01783 | 0.00034 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 549.000 | 0.01583 | 0.00953 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 549.000 | 0.02212 | 0.00707 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 549.000 | 0.03128 | 0.01456 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 549.000 | 0.01431 | 0.00852 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 549.000 | 0.02738 | 0.01070 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 549.000 | 0.00112 | 0.00110 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | ridge | combined_all | 549.000 | 0.02576 | 0.00974 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | ridge | ablation_without__cross_security | 549.000 | 0.03274 | 0.00669 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | ridge | ablation_without__past_returns | 549.000 | 0.03461 | 0.01649 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | ridge | ablation_without__pit_liquidity | 549.000 | 0.02996 | 0.00890 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | ridge | ablation_without__risk_control | 549.000 | 0.02592 | 0.01054 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | ridge | family_only__cross_security | 549.000 | 0.03580 | 0.01031 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | ridge | family_only__past_returns | 549.000 | 0.03494 | 0.01199 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | ridge | family_only__pit_liquidity | 549.000 | 0.01100 | -0.00635 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | B | ridge | family_only__risk_control | 549.000 | -0.00717 | -0.00918 |  |  |  |  |
| wf1 | oos_50_60 | 5.000 | C | constant_baseline | constant_baseline | 549.000 |  | 0.00000 | 0.20662 | 0.50000 | 0.50959 | 0.20662 |
| wf1 | oos_50_60 | 5.000 | C | external_reference | frozen_rs_240_60 | 549.000 | 0.05797 | 0.04238 | 0.30204 | 0.54106 |  | 0.24900 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | combined_all | 549.000 | 0.07522 | 0.04365 | 0.30448 | 0.55380 | 0.50747 | 0.25027 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | ablation_without__cross_security | 549.000 | 0.08981 | 0.04748 | 0.30696 | 0.56402 | 0.50633 | 0.25410 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | ablation_without__past_returns | 549.000 | 0.07555 | 0.04256 | 0.30194 | 0.55390 | 0.50722 | 0.24918 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 549.000 | 0.08657 | 0.05021 | 0.30884 | 0.56172 | 0.50643 | 0.25683 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | ablation_without__risk_control | 549.000 | 0.07105 | 0.03965 | 0.29825 | 0.55084 | 0.50772 | 0.24627 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | family_only__cross_security | 549.000 | 0.05105 | 0.03418 | 0.29125 | 0.53653 | 0.50973 | 0.24080 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | family_only__past_returns | 549.000 | 0.06937 | 0.03910 | 0.30329 | 0.54935 | 0.50739 | 0.24572 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 549.000 | 0.01120 | 0.00139 | 0.26826 | 0.50804 | 0.51167 | 0.20801 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | family_only__risk_control | 549.000 | 0.06778 | 0.03254 | 0.30117 | 0.54796 | 0.50672 | 0.23916 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 549.000 | 0.05168 | 0.03710 | 0.29498 | 0.53720 | 0.50989 | 0.24372 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 549.000 | 0.07335 | 0.03928 | 0.30069 | 0.55229 | 0.50768 | 0.24590 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 549.000 | 0.06617 | 0.04056 | 0.29878 | 0.54722 | 0.50804 | 0.24718 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 549.000 | 0.07291 | 0.03673 | 0.30287 | 0.55221 | 0.50711 | 0.24335 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 549.000 | 0.09325 | 0.05367 | 0.31422 | 0.56620 | 0.50526 | 0.26029 |
| wf1 | oos_50_60 | 5.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 549.000 | 0.06297 | 0.02416 | 0.29352 | 0.54459 | 0.50782 | 0.23078 |
| wf1 | oos_50_60 | 5.000 | C | ridge | combined_all | 549.000 | 0.10515 | 0.05640 | 0.32004 | 0.57482 | 0.50442 | 0.26302 |
| wf1 | oos_50_60 | 5.000 | C | ridge | ablation_without__cross_security | 549.000 | 0.10887 | 0.05677 | 0.32109 | 0.57732 | 0.50418 | 0.26339 |
| wf1 | oos_50_60 | 5.000 | C | ridge | ablation_without__past_returns | 549.000 | 0.10923 | 0.06533 | 0.31700 | 0.57769 | 0.50400 | 0.27195 |
| wf1 | oos_50_60 | 5.000 | C | ridge | ablation_without__pit_liquidity | 549.000 | 0.10489 | 0.05367 | 0.32035 | 0.57462 | 0.50441 | 0.26029 |
| wf1 | oos_50_60 | 5.000 | C | ridge | ablation_without__risk_control | 549.000 | 0.05422 | 0.03928 | 0.29653 | 0.53868 | 0.50831 | 0.24590 |
| wf1 | oos_50_60 | 5.000 | C | ridge | family_only__cross_security | 549.000 | 0.05828 | 0.03910 | 0.30245 | 0.54121 | 0.50810 | 0.24572 |
| wf1 | oos_50_60 | 5.000 | C | ridge | family_only__past_returns | 549.000 | 0.04520 | 0.03418 | 0.29661 | 0.53212 | 0.50870 | 0.24080 |
| wf1 | oos_50_60 | 5.000 | C | ridge | family_only__pit_liquidity | 549.000 | 0.01515 | -0.01136 | 0.26737 | 0.51143 | 0.50955 | 0.19526 |
| wf1 | oos_50_60 | 5.000 | C | ridge | family_only__risk_control | 549.000 | 0.11524 | 0.06478 | 0.32127 | 0.58164 | 0.50458 | 0.27140 |
| wf1 | oos_50_60 | 20.000 | A | constant_baseline | constant_baseline | 549.000 |  | 0.00000 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | external_reference | frozen_rs_240_60 | 549.000 | 0.06399 | 0.00430 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | combined_all | 549.000 | 0.03446 | 0.00543 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | ablation_without__cross_security | 549.000 | 0.02132 | 0.00450 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | ablation_without__past_returns | 549.000 | 0.04263 | 0.00713 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 549.000 | 0.06254 | 0.00558 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | ablation_without__risk_control | 549.000 | 0.04443 | 0.00629 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | family_only__cross_security | 549.000 | 0.04175 | 0.00388 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | family_only__past_returns | 549.000 | 0.04146 | 0.00406 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 549.000 | -0.01267 | 0.00194 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | family_only__risk_control | 549.000 | 0.03712 | 0.00417 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 549.000 | 0.03740 | 0.00468 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 549.000 | 0.07049 | 0.00649 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 549.000 | 0.06500 | 0.00780 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 549.000 | 0.02723 | 0.00326 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 549.000 | 0.04607 | 0.00368 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 549.000 | 0.01977 | 0.00341 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | ridge | combined_all | 549.000 | 0.07215 | 0.00706 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | ridge | ablation_without__cross_security | 549.000 | 0.06247 | 0.00616 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | ridge | ablation_without__past_returns | 549.000 | 0.08954 | 0.00990 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | ridge | ablation_without__pit_liquidity | 549.000 | 0.07288 | 0.00764 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | ridge | ablation_without__risk_control | 549.000 | 0.07190 | 0.00727 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | ridge | family_only__cross_security | 549.000 | 0.09034 | 0.01127 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | ridge | family_only__past_returns | 549.000 | 0.06254 | 0.00612 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | ridge | family_only__pit_liquidity | 549.000 | 0.00291 | -0.00734 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | A | ridge | family_only__risk_control | 549.000 | -0.01640 | -0.00318 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | constant_baseline | constant_baseline | 549.000 |  | 0.00000 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | external_reference | frozen_rs_240_60 | 549.000 | 0.06399 | 0.01607 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | combined_all | 549.000 | 0.03664 | 0.02725 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | ablation_without__cross_security | 549.000 | 0.02184 | 0.01073 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | ablation_without__past_returns | 549.000 | 0.03274 | 0.02419 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 549.000 | 0.04044 | 0.01525 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | ablation_without__risk_control | 549.000 | 0.05373 | 0.02976 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | family_only__cross_security | 549.000 | 0.03214 | 0.00985 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | family_only__past_returns | 549.000 | 0.03565 | 0.01416 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 549.000 | 0.00162 | 0.00978 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | family_only__risk_control | 549.000 | 0.02247 | 0.01586 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 549.000 | 0.03816 | 0.01773 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 549.000 | 0.04447 | 0.01914 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 549.000 | 0.05174 | 0.02246 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 549.000 | 0.01732 | 0.01028 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 549.000 | 0.03367 | 0.01316 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 549.000 | -0.00756 | -0.00000 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | ridge | combined_all | 549.000 | 0.05586 | 0.03014 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | ridge | ablation_without__cross_security | 549.000 | 0.05268 | 0.01882 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | ridge | ablation_without__past_returns | 549.000 | 0.07353 | 0.03439 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | ridge | ablation_without__pit_liquidity | 549.000 | 0.06203 | 0.02760 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | ridge | ablation_without__risk_control | 549.000 | 0.05546 | 0.03302 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | ridge | family_only__cross_security | 549.000 | 0.08144 | 0.02634 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | ridge | family_only__past_returns | 549.000 | 0.05533 | 0.02168 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | ridge | family_only__pit_liquidity | 549.000 | 0.00291 | -0.01649 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | B | ridge | family_only__risk_control | 549.000 | -0.01640 | -0.01138 |  |  |  |  |
| wf1 | oos_50_60 | 20.000 | C | constant_baseline | constant_baseline | 549.000 |  | 0.00000 | 0.20568 | 0.50000 | 0.50833 | 0.20568 |
| wf1 | oos_50_60 | 20.000 | C | external_reference | frozen_rs_240_60 | 549.000 | 0.08434 | 0.05661 | 0.31660 | 0.55964 |  | 0.26230 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | combined_all | 549.000 | 0.04481 | 0.03676 | 0.29139 | 0.53186 | 0.51294 | 0.24244 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | ablation_without__cross_security | 549.000 | 0.04453 | 0.02838 | 0.28275 | 0.53147 | 0.51313 | 0.23406 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | ablation_without__past_returns | 549.000 | 0.03843 | 0.03512 | 0.28992 | 0.52731 | 0.51342 | 0.24080 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 549.000 | 0.06529 | 0.04550 | 0.31035 | 0.54652 | 0.50885 | 0.25118 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | ablation_without__risk_control | 549.000 | 0.03186 | 0.01636 | 0.28801 | 0.52286 | 0.51276 | 0.22204 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | family_only__cross_security | 549.000 | 0.01660 | 0.01381 | 0.28152 | 0.51213 | 0.51281 | 0.21949 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | family_only__past_returns | 549.000 | 0.07591 | 0.04204 | 0.30040 | 0.55367 | 0.50760 | 0.24772 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 549.000 | 0.01971 | -0.00332 | 0.26388 | 0.51398 | 0.51523 | 0.20237 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | family_only__risk_control | 549.000 | 0.04734 | 0.03147 | 0.30260 | 0.53307 | 0.50740 | 0.23716 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 549.000 | 0.01895 | 0.02218 | 0.28692 | 0.51372 | 0.51409 | 0.22787 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 549.000 | 0.06047 | 0.03730 | 0.29653 | 0.54326 | 0.51072 | 0.24299 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 549.000 | 0.03912 | 0.03330 | 0.29822 | 0.52803 | 0.50928 | 0.23898 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 549.000 | 0.05012 | 0.02109 | 0.28563 | 0.53549 | 0.51205 | 0.22678 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 549.000 | 0.07571 | 0.04277 | 0.30310 | 0.55366 | 0.50763 | 0.24845 |
| wf1 | oos_50_60 | 20.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 549.000 | 0.02312 | 0.00360 | 0.27002 | 0.51629 | 0.51404 | 0.20929 |
| wf1 | oos_50_60 | 20.000 | C | ridge | combined_all | 549.000 | 0.10926 | 0.05807 | 0.33026 | 0.57844 | 0.50275 | 0.26375 |
| wf1 | oos_50_60 | 20.000 | C | ridge | ablation_without__cross_security | 549.000 | 0.12392 | 0.06044 | 0.32925 | 0.58830 | 0.50143 | 0.26612 |
| wf1 | oos_50_60 | 20.000 | C | ridge | ablation_without__past_returns | 549.000 | 0.11091 | 0.06044 | 0.31141 | 0.57972 | 0.50301 | 0.26612 |
| wf1 | oos_50_60 | 20.000 | C | ridge | ablation_without__pit_liquidity | 549.000 | 0.11344 | 0.05916 | 0.33116 | 0.58145 | 0.50249 | 0.26485 |
| wf1 | oos_50_60 | 20.000 | C | ridge | ablation_without__risk_control | 549.000 | 0.07766 | 0.06663 | 0.30740 | 0.55635 | 0.50560 | 0.27231 |
| wf1 | oos_50_60 | 20.000 | C | ridge | family_only__cross_security | 549.000 | 0.07322 | 0.04550 | 0.29717 | 0.55308 | 0.50626 | 0.25118 |
| wf1 | oos_50_60 | 20.000 | C | ridge | family_only__past_returns | 549.000 | 0.07801 | 0.05679 | 0.30867 | 0.55586 | 0.50549 | 0.26248 |
| wf1 | oos_50_60 | 20.000 | C | ridge | family_only__pit_liquidity | 549.000 | 0.05106 | 0.01144 | 0.27734 | 0.53718 | 0.50783 | 0.21712 |
| wf1 | oos_50_60 | 20.000 | C | ridge | family_only__risk_control | 549.000 | 0.11050 | 0.06226 | 0.31618 | 0.57801 | 0.50476 | 0.26794 |
| wf1 | oos_50_60 | 60.000 | A | constant_baseline | constant_baseline | 549.000 |  | 0.00000 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | external_reference | frozen_rs_240_60 | 549.000 | 0.09614 | 0.00994 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | combined_all | 549.000 | 0.04285 | 0.01465 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | ablation_without__cross_security | 549.000 | 0.01493 | 0.00589 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | ablation_without__past_returns | 549.000 | 0.06240 | 0.01631 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 549.000 | 0.04941 | 0.00960 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | ablation_without__risk_control | 549.000 | 0.04942 | 0.01056 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | family_only__cross_security | 549.000 | 0.06673 | 0.01413 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | family_only__past_returns | 549.000 | 0.01745 | 0.00673 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 549.000 | 0.00713 | 0.00114 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | family_only__risk_control | 549.000 | 0.02637 | 0.00362 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 549.000 | 0.07158 | 0.01765 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 549.000 | 0.05658 | 0.00869 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 549.000 | 0.06595 | 0.01083 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 549.000 | 0.00840 | 0.00185 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 549.000 | 0.02619 | 0.00979 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 549.000 | 0.06726 | 0.01918 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | ridge | combined_all | 549.000 | 0.07710 | 0.01625 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | ridge | ablation_without__cross_security | 549.000 | 0.07027 | 0.01159 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | ridge | ablation_without__past_returns | 549.000 | 0.08563 | 0.01919 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | ridge | ablation_without__pit_liquidity | 549.000 | 0.09019 | 0.01446 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | ridge | ablation_without__risk_control | 549.000 | 0.07676 | 0.01491 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | ridge | family_only__cross_security | 549.000 | 0.10411 | 0.01531 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | ridge | family_only__past_returns | 549.000 | 0.07357 | 0.01044 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | ridge | family_only__pit_liquidity | 549.000 | -0.00293 | -0.02214 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | A | ridge | family_only__risk_control | 549.000 | -0.02983 | -0.00706 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | constant_baseline | constant_baseline | 549.000 |  | 0.00000 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | external_reference | frozen_rs_240_60 | 549.000 | 0.09614 | 0.02292 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | combined_all | 549.000 | 0.07821 | 0.04761 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | ablation_without__cross_security | 549.000 | 0.02233 | 0.02970 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | ablation_without__past_returns | 549.000 | 0.06807 | 0.04695 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 549.000 | 0.06179 | 0.03086 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | ablation_without__risk_control | 549.000 | 0.07041 | 0.04307 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | family_only__cross_security | 549.000 | 0.05259 | 0.03345 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | family_only__past_returns | 549.000 | 0.02677 | 0.01974 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 549.000 | 0.02875 | 0.03072 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | family_only__risk_control | 549.000 | 0.02931 | 0.01564 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 549.000 | 0.08232 | 0.05571 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 549.000 | 0.04473 | 0.01895 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 549.000 | 0.05945 | 0.03104 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 549.000 | 0.03696 | 0.02314 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 549.000 | 0.02228 | 0.01693 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 549.000 | 0.06068 | 0.03350 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | ridge | combined_all | 549.000 | 0.06411 | 0.04593 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | ridge | ablation_without__cross_security | 549.000 | 0.06399 | 0.02909 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | ridge | ablation_without__past_returns | 549.000 | 0.07051 | 0.05259 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | ridge | ablation_without__pit_liquidity | 549.000 | 0.08416 | 0.03689 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | ridge | ablation_without__risk_control | 549.000 | 0.06391 | 0.04553 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | ridge | family_only__cross_security | 549.000 | 0.09561 | 0.04225 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | ridge | family_only__past_returns | 549.000 | 0.07248 | 0.02909 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | ridge | family_only__pit_liquidity | 549.000 | -0.00293 | -0.03203 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | B | ridge | family_only__risk_control | 549.000 | -0.02983 | -0.02069 |  |  |  |  |
| wf1 | oos_50_60 | 60.000 | C | constant_baseline | constant_baseline | 549.000 |  | 0.00000 | 0.20676 | 0.50000 | 0.50966 | 0.20676 |
| wf1 | oos_50_60 | 60.000 | C | external_reference | frozen_rs_240_60 | 549.000 | 0.13928 | 0.08286 | 0.32885 | 0.59925 |  | 0.28962 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | combined_all | 549.000 | 0.06432 | 0.08031 | 0.34101 | 0.54646 | 0.51138 | 0.28707 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | ablation_without__cross_security | 549.000 | 0.09953 | 0.07011 | 0.33567 | 0.57102 | 0.50858 | 0.27687 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | ablation_without__past_returns | 549.000 | 0.07354 | 0.08559 | 0.34134 | 0.55332 | 0.51020 | 0.29235 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 549.000 | 0.07148 | 0.06938 | 0.31703 | 0.55121 | 0.51350 | 0.27614 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | ablation_without__risk_control | 549.000 | 0.06699 | 0.08067 | 0.32921 | 0.54840 | 0.51216 | 0.28743 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | family_only__cross_security | 549.000 | 0.07103 | 0.05900 | 0.30588 | 0.55173 | 0.51250 | 0.26576 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | family_only__past_returns | 549.000 | 0.06893 | 0.03914 | 0.30044 | 0.54923 | 0.51126 | 0.24590 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 549.000 | 0.06666 | 0.03313 | 0.29420 | 0.54696 | 0.51113 | 0.23989 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | family_only__risk_control | 549.000 | 0.06004 | 0.05335 | 0.30747 | 0.54166 | 0.50970 | 0.26011 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 549.000 | 0.06761 | 0.07211 | 0.33007 | 0.54931 | 0.51214 | 0.27887 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 549.000 | 0.08379 | 0.07648 | 0.32630 | 0.56039 | 0.51007 | 0.28324 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 549.000 | 0.05418 | 0.05208 | 0.30840 | 0.53936 | 0.51321 | 0.25883 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 549.000 | 0.10736 | 0.08486 | 0.33549 | 0.57663 | 0.50551 | 0.29162 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 549.000 | 0.09399 | 0.05535 | 0.31504 | 0.56668 | 0.51092 | 0.26211 |
| wf1 | oos_50_60 | 60.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 549.000 | 0.08421 | 0.05280 | 0.29809 | 0.55992 | 0.51054 | 0.25956 |
| wf1 | oos_50_60 | 60.000 | C | ridge | combined_all | 549.000 | 0.11453 | 0.05535 | 0.32473 | 0.58229 | 0.50353 | 0.26211 |
| wf1 | oos_50_60 | 60.000 | C | ridge | ablation_without__cross_security | 549.000 | 0.15515 | 0.08869 | 0.33028 | 0.61089 | 0.49905 | 0.29545 |
| wf1 | oos_50_60 | 60.000 | C | ridge | ablation_without__past_returns | 549.000 | 0.10708 | 0.05426 | 0.31243 | 0.57699 | 0.50387 | 0.26102 |
| wf1 | oos_50_60 | 60.000 | C | ridge | ablation_without__pit_liquidity | 549.000 | 0.11933 | 0.06136 | 0.32368 | 0.58578 | 0.50292 | 0.26812 |
| wf1 | oos_50_60 | 60.000 | C | ridge | ablation_without__risk_control | 549.000 | 0.07763 | 0.04206 | 0.30605 | 0.55638 | 0.50636 | 0.24882 |
| wf1 | oos_50_60 | 60.000 | C | ridge | family_only__cross_security | 549.000 | 0.08271 | 0.04115 | 0.30497 | 0.55976 | 0.50644 | 0.24791 |
| wf1 | oos_50_60 | 60.000 | C | ridge | family_only__past_returns | 549.000 | 0.13371 | 0.07812 | 0.32719 | 0.59576 | 0.50193 | 0.28488 |
| wf1 | oos_50_60 | 60.000 | C | ridge | family_only__pit_liquidity | 549.000 | 0.04499 | 0.00617 | 0.26996 | 0.53255 | 0.50930 | 0.21293 |
| wf1 | oos_50_60 | 60.000 | C | ridge | family_only__risk_control | 549.000 | 0.13297 | 0.07011 | 0.32081 | 0.59360 | 0.50770 | 0.27687 |
| wf2 | oos_60_70 | 5.000 | A | constant_baseline | constant_baseline | 550.000 |  | 0.00000 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | external_reference | frozen_rs_240_60 | 550.000 | 0.04831 | 0.00124 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | combined_all | 550.000 | 0.02585 | 0.00048 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | ablation_without__cross_security | 550.000 | 0.03021 | 0.00068 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | ablation_without__past_returns | 550.000 | 0.01949 | -0.00001 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 550.000 | 0.03164 | 0.00123 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | ablation_without__risk_control | 550.000 | 0.02226 | -0.00009 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | family_only__cross_security | 550.000 | 0.02860 | 0.00148 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | family_only__past_returns | 550.000 | 0.03625 | 0.00115 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 550.000 | -0.02780 | -0.00123 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | family_only__risk_control | 550.000 | 0.01331 | 0.00027 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 550.000 | 0.01466 | -0.00021 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 550.000 | 0.02892 | 0.00074 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 550.000 | 0.03302 | 0.00065 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 550.000 | 0.03457 | -0.00003 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 550.000 | 0.02687 | 0.00055 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 550.000 | -0.01881 | -0.00189 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | ridge | combined_all | 550.000 | 0.02977 | 0.00097 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | ridge | ablation_without__cross_security | 550.000 | 0.04120 | 0.00146 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | ridge | ablation_without__past_returns | 550.000 | 0.03370 | 0.00176 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | ridge | ablation_without__pit_liquidity | 550.000 | 0.02835 | 0.00056 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | ridge | ablation_without__risk_control | 550.000 | 0.03598 | 0.00106 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | ridge | family_only__cross_security | 550.000 | 0.03335 | 0.00132 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | ridge | family_only__past_returns | 550.000 | 0.04138 | 0.00155 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | ridge | family_only__pit_liquidity | 550.000 | 0.03682 | 0.00088 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | A | ridge | family_only__risk_control | 550.000 | -0.02997 | -0.00145 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | constant_baseline | constant_baseline | 550.000 |  | 0.00000 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | external_reference | frozen_rs_240_60 | 550.000 | 0.04831 | 0.01656 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | combined_all | 550.000 | 0.05103 | 0.02166 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | ablation_without__cross_security | 550.000 | 0.05258 | 0.01941 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | ablation_without__past_returns | 550.000 | 0.02585 | 0.00998 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 550.000 | 0.05230 | 0.02061 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | ablation_without__risk_control | 550.000 | 0.04939 | 0.02157 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | family_only__cross_security | 550.000 | 0.02824 | 0.00824 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | family_only__past_returns | 550.000 | 0.05506 | 0.01907 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 550.000 | -0.03468 | -0.01478 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | family_only__risk_control | 550.000 | 0.03252 | 0.00359 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 550.000 | 0.01572 | 0.00295 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 550.000 | 0.04416 | 0.01456 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 550.000 | 0.04125 | 0.01846 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 550.000 | 0.03897 | 0.01453 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 550.000 | 0.05342 | 0.01842 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 550.000 | -0.01526 | -0.00602 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | ridge | combined_all | 550.000 | 0.05426 | 0.01610 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | ridge | ablation_without__cross_security | 550.000 | 0.06212 | 0.02038 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | ridge | ablation_without__past_returns | 550.000 | 0.04986 | 0.02159 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | ridge | ablation_without__pit_liquidity | 550.000 | 0.05160 | 0.01666 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | ridge | ablation_without__risk_control | 550.000 | 0.05348 | 0.01652 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | ridge | family_only__cross_security | 550.000 | 0.04137 | 0.01233 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | ridge | family_only__past_returns | 550.000 | 0.05312 | 0.01455 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | ridge | family_only__pit_liquidity | 550.000 | 0.03682 | 0.01073 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | B | ridge | family_only__risk_control | 550.000 | 0.02997 | 0.01333 |  |  |  |  |
| wf2 | oos_60_70 | 5.000 | C | constant_baseline | constant_baseline | 550.000 |  | 0.00000 | 0.19975 | 0.50000 | 0.50042 | 0.19975 |
| wf2 | oos_60_70 | 5.000 | C | external_reference | frozen_rs_240_60 | 550.000 | 0.04048 | 0.04589 | 0.28314 | 0.52913 |  | 0.24564 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | combined_all | 550.000 | 0.08253 | 0.05261 | 0.30189 | 0.55948 | 0.49684 | 0.25236 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | ablation_without__cross_security | 550.000 | 0.07810 | 0.04552 | 0.29083 | 0.55623 | 0.49758 | 0.24527 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | ablation_without__past_returns | 550.000 | 0.06771 | 0.04734 | 0.29127 | 0.54884 | 0.49885 | 0.24709 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 550.000 | 0.08418 | 0.05498 | 0.30045 | 0.56064 | 0.49686 | 0.25473 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | ablation_without__risk_control | 550.000 | 0.07235 | 0.05334 | 0.30341 | 0.55201 | 0.49740 | 0.25309 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | family_only__cross_security | 550.000 | 0.06428 | 0.03934 | 0.29152 | 0.54629 | 0.49863 | 0.23909 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | family_only__past_returns | 550.000 | 0.07690 | 0.05334 | 0.29768 | 0.55538 | 0.49767 | 0.25309 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 550.000 | -0.01866 | -0.00139 | 0.25557 | 0.48647 | 0.50373 | 0.19836 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | family_only__risk_control | 550.000 | 0.06653 | 0.03516 | 0.28690 | 0.54804 | 0.49875 | 0.23491 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 550.000 | 0.04602 | 0.03770 | 0.28920 | 0.53307 | 0.49989 | 0.23745 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 550.000 | 0.06970 | 0.04225 | 0.29160 | 0.55024 | 0.49853 | 0.24200 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 550.000 | 0.08417 | 0.05625 | 0.30387 | 0.56056 | 0.49672 | 0.25600 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 550.000 | 0.06242 | 0.04170 | 0.29136 | 0.54488 | 0.49869 | 0.24145 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 550.000 | 0.08504 | 0.05043 | 0.29463 | 0.56128 | 0.49736 | 0.25018 |
| wf2 | oos_60_70 | 5.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 550.000 | 0.05079 | 0.03116 | 0.28051 | 0.53666 | 0.50048 | 0.23091 |
| wf2 | oos_60_70 | 5.000 | C | ridge | combined_all | 550.000 | 0.07251 | 0.03934 | 0.28580 | 0.55227 | 0.49817 | 0.23909 |
| wf2 | oos_60_70 | 5.000 | C | ridge | ablation_without__cross_security | 550.000 | 0.07104 | 0.03716 | 0.28754 | 0.55119 | 0.49802 | 0.23691 |
| wf2 | oos_60_70 | 5.000 | C | ridge | ablation_without__past_returns | 550.000 | 0.07404 | 0.03952 | 0.28419 | 0.55344 | 0.49794 | 0.23927 |
| wf2 | oos_60_70 | 5.000 | C | ridge | ablation_without__pit_liquidity | 550.000 | 0.07252 | 0.03916 | 0.28551 | 0.55229 | 0.49816 | 0.23891 |
| wf2 | oos_60_70 | 5.000 | C | ridge | ablation_without__risk_control | 550.000 | 0.04267 | 0.03261 | 0.28764 | 0.53053 | 0.49957 | 0.23236 |
| wf2 | oos_60_70 | 5.000 | C | ridge | family_only__cross_security | 550.000 | 0.05377 | 0.05261 | 0.29284 | 0.53866 | 0.49893 | 0.25236 |
| wf2 | oos_60_70 | 5.000 | C | ridge | family_only__past_returns | 550.000 | 0.03971 | 0.03479 | 0.28730 | 0.52860 | 0.49970 | 0.23455 |
| wf2 | oos_60_70 | 5.000 | C | ridge | family_only__pit_liquidity | 550.000 | -0.03948 | -0.02684 | 0.24258 | 0.47132 | 0.50110 | 0.17291 |
| wf2 | oos_60_70 | 5.000 | C | ridge | family_only__risk_control | 550.000 | 0.06600 | 0.03152 | 0.28374 | 0.54763 | 0.49834 | 0.23127 |
| wf2 | oos_60_70 | 20.000 | A | constant_baseline | constant_baseline | 550.000 |  | 0.00000 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | external_reference | frozen_rs_240_60 | 550.000 | 0.07026 | 0.00504 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | combined_all | 550.000 | 0.03472 | 0.00207 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | ablation_without__cross_security | 550.000 | 0.04279 | 0.00214 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | ablation_without__past_returns | 550.000 | 0.03119 | 0.00219 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 550.000 | 0.05428 | 0.00671 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | ablation_without__risk_control | 550.000 | 0.04384 | 0.00201 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | family_only__cross_security | 550.000 | 0.04427 | 0.00533 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | family_only__past_returns | 550.000 | 0.04238 | 0.00446 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 550.000 | -0.00144 | -0.00041 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | family_only__risk_control | 550.000 | -0.01129 | -0.00359 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 550.000 | 0.03049 | 0.00380 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 550.000 | 0.05418 | 0.00398 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 550.000 | 0.04995 | 0.00675 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 550.000 | 0.05555 | 0.00353 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 550.000 | 0.05025 | 0.00386 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 550.000 | -0.03824 | -0.00235 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | ridge | combined_all | 550.000 | 0.05626 | 0.00613 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | ridge | ablation_without__cross_security | 550.000 | 0.05781 | 0.00665 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | ridge | ablation_without__past_returns | 550.000 | 0.06179 | 0.00498 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | ridge | ablation_without__pit_liquidity | 550.000 | 0.05240 | 0.00668 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | ridge | ablation_without__risk_control | 550.000 | 0.05915 | 0.00611 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | ridge | family_only__cross_security | 550.000 | 0.05991 | 0.00630 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | ridge | family_only__past_returns | 550.000 | 0.05494 | 0.00581 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | ridge | family_only__pit_liquidity | 550.000 | 0.05776 | 0.00190 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | A | ridge | family_only__risk_control | 550.000 | -0.01544 | -0.00508 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | constant_baseline | constant_baseline | 550.000 |  | 0.00000 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | external_reference | frozen_rs_240_60 | 550.000 | 0.07026 | 0.02646 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | combined_all | 550.000 | 0.04274 | 0.01285 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | ablation_without__cross_security | 550.000 | 0.03763 | 0.01010 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | ablation_without__past_returns | 550.000 | 0.01162 | 0.00246 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 550.000 | 0.06461 | 0.02399 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | ablation_without__risk_control | 550.000 | 0.04805 | 0.01465 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | family_only__cross_security | 550.000 | 0.04223 | 0.02956 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | family_only__past_returns | 550.000 | 0.05768 | 0.03030 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 550.000 | -0.03539 | 0.00282 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | family_only__risk_control | 550.000 | 0.01062 | -0.00329 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 550.000 | 0.01947 | 0.01372 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 550.000 | 0.06895 | 0.02788 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 550.000 | 0.05432 | 0.02137 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 550.000 | 0.04647 | 0.01775 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 550.000 | 0.05397 | 0.02642 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 550.000 | -0.03396 | -0.00627 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | ridge | combined_all | 550.000 | 0.07477 | 0.03506 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | ridge | ablation_without__cross_security | 550.000 | 0.07880 | 0.03651 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | ridge | ablation_without__past_returns | 550.000 | 0.07477 | 0.03597 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | ridge | ablation_without__pit_liquidity | 550.000 | 0.06603 | 0.02342 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | ridge | ablation_without__risk_control | 550.000 | 0.07560 | 0.03495 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | ridge | family_only__cross_security | 550.000 | 0.06521 | 0.02397 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | ridge | family_only__past_returns | 550.000 | 0.06884 | 0.02967 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | ridge | family_only__pit_liquidity | 550.000 | 0.05776 | 0.01619 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | B | ridge | family_only__risk_control | 550.000 | 0.01544 | 0.00724 |  |  |  |  |
| wf2 | oos_60_70 | 20.000 | C | constant_baseline | constant_baseline | 550.000 |  | 0.00000 | 0.20107 | 0.50000 | 0.50211 | 0.20107 |
| wf2 | oos_60_70 | 20.000 | C | external_reference | frozen_rs_240_60 | 550.000 | 0.05235 | 0.05947 | 0.29561 | 0.53805 |  | 0.26055 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | combined_all | 550.000 | 0.04640 | 0.03711 | 0.27980 | 0.53347 | 0.50474 | 0.23818 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | ablation_without__cross_security | 550.000 | 0.04383 | 0.04747 | 0.28797 | 0.53171 | 0.50478 | 0.24855 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | ablation_without__past_returns | 550.000 | 0.04761 | 0.02511 | 0.27406 | 0.53425 | 0.50518 | 0.22618 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 550.000 | 0.06100 | 0.02565 | 0.28608 | 0.54399 | 0.50227 | 0.22673 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | ablation_without__risk_control | 550.000 | 0.03990 | 0.03656 | 0.29121 | 0.52861 | 0.50344 | 0.23764 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | family_only__cross_security | 550.000 | 0.06482 | 0.04384 | 0.28941 | 0.54669 | 0.50165 | 0.24491 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | family_only__past_returns | 550.000 | 0.05756 | 0.03911 | 0.28950 | 0.54156 | 0.50186 | 0.24018 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 550.000 | -0.03281 | -0.00762 | 0.25419 | 0.47627 | 0.51148 | 0.19345 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | family_only__risk_control | 550.000 | 0.04165 | 0.00147 | 0.27946 | 0.53003 | 0.50292 | 0.20255 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 550.000 | 0.04173 | 0.03129 | 0.29234 | 0.52990 | 0.50228 | 0.23236 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 550.000 | 0.06745 | 0.02838 | 0.28664 | 0.54869 | 0.50260 | 0.22945 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 550.000 | 0.06898 | 0.03565 | 0.28841 | 0.54958 | 0.50091 | 0.23673 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 550.000 | 0.02766 | 0.03002 | 0.28155 | 0.52004 | 0.50555 | 0.23109 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 550.000 | 0.06378 | 0.03602 | 0.28968 | 0.54607 | 0.50248 | 0.23709 |
| wf2 | oos_60_70 | 20.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 550.000 | -0.00968 | 0.00638 | 0.25916 | 0.49304 | 0.51054 | 0.20745 |
| wf2 | oos_60_70 | 20.000 | C | ridge | combined_all | 550.000 | 0.07406 | 0.05620 | 0.30630 | 0.55348 | 0.49920 | 0.25727 |
| wf2 | oos_60_70 | 20.000 | C | ridge | ablation_without__cross_security | 550.000 | 0.07244 | 0.06620 | 0.30616 | 0.55235 | 0.49962 | 0.26727 |
| wf2 | oos_60_70 | 20.000 | C | ridge | ablation_without__past_returns | 550.000 | 0.08138 | 0.05893 | 0.29346 | 0.55882 | 0.49902 | 0.26000 |
| wf2 | oos_60_70 | 20.000 | C | ridge | ablation_without__pit_liquidity | 550.000 | 0.07522 | 0.05474 | 0.30729 | 0.55433 | 0.49902 | 0.25582 |
| wf2 | oos_60_70 | 20.000 | C | ridge | ablation_without__risk_control | 550.000 | 0.05255 | 0.05656 | 0.29878 | 0.53792 | 0.50021 | 0.25764 |
| wf2 | oos_60_70 | 20.000 | C | ridge | family_only__cross_security | 550.000 | 0.06866 | 0.07238 | 0.30500 | 0.54956 | 0.49972 | 0.27345 |
| wf2 | oos_60_70 | 20.000 | C | ridge | family_only__past_returns | 550.000 | 0.04785 | 0.05111 | 0.29907 | 0.53470 | 0.50117 | 0.25218 |
| wf2 | oos_60_70 | 20.000 | C | ridge | family_only__pit_liquidity | 550.000 | -0.03627 | -0.02126 | 0.24370 | 0.47390 | 0.50346 | 0.17982 |
| wf2 | oos_60_70 | 20.000 | C | ridge | family_only__risk_control | 550.000 | 0.07085 | 0.03802 | 0.29668 | 0.55110 | 0.49959 | 0.23909 |
| wf2 | oos_60_70 | 60.000 | A | constant_baseline | constant_baseline | 550.000 |  | 0.00000 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | external_reference | frozen_rs_240_60 | 550.000 | 0.08120 | 0.01238 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | combined_all | 550.000 | 0.01565 | 0.00578 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | ablation_without__cross_security | 550.000 | 0.04584 | 0.00373 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | ablation_without__past_returns | 550.000 | -0.00001 | 0.00399 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 550.000 | 0.03639 | 0.00998 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | ablation_without__risk_control | 550.000 | 0.02965 | 0.00765 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | family_only__cross_security | 550.000 | 0.01418 | 0.00813 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | family_only__past_returns | 550.000 | 0.07766 | 0.01460 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 550.000 | 0.01554 | 0.00331 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | family_only__risk_control | 550.000 | -0.00445 | -0.00514 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 550.000 | 0.02686 | 0.00939 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 550.000 | 0.02181 | 0.00669 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 550.000 | 0.04429 | 0.01581 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 550.000 | 0.05639 | 0.00674 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 550.000 | 0.05454 | 0.01262 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 550.000 | -0.00614 | -0.00262 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | ridge | combined_all | 550.000 | 0.07939 | 0.01699 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | ridge | ablation_without__cross_security | 550.000 | 0.08334 | 0.01275 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | ridge | ablation_without__past_returns | 550.000 | 0.09255 | 0.01906 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | ridge | ablation_without__pit_liquidity | 550.000 | 0.07321 | 0.01494 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | ridge | ablation_without__risk_control | 550.000 | 0.08029 | 0.01674 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | ridge | family_only__cross_security | 550.000 | 0.08429 | 0.01527 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | ridge | family_only__past_returns | 550.000 | 0.07725 | 0.01381 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | ridge | family_only__pit_liquidity | 550.000 | 0.07440 | -0.00033 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | A | ridge | family_only__risk_control | 550.000 | 0.02501 | -0.00055 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | constant_baseline | constant_baseline | 550.000 |  | 0.00000 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | external_reference | frozen_rs_240_60 | 550.000 | 0.08120 | 0.02601 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | combined_all | 550.000 | 0.02571 | 0.01742 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | ablation_without__cross_security | 550.000 | 0.04987 | 0.01259 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | ablation_without__past_returns | 550.000 | -0.00993 | 0.00578 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 550.000 | 0.04115 | 0.01794 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | ablation_without__risk_control | 550.000 | 0.01801 | 0.01810 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | family_only__cross_security | 550.000 | 0.01888 | 0.01934 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | family_only__past_returns | 550.000 | 0.07742 | 0.03016 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 550.000 | -0.02034 | 0.01111 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | family_only__risk_control | 550.000 | 0.00868 | 0.00833 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 550.000 | 0.02630 | 0.03262 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 550.000 | 0.01481 | -0.00018 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 550.000 | 0.04673 | 0.02773 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 550.000 | 0.06372 | 0.02421 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 550.000 | 0.05980 | 0.03219 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 550.000 | -0.01331 | 0.00207 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | ridge | combined_all | 550.000 | 0.07812 | 0.03305 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | ridge | ablation_without__cross_security | 550.000 | 0.08894 | 0.03842 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | ridge | ablation_without__past_returns | 550.000 | 0.09648 | 0.04019 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | ridge | ablation_without__pit_liquidity | 550.000 | 0.06740 | 0.02146 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | ridge | ablation_without__risk_control | 550.000 | 0.08234 | 0.03215 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | ridge | family_only__cross_security | 550.000 | 0.08378 | 0.02742 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | ridge | family_only__past_returns | 550.000 | 0.07808 | 0.02947 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | ridge | family_only__pit_liquidity | 550.000 | 0.07440 | 0.00998 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | B | ridge | family_only__risk_control | 550.000 | 0.02501 | 0.00338 |  |  |  |  |
| wf2 | oos_60_70 | 60.000 | C | constant_baseline | constant_baseline | 550.000 |  | 0.00000 | 0.20190 | 0.50000 | 0.50314 | 0.20190 |
| wf2 | oos_60_70 | 60.000 | C | external_reference | frozen_rs_240_60 | 550.000 | 0.05893 | 0.06010 | 0.30562 | 0.54269 |  | 0.26200 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | combined_all | 550.000 | 0.00939 | 0.01010 | 0.26977 | 0.50676 | 0.51862 | 0.21200 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | ablation_without__cross_security | 550.000 | 0.02127 | 0.01155 | 0.27426 | 0.51534 | 0.51679 | 0.21345 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | ablation_without__past_returns | 550.000 | 0.01971 | 0.00537 | 0.28108 | 0.51415 | 0.51777 | 0.20727 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 550.000 | 0.05700 | 0.05119 | 0.28839 | 0.54125 | 0.50917 | 0.25309 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | ablation_without__risk_control | 550.000 | 0.01854 | 0.00519 | 0.27908 | 0.51326 | 0.51455 | 0.20709 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | family_only__cross_security | 550.000 | 0.06191 | 0.05010 | 0.30088 | 0.54479 | 0.50581 | 0.25200 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | family_only__past_returns | 550.000 | 0.08594 | 0.05774 | 0.31122 | 0.56202 | 0.50191 | 0.25964 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 550.000 | -0.04485 | -0.02572 | 0.24902 | 0.46752 | 0.52322 | 0.17618 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | family_only__risk_control | 550.000 | 0.02340 | 0.01501 | 0.27634 | 0.51679 | 0.50745 | 0.21691 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 550.000 | 0.01463 | 0.00865 | 0.28560 | 0.51038 | 0.51787 | 0.21055 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 550.000 | 0.05875 | 0.03010 | 0.28102 | 0.54243 | 0.51026 | 0.23200 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 550.000 | 0.06856 | 0.04919 | 0.30354 | 0.54963 | 0.50493 | 0.25109 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 550.000 | 0.01660 | 0.00774 | 0.27477 | 0.51202 | 0.51559 | 0.20964 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 550.000 | 0.06829 | 0.05501 | 0.29297 | 0.54915 | 0.50606 | 0.25691 |
| wf2 | oos_60_70 | 60.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 550.000 | -0.02654 | -0.00026 | 0.25724 | 0.48102 | 0.52411 | 0.20164 |
| wf2 | oos_60_70 | 60.000 | C | ridge | combined_all | 550.000 | 0.03805 | 0.02646 | 0.28489 | 0.52759 | 0.50651 | 0.22836 |
| wf2 | oos_60_70 | 60.000 | C | ridge | ablation_without__cross_security | 550.000 | 0.04622 | 0.04210 | 0.28353 | 0.53340 | 0.50534 | 0.24400 |
| wf2 | oos_60_70 | 60.000 | C | ridge | ablation_without__past_returns | 550.000 | 0.05302 | 0.05883 | 0.28309 | 0.53842 | 0.50410 | 0.26073 |
| wf2 | oos_60_70 | 60.000 | C | ridge | ablation_without__pit_liquidity | 550.000 | 0.04482 | 0.03192 | 0.29015 | 0.53244 | 0.50592 | 0.23382 |
| wf2 | oos_60_70 | 60.000 | C | ridge | ablation_without__risk_control | 550.000 | 0.04440 | 0.04592 | 0.29000 | 0.53216 | 0.50451 | 0.24782 |
| wf2 | oos_60_70 | 60.000 | C | ridge | family_only__cross_security | 550.000 | 0.06986 | 0.06465 | 0.30614 | 0.55051 | 0.50157 | 0.26655 |
| wf2 | oos_60_70 | 60.000 | C | ridge | family_only__past_returns | 550.000 | 0.06086 | 0.05883 | 0.30593 | 0.54405 | 0.50299 | 0.26073 |
| wf2 | oos_60_70 | 60.000 | C | ridge | family_only__pit_liquidity | 550.000 | -0.07382 | -0.05935 | 0.22309 | 0.44705 | 0.50732 | 0.14255 |
| wf2 | oos_60_70 | 60.000 | C | ridge | family_only__risk_control | 550.000 | 0.04958 | 0.02374 | 0.27788 | 0.53544 | 0.50206 | 0.22564 |
| wf3 | oos_70_80 | 5.000 | A | constant_baseline | constant_baseline | 410.000 |  | 0.00000 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | external_reference | frozen_rs_240_60 | 410.000 | 0.04673 | 0.00276 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | combined_all | 410.000 | 0.02653 | 0.00093 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | ablation_without__cross_security | 410.000 | 0.01732 | -0.00115 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | ablation_without__past_returns | 410.000 | 0.04652 | 0.00203 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 410.000 | 0.02589 | 0.00024 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | ablation_without__risk_control | 410.000 | 0.02772 | 0.00193 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | family_only__cross_security | 410.000 | 0.01724 | 0.00142 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | family_only__past_returns | 410.000 | -0.00124 | -0.00068 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 410.000 | 0.05307 | 0.00265 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | family_only__risk_control | 410.000 | 0.02208 | 0.00230 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 410.000 | 0.03382 | 0.00231 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 410.000 | 0.03751 | 0.00234 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 410.000 | 0.01794 | -0.00000 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 410.000 | 0.01562 | -0.00020 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 410.000 | 0.00470 | -0.00133 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 410.000 | 0.03643 | 0.00103 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | ridge | combined_all | 410.000 | 0.03350 | 0.00060 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | ridge | ablation_without__cross_security | 410.000 | 0.03862 | 0.00085 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | ridge | ablation_without__past_returns | 410.000 | 0.05430 | 0.00209 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | ridge | ablation_without__pit_liquidity | 410.000 | 0.02347 | -0.00007 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | ridge | ablation_without__risk_control | 410.000 | 0.03378 | 0.00080 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | ridge | family_only__cross_security | 410.000 | 0.04520 | 0.00275 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | ridge | family_only__past_returns | 410.000 | 0.03002 | 0.00052 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | ridge | family_only__pit_liquidity | 410.000 | 0.04913 | -0.00057 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | A | ridge | family_only__risk_control | 410.000 | 0.01308 | -0.00151 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | constant_baseline | constant_baseline | 410.000 |  | 0.00000 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | external_reference | frozen_rs_240_60 | 410.000 | 0.04673 | 0.01315 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | combined_all | 410.000 | 0.03362 | 0.00791 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | ablation_without__cross_security | 410.000 | 0.03162 | 0.00163 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | ablation_without__past_returns | 410.000 | 0.04891 | 0.01480 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 410.000 | 0.03048 | 0.01054 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | ablation_without__risk_control | 410.000 | 0.03680 | 0.01064 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | family_only__cross_security | 410.000 | 0.02364 | 0.01999 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | family_only__past_returns | 410.000 | 0.02144 | -0.00224 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 410.000 | 0.06004 | 0.02027 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | family_only__risk_control | 410.000 | 0.01519 | 0.00148 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 410.000 | 0.04589 | 0.02395 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 410.000 | 0.03224 | 0.01201 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 410.000 | 0.03222 | 0.00660 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 410.000 | 0.03591 | 0.00486 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 410.000 | 0.01213 | -0.00486 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 410.000 | 0.03166 | 0.01169 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | ridge | combined_all | 410.000 | 0.05206 | 0.00951 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | ridge | ablation_without__cross_security | 410.000 | 0.04660 | 0.00619 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | ridge | ablation_without__past_returns | 410.000 | 0.05993 | 0.01720 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | ridge | ablation_without__pit_liquidity | 410.000 | 0.03840 | 0.00706 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | ridge | ablation_without__risk_control | 410.000 | 0.04652 | 0.00980 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | ridge | family_only__cross_security | 410.000 | 0.04045 | 0.00381 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | ridge | family_only__past_returns | 410.000 | 0.02822 | 0.00557 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | ridge | family_only__pit_liquidity | 410.000 | 0.04913 | 0.00200 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | B | ridge | family_only__risk_control | 410.000 | 0.01308 | -0.00393 |  |  |  |  |
| wf3 | oos_70_80 | 5.000 | C | constant_baseline | constant_baseline | 410.000 |  | 0.00000 | 0.19645 | 0.50000 | 0.49583 | 0.19645 |
| wf3 | oos_70_80 | 5.000 | C | external_reference | frozen_rs_240_60 | 410.000 | 0.09904 | 0.06842 | 0.32102 | 0.57247 |  | 0.26488 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | combined_all | 410.000 | 0.13374 | 0.07403 | 0.32294 | 0.59779 | 0.48752 | 0.27049 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | ablation_without__cross_security | 410.000 | 0.12180 | 0.06111 | 0.31199 | 0.58893 | 0.48871 | 0.25756 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | ablation_without__past_returns | 410.000 | 0.12802 | 0.06550 | 0.31925 | 0.59365 | 0.48820 | 0.26195 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 410.000 | 0.13382 | 0.06818 | 0.31880 | 0.59783 | 0.48727 | 0.26463 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | ablation_without__risk_control | 410.000 | 0.12965 | 0.07745 | 0.32319 | 0.59462 | 0.48830 | 0.27390 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | family_only__cross_security | 410.000 | 0.11696 | 0.06623 | 0.31346 | 0.58538 | 0.49004 | 0.26268 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | family_only__past_returns | 410.000 | 0.11240 | 0.07013 | 0.31293 | 0.58212 | 0.48994 | 0.26659 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 410.000 | 0.00837 | 0.02062 | 0.26463 | 0.50637 | 0.49589 | 0.21707 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | family_only__risk_control | 410.000 | 0.11659 | 0.05623 | 0.30133 | 0.58491 | 0.49008 | 0.25268 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 410.000 | 0.12195 | 0.07086 | 0.32231 | 0.58908 | 0.48963 | 0.26732 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 410.000 | 0.12550 | 0.05964 | 0.31827 | 0.59185 | 0.48843 | 0.25610 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 410.000 | 0.12738 | 0.06452 | 0.31849 | 0.59290 | 0.48843 | 0.26098 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 410.000 | 0.11563 | 0.07452 | 0.31628 | 0.58451 | 0.48936 | 0.27098 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 410.000 | 0.12663 | 0.06306 | 0.31197 | 0.59235 | 0.48818 | 0.25951 |
| wf3 | oos_70_80 | 5.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 410.000 | 0.12429 | 0.07013 | 0.32704 | 0.59069 | 0.48906 | 0.26659 |
| wf3 | oos_70_80 | 5.000 | C | ridge | combined_all | 410.000 | 0.14274 | 0.07306 | 0.32877 | 0.60423 | 0.48665 | 0.26951 |
| wf3 | oos_70_80 | 5.000 | C | ridge | ablation_without__cross_security | 410.000 | 0.14270 | 0.07379 | 0.33265 | 0.60408 | 0.48670 | 0.27024 |
| wf3 | oos_70_80 | 5.000 | C | ridge | ablation_without__past_returns | 410.000 | 0.14386 | 0.07745 | 0.32801 | 0.60506 | 0.48642 | 0.27390 |
| wf3 | oos_70_80 | 5.000 | C | ridge | ablation_without__pit_liquidity | 410.000 | 0.13946 | 0.06915 | 0.32471 | 0.60187 | 0.48697 | 0.26561 |
| wf3 | oos_70_80 | 5.000 | C | ridge | ablation_without__risk_control | 410.000 | 0.11123 | 0.06428 | 0.31980 | 0.58139 | 0.49137 | 0.26073 |
| wf3 | oos_70_80 | 5.000 | C | ridge | family_only__cross_security | 410.000 | 0.12723 | 0.07379 | 0.32964 | 0.59290 | 0.49065 | 0.27024 |
| wf3 | oos_70_80 | 5.000 | C | ridge | family_only__past_returns | 410.000 | 0.11278 | 0.07964 | 0.33042 | 0.58264 | 0.49188 | 0.27610 |
| wf3 | oos_70_80 | 5.000 | C | ridge | family_only__pit_liquidity | 410.000 | 0.06681 | 0.02696 | 0.28683 | 0.54791 | 0.49570 | 0.22341 |
| wf3 | oos_70_80 | 5.000 | C | ridge | family_only__risk_control | 410.000 | 0.12574 | 0.06135 | 0.31010 | 0.59160 | 0.48919 | 0.25780 |
| wf3 | oos_70_80 | 20.000 | A | constant_baseline | constant_baseline | 395.000 |  | 0.00000 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | external_reference | frozen_rs_240_60 | 395.000 | 0.06880 | 0.00801 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | combined_all | 395.000 | 0.06920 | 0.00893 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | ablation_without__cross_security | 395.000 | 0.05997 | 0.00607 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | ablation_without__past_returns | 395.000 | 0.08799 | 0.01247 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 395.000 | 0.04650 | 0.00672 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | ablation_without__risk_control | 395.000 | 0.03605 | 0.00218 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | family_only__cross_security | 395.000 | 0.04802 | 0.00594 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | family_only__past_returns | 395.000 | 0.03055 | 0.00148 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 395.000 | 0.07615 | 0.00744 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | family_only__risk_control | 395.000 | -0.00128 | -0.00196 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 395.000 | 0.08520 | 0.01074 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 395.000 | 0.03895 | 0.00409 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 395.000 | 0.02514 | 0.00282 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 395.000 | 0.04896 | 0.00477 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 395.000 | 0.02418 | 0.00016 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 395.000 | 0.06577 | 0.00577 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | ridge | combined_all | 395.000 | 0.05040 | 0.00529 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | ridge | ablation_without__cross_security | 395.000 | 0.05896 | 0.00174 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | ridge | ablation_without__past_returns | 395.000 | 0.08848 | 0.00806 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | ridge | ablation_without__pit_liquidity | 395.000 | 0.03452 | 0.00369 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | ridge | ablation_without__risk_control | 395.000 | 0.05029 | 0.00517 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | ridge | family_only__cross_security | 395.000 | 0.07115 | 0.01038 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | ridge | family_only__past_returns | 395.000 | 0.05059 | 0.00299 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | ridge | family_only__pit_liquidity | 395.000 | 0.07830 | -0.00149 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | A | ridge | family_only__risk_control | 395.000 | 0.00121 | -0.00710 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | constant_baseline | constant_baseline | 395.000 |  | 0.00000 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | external_reference | frozen_rs_240_60 | 395.000 | 0.06880 | 0.01526 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | combined_all | 395.000 | 0.07489 | 0.03012 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | ablation_without__cross_security | 395.000 | 0.07530 | 0.01972 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | ablation_without__past_returns | 395.000 | 0.08350 | 0.03803 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 395.000 | 0.02676 | 0.01123 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | ablation_without__risk_control | 395.000 | 0.06258 | 0.02744 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | family_only__cross_security | 395.000 | 0.03903 | 0.02339 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | family_only__past_returns | 395.000 | 0.03030 | 0.00200 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 395.000 | 0.08489 | 0.03457 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | family_only__risk_control | 395.000 | 0.00089 | -0.00145 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 395.000 | 0.05913 | 0.03042 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 395.000 | 0.02858 | 0.01321 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 395.000 | 0.02270 | 0.01193 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 395.000 | 0.07336 | 0.02845 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 395.000 | 0.03001 | -0.00342 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 395.000 | 0.05201 | 0.02635 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | ridge | combined_all | 395.000 | 0.06755 | 0.02634 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | ridge | ablation_without__cross_security | 395.000 | 0.07161 | 0.01940 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | ridge | ablation_without__past_returns | 395.000 | 0.09293 | 0.03531 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | ridge | ablation_without__pit_liquidity | 395.000 | 0.04755 | 0.01176 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | ridge | ablation_without__risk_control | 395.000 | 0.06583 | 0.02356 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | ridge | family_only__cross_security | 395.000 | 0.06773 | 0.01305 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | ridge | family_only__past_returns | 395.000 | 0.05368 | 0.00809 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | ridge | family_only__pit_liquidity | 395.000 | 0.07830 | 0.00368 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | B | ridge | family_only__risk_control | 395.000 | 0.00121 | -0.01565 |  |  |  |  |
| wf3 | oos_70_80 | 20.000 | C | constant_baseline | constant_baseline | 395.000 |  | 0.00000 | 0.19288 | 0.50000 | 0.49102 | 0.19288 |
| wf3 | oos_70_80 | 20.000 | C | external_reference | frozen_rs_240_60 | 395.000 | 0.11101 | 0.06433 | 0.31962 | 0.58198 |  | 0.25722 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | combined_all | 395.000 | 0.10193 | 0.06712 | 0.30481 | 0.57562 | 0.48594 | 0.26000 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | ablation_without__cross_security | 395.000 | 0.09377 | 0.04610 | 0.29961 | 0.56919 | 0.48620 | 0.23899 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | ablation_without__past_returns | 395.000 | 0.11821 | 0.07117 | 0.32257 | 0.58759 | 0.48532 | 0.26405 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 395.000 | 0.11485 | 0.05142 | 0.30018 | 0.58496 | 0.48647 | 0.24430 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | ablation_without__risk_control | 395.000 | 0.08927 | 0.05927 | 0.30628 | 0.56628 | 0.48612 | 0.25215 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | family_only__cross_security | 395.000 | 0.10667 | 0.06509 | 0.31361 | 0.57897 | 0.48518 | 0.25797 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | family_only__past_returns | 395.000 | 0.08079 | 0.04636 | 0.29766 | 0.55986 | 0.48851 | 0.23924 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 395.000 | -0.01321 | 0.00028 | 0.25924 | 0.49029 | 0.49285 | 0.19316 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | family_only__risk_control | 395.000 | 0.10728 | 0.04231 | 0.31483 | 0.57898 | 0.48530 | 0.23519 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 395.000 | 0.10509 | 0.06661 | 0.30715 | 0.57804 | 0.48668 | 0.25949 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 395.000 | 0.13154 | 0.06737 | 0.31705 | 0.59733 | 0.48409 | 0.26025 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 395.000 | 0.09968 | 0.05117 | 0.29817 | 0.57384 | 0.48736 | 0.24405 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 395.000 | 0.07195 | 0.04787 | 0.30139 | 0.55339 | 0.48744 | 0.24076 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 395.000 | 0.10778 | 0.03750 | 0.28999 | 0.57964 | 0.48670 | 0.23038 |
| wf3 | oos_70_80 | 20.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 395.000 | 0.07875 | 0.05496 | 0.29975 | 0.55752 | 0.48697 | 0.24785 |
| wf3 | oos_70_80 | 20.000 | C | ridge | combined_all | 395.000 | 0.10860 | 0.05496 | 0.29956 | 0.58045 | 0.48612 | 0.24785 |
| wf3 | oos_70_80 | 20.000 | C | ridge | ablation_without__cross_security | 395.000 | 0.12325 | 0.06560 | 0.31488 | 0.59096 | 0.48406 | 0.25848 |
| wf3 | oos_70_80 | 20.000 | C | ridge | ablation_without__past_returns | 395.000 | 0.15317 | 0.06965 | 0.33016 | 0.61317 | 0.48134 | 0.26253 |
| wf3 | oos_70_80 | 20.000 | C | ridge | ablation_without__pit_liquidity | 395.000 | 0.10939 | 0.05395 | 0.29864 | 0.58101 | 0.48605 | 0.24684 |
| wf3 | oos_70_80 | 20.000 | C | ridge | ablation_without__risk_control | 395.000 | 0.05860 | 0.03572 | 0.28146 | 0.54396 | 0.48989 | 0.22861 |
| wf3 | oos_70_80 | 20.000 | C | ridge | family_only__cross_security | 395.000 | 0.13463 | 0.07268 | 0.33221 | 0.59960 | 0.48423 | 0.26557 |
| wf3 | oos_70_80 | 20.000 | C | ridge | family_only__past_returns | 395.000 | 0.08562 | 0.04079 | 0.30384 | 0.56348 | 0.48786 | 0.23367 |
| wf3 | oos_70_80 | 20.000 | C | ridge | family_only__pit_liquidity | 395.000 | -0.07020 | -0.05466 | 0.22096 | 0.44988 | 0.49158 | 0.13823 |
| wf3 | oos_70_80 | 20.000 | C | ridge | family_only__risk_control | 395.000 | 0.12804 | 0.06585 | 0.30481 | 0.59386 | 0.48484 | 0.25873 |
| wf3 | oos_70_80 | 60.000 | A | constant_baseline | constant_baseline | 355.000 |  | 0.00000 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | external_reference | frozen_rs_240_60 | 355.000 | 0.03951 | 0.01618 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | combined_all | 355.000 | 0.07923 | 0.02380 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | ablation_without__cross_security | 355.000 | 0.05622 | 0.01695 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | ablation_without__past_returns | 355.000 | 0.12904 | 0.03184 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 355.000 | 0.01143 | -0.00002 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | ablation_without__risk_control | 355.000 | 0.07677 | 0.02799 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | family_only__cross_security | 355.000 | 0.04356 | 0.01136 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | family_only__past_returns | 355.000 | 0.03333 | 0.01890 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 355.000 | 0.13462 | 0.02054 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | family_only__risk_control | 355.000 | -0.00773 | -0.01087 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 355.000 | 0.12283 | 0.02870 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 355.000 | 0.00572 | -0.00300 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 355.000 | 0.03712 | 0.01359 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 355.000 | 0.06509 | 0.02151 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 355.000 | -0.01584 | 0.00270 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 355.000 | 0.13599 | 0.02890 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | ridge | combined_all | 355.000 | 0.02367 | 0.00819 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | ridge | ablation_without__cross_security | 355.000 | 0.03504 | 0.01680 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | ridge | ablation_without__past_returns | 355.000 | 0.07938 | 0.02415 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | ridge | ablation_without__pit_liquidity | 355.000 | 0.00316 | 0.00698 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | ridge | ablation_without__risk_control | 355.000 | 0.02822 | 0.00915 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | ridge | family_only__cross_security | 355.000 | 0.06097 | 0.02597 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | ridge | family_only__past_returns | 355.000 | 0.02229 | 0.01460 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | ridge | family_only__pit_liquidity | 355.000 | 0.10908 | -0.00518 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | A | ridge | family_only__risk_control | 355.000 | -0.03984 | -0.01992 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | constant_baseline | constant_baseline | 355.000 |  | 0.00000 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | external_reference | frozen_rs_240_60 | 355.000 | 0.03951 | 0.00190 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | combined_all | 355.000 | 0.06548 | 0.03629 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | ablation_without__cross_security | 355.000 | 0.05442 | 0.03453 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | ablation_without__past_returns | 355.000 | 0.08947 | 0.05202 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 355.000 | 0.00198 | -0.00734 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | ablation_without__risk_control | 355.000 | 0.04523 | 0.04115 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | family_only__cross_security | 355.000 | 0.03264 | 0.02603 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | family_only__past_returns | 355.000 | 0.05073 | 0.03121 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 355.000 | 0.14219 | 0.07139 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | family_only__risk_control | 355.000 | -0.01258 | -0.01438 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 355.000 | 0.09411 | 0.05585 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 355.000 | 0.01428 | -0.00635 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 355.000 | 0.03151 | 0.01059 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 355.000 | 0.08030 | 0.05316 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 355.000 | -0.00721 | -0.00851 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 355.000 | 0.10933 | 0.04651 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | ridge | combined_all | 355.000 | 0.05567 | 0.01609 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | ridge | ablation_without__cross_security | 355.000 | 0.07546 | 0.02666 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | ridge | ablation_without__past_returns | 355.000 | 0.08229 | 0.03490 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | ridge | ablation_without__pit_liquidity | 355.000 | 0.02559 | 0.01208 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | ridge | ablation_without__risk_control | 355.000 | 0.05993 | 0.01372 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | ridge | family_only__cross_security | 355.000 | 0.05677 | 0.01846 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | ridge | family_only__past_returns | 355.000 | 0.04934 | 0.01731 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | ridge | family_only__pit_liquidity | 355.000 | 0.10908 | 0.00788 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | B | ridge | family_only__risk_control | 355.000 | -0.03984 | -0.03890 |  |  |  |  |
| wf3 | oos_70_80 | 60.000 | C | constant_baseline | constant_baseline | 355.000 |  | 0.00000 | 0.19439 | 0.50000 | 0.49301 | 0.19439 |
| wf3 | oos_70_80 | 60.000 | C | external_reference | frozen_rs_240_60 | 355.000 | 0.09116 | 0.06504 | 0.31585 | 0.56862 |  | 0.25944 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | combined_all | 355.000 | 0.13688 | 0.08307 | 0.33242 | 0.60198 | 0.48455 | 0.27746 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | ablation_without__cross_security | 355.000 | 0.14474 | 0.07969 | 0.33179 | 0.60738 | 0.48288 | 0.27408 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | ablation_without__past_returns | 355.000 | 0.11671 | 0.08279 | 0.32771 | 0.58702 | 0.48610 | 0.27718 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 355.000 | 0.14086 | 0.07124 | 0.31316 | 0.60412 | 0.48614 | 0.26563 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | ablation_without__risk_control | 355.000 | 0.11930 | 0.07716 | 0.32637 | 0.58948 | 0.48698 | 0.27155 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | family_only__cross_security | 355.000 | 0.11533 | 0.08617 | 0.32197 | 0.58532 | 0.48795 | 0.28056 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | family_only__past_returns | 355.000 | 0.13942 | 0.09180 | 0.33035 | 0.60275 | 0.48472 | 0.28620 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 355.000 | 0.06820 | 0.02476 | 0.29216 | 0.54994 | 0.49152 | 0.21915 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | family_only__risk_control | 355.000 | 0.11919 | 0.05462 | 0.31595 | 0.58770 | 0.48668 | 0.24901 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 355.000 | 0.10991 | 0.08138 | 0.32757 | 0.58207 | 0.48827 | 0.27577 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 355.000 | 0.13403 | 0.07744 | 0.34142 | 0.59915 | 0.48391 | 0.27183 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 355.000 | 0.13494 | 0.08138 | 0.32212 | 0.59942 | 0.48606 | 0.27577 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 355.000 | 0.13550 | 0.09011 | 0.33670 | 0.60035 | 0.48441 | 0.28451 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 355.000 | 0.13198 | 0.07209 | 0.31944 | 0.59766 | 0.48642 | 0.26648 |
| wf3 | oos_70_80 | 60.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 355.000 | 0.14700 | 0.08730 | 0.33331 | 0.60768 | 0.48265 | 0.28169 |
| wf3 | oos_70_80 | 60.000 | C | ridge | combined_all | 355.000 | 0.12926 | 0.07434 | 0.32433 | 0.59623 | 0.48476 | 0.26873 |
| wf3 | oos_70_80 | 60.000 | C | ridge | ablation_without__cross_security | 355.000 | 0.17452 | 0.09068 | 0.35529 | 0.62901 | 0.48006 | 0.28507 |
| wf3 | oos_70_80 | 60.000 | C | ridge | ablation_without__past_returns | 355.000 | 0.15646 | 0.08082 | 0.34524 | 0.61581 | 0.48147 | 0.27521 |
| wf3 | oos_70_80 | 60.000 | C | ridge | ablation_without__pit_liquidity | 355.000 | 0.12923 | 0.07518 | 0.32794 | 0.59627 | 0.48470 | 0.26958 |
| wf3 | oos_70_80 | 60.000 | C | ridge | ablation_without__risk_control | 355.000 | 0.10040 | 0.07434 | 0.32967 | 0.57507 | 0.48753 | 0.26873 |
| wf3 | oos_70_80 | 60.000 | C | ridge | family_only__cross_security | 355.000 | 0.12693 | 0.09603 | 0.34834 | 0.59424 | 0.48488 | 0.29042 |
| wf3 | oos_70_80 | 60.000 | C | ridge | family_only__past_returns | 355.000 | 0.13493 | 0.09631 | 0.35869 | 0.60053 | 0.48421 | 0.29070 |
| wf3 | oos_70_80 | 60.000 | C | ridge | family_only__pit_liquidity | 355.000 | 0.01198 | -0.02031 | 0.25889 | 0.50606 | 0.49296 | 0.17408 |
| wf3 | oos_70_80 | 60.000 | C | ridge | family_only__risk_control | 355.000 | 0.15230 | 0.06533 | 0.32203 | 0.61149 | 0.48579 | 0.25972 |
| wf4 | oos_80_90 | 5.000 | A | constant_baseline | constant_baseline | 410.000 |  | 0.00000 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | external_reference | frozen_rs_240_60 | 410.000 | 0.00637 | 0.00099 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | combined_all | 410.000 | 0.03012 | 0.00070 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | ablation_without__cross_security | 410.000 | 0.01154 | -0.00045 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | ablation_without__past_returns | 410.000 | 0.02770 | 0.00088 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 410.000 | 0.02964 | 0.00098 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | ablation_without__risk_control | 410.000 | 0.02407 | 0.00001 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | family_only__cross_security | 410.000 | 0.03160 | 0.00084 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | family_only__past_returns | 410.000 | 0.01799 | -0.00028 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 410.000 | 0.02338 | -0.00034 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | family_only__risk_control | 410.000 | -0.02052 | -0.00199 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 410.000 | 0.01720 | -0.00024 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 410.000 | 0.02891 | 0.00045 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 410.000 | 0.02720 | 0.00035 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 410.000 | 0.02499 | 0.00039 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 410.000 | 0.02561 | 0.00037 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 410.000 | 0.00081 | 0.00020 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | ridge | combined_all | 410.000 | 0.02816 | 0.00163 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | ridge | ablation_without__cross_security | 410.000 | 0.02585 | 0.00167 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | ridge | ablation_without__past_returns | 410.000 | 0.02785 | 0.00141 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | ridge | ablation_without__pit_liquidity | 410.000 | 0.02293 | 0.00126 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | ridge | ablation_without__risk_control | 410.000 | 0.02533 | 0.00108 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | ridge | family_only__cross_security | 410.000 | 0.01760 | 0.00041 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | ridge | family_only__past_returns | 410.000 | 0.01726 | 0.00111 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | ridge | family_only__pit_liquidity | 410.000 | 0.02542 | -0.00089 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | A | ridge | family_only__risk_control | 410.000 | -0.06191 | -0.00266 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | constant_baseline | constant_baseline | 410.000 |  | 0.00000 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | external_reference | frozen_rs_240_60 | 410.000 | 0.00637 | -0.01151 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | combined_all | 410.000 | 0.03445 | -0.00062 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | ablation_without__cross_security | 410.000 | 0.02483 | 0.00143 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | ablation_without__past_returns | 410.000 | 0.04044 | 0.00797 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 410.000 | 0.05057 | 0.01049 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | ablation_without__risk_control | 410.000 | 0.03540 | 0.00161 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | family_only__cross_security | 410.000 | 0.02516 | 0.00364 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | family_only__past_returns | 410.000 | 0.03493 | 0.00373 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 410.000 | 0.03020 | 0.00555 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | family_only__risk_control | 410.000 | 0.00672 | -0.01075 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 410.000 | 0.03998 | 0.00706 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 410.000 | 0.03866 | 0.01142 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 410.000 | 0.04295 | 0.00862 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 410.000 | 0.03456 | 0.00383 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 410.000 | 0.03312 | 0.00583 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 410.000 | 0.02190 | 0.00163 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | ridge | combined_all | 410.000 | 0.03480 | 0.01636 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | ridge | ablation_without__cross_security | 410.000 | 0.02840 | 0.01479 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | ridge | ablation_without__past_returns | 410.000 | 0.04004 | 0.01786 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | ridge | ablation_without__pit_liquidity | 410.000 | 0.02700 | 0.00842 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | ridge | ablation_without__risk_control | 410.000 | 0.02140 | -0.00032 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | ridge | family_only__cross_security | 410.000 | 0.01140 | -0.00580 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | ridge | family_only__past_returns | 410.000 | 0.00512 | -0.00760 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | ridge | family_only__pit_liquidity | 410.000 | 0.02542 | 0.00090 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | B | ridge | family_only__risk_control | 410.000 | 0.06191 | 0.01153 |  |  |  |  |
| wf4 | oos_80_90 | 5.000 | C | constant_baseline | constant_baseline | 410.000 |  | 0.00000 | 0.19837 | 0.50000 | 0.49829 | 0.19837 |
| wf4 | oos_80_90 | 5.000 | C | external_reference | frozen_rs_240_60 | 410.000 | 0.03053 | 0.01724 | 0.28277 | 0.52103 |  | 0.21561 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | combined_all | 410.000 | 0.09116 | 0.03651 | 0.30754 | 0.56656 | 0.49404 | 0.23488 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | ablation_without__cross_security | 410.000 | 0.09213 | 0.04748 | 0.31362 | 0.56722 | 0.49379 | 0.24585 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | ablation_without__past_returns | 410.000 | 0.09071 | 0.03700 | 0.30453 | 0.56645 | 0.49408 | 0.23537 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 410.000 | 0.09534 | 0.04139 | 0.31282 | 0.56961 | 0.49342 | 0.23976 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | ablation_without__risk_control | 410.000 | 0.06954 | 0.03431 | 0.29615 | 0.55048 | 0.49648 | 0.23268 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | family_only__cross_security | 410.000 | 0.06920 | 0.02773 | 0.29303 | 0.55017 | 0.49597 | 0.22610 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | family_only__past_returns | 410.000 | 0.07609 | 0.03724 | 0.30151 | 0.55461 | 0.49525 | 0.23561 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 410.000 | -0.01730 | 0.00114 | 0.25872 | 0.48696 | 0.49982 | 0.19951 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | family_only__risk_control | 410.000 | 0.09389 | 0.04846 | 0.30926 | 0.56939 | 0.49400 | 0.24683 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 410.000 | 0.06304 | 0.02626 | 0.28948 | 0.54571 | 0.49740 | 0.22463 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 410.000 | 0.09945 | 0.04773 | 0.31329 | 0.57268 | 0.49303 | 0.24610 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 410.000 | 0.08178 | 0.04480 | 0.30129 | 0.55906 | 0.49503 | 0.24317 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 410.000 | 0.06317 | 0.03261 | 0.30079 | 0.54565 | 0.49671 | 0.23098 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 410.000 | 0.10276 | 0.05212 | 0.31816 | 0.57460 | 0.49280 | 0.25049 |
| wf4 | oos_80_90 | 5.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 410.000 | 0.07680 | 0.04212 | 0.29771 | 0.55671 | 0.49558 | 0.24049 |
| wf4 | oos_80_90 | 5.000 | C | ridge | combined_all | 410.000 | 0.09667 | 0.05309 | 0.30996 | 0.57056 | 0.49328 | 0.25146 |
| wf4 | oos_80_90 | 5.000 | C | ridge | ablation_without__cross_security | 410.000 | 0.09720 | 0.05748 | 0.30938 | 0.57130 | 0.49327 | 0.25585 |
| wf4 | oos_80_90 | 5.000 | C | ridge | ablation_without__past_returns | 410.000 | 0.09894 | 0.05602 | 0.31244 | 0.57227 | 0.49306 | 0.25439 |
| wf4 | oos_80_90 | 5.000 | C | ridge | ablation_without__pit_liquidity | 410.000 | 0.09861 | 0.04992 | 0.31223 | 0.57189 | 0.49296 | 0.24829 |
| wf4 | oos_80_90 | 5.000 | C | ridge | ablation_without__risk_control | 410.000 | 0.08221 | 0.04895 | 0.30340 | 0.55853 | 0.49491 | 0.24732 |
| wf4 | oos_80_90 | 5.000 | C | ridge | family_only__cross_security | 410.000 | 0.08377 | 0.04480 | 0.30459 | 0.55959 | 0.49475 | 0.24317 |
| wf4 | oos_80_90 | 5.000 | C | ridge | family_only__past_returns | 410.000 | 0.06062 | 0.02602 | 0.29473 | 0.54277 | 0.49645 | 0.22439 |
| wf4 | oos_80_90 | 5.000 | C | ridge | family_only__pit_liquidity | 410.000 | -0.02738 | -0.02447 | 0.25348 | 0.48107 | 0.49878 | 0.17390 |
| wf4 | oos_80_90 | 5.000 | C | ridge | family_only__risk_control | 410.000 | 0.09514 | 0.04407 | 0.31779 | 0.57025 | 0.49386 | 0.24244 |
| wf4 | oos_80_90 | 20.000 | A | constant_baseline | constant_baseline | 410.000 |  | 0.00000 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | external_reference | frozen_rs_240_60 | 410.000 | 0.02201 | 0.00129 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | combined_all | 410.000 | 0.04423 | 0.00613 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | ablation_without__cross_security | 410.000 | 0.06167 | 0.00835 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | ablation_without__past_returns | 410.000 | 0.04574 | 0.00248 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 410.000 | 0.06001 | 0.00863 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | ablation_without__risk_control | 410.000 | 0.01822 | 0.00271 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | family_only__cross_security | 410.000 | 0.01831 | -0.00317 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | family_only__past_returns | 410.000 | 0.03812 | 0.00455 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 410.000 | 0.01230 | -0.00429 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | family_only__risk_control | 410.000 | 0.01983 | 0.00384 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 410.000 | 0.01915 | -0.00039 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 410.000 | 0.05016 | 0.00154 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 410.000 | 0.03195 | 0.00269 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 410.000 | 0.05236 | 0.00621 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 410.000 | 0.05012 | 0.00338 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 410.000 | 0.03478 | 0.00175 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | ridge | combined_all | 410.000 | 0.06459 | 0.00784 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | ridge | ablation_without__cross_security | 410.000 | 0.06751 | 0.00675 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | ridge | ablation_without__past_returns | 410.000 | 0.05755 | 0.00219 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | ridge | ablation_without__pit_liquidity | 410.000 | 0.06216 | 0.00665 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | ridge | ablation_without__risk_control | 410.000 | 0.06292 | 0.00726 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | ridge | family_only__cross_security | 410.000 | 0.04688 | 0.00015 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | ridge | family_only__past_returns | 410.000 | 0.06246 | 0.00522 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | ridge | family_only__pit_liquidity | 410.000 | 0.02981 | 0.00086 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | A | ridge | family_only__risk_control | 410.000 | -0.07844 | -0.01362 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | constant_baseline | constant_baseline | 410.000 |  | 0.00000 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | external_reference | frozen_rs_240_60 | 410.000 | 0.02201 | -0.01662 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | combined_all | 410.000 | 0.03058 | 0.00045 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | ablation_without__cross_security | 410.000 | 0.03908 | 0.01674 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | ablation_without__past_returns | 410.000 | 0.03289 | -0.00230 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 410.000 | 0.02412 | 0.00033 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | ablation_without__risk_control | 410.000 | 0.04145 | 0.00842 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | family_only__cross_security | 410.000 | 0.00578 | -0.01351 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | family_only__past_returns | 410.000 | 0.03952 | 0.01322 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 410.000 | 0.02398 | 0.00802 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | family_only__risk_control | 410.000 | 0.02163 | -0.00880 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 410.000 | 0.01930 | -0.00018 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 410.000 | 0.03437 | -0.00130 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 410.000 | 0.02104 | -0.00137 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 410.000 | 0.03922 | 0.01844 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 410.000 | 0.04142 | 0.01265 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 410.000 | 0.06033 | 0.01523 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | ridge | combined_all | 410.000 | 0.05554 | 0.01909 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | ridge | ablation_without__cross_security | 410.000 | 0.05603 | 0.01322 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | ridge | ablation_without__past_returns | 410.000 | 0.04624 | 0.00705 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | ridge | ablation_without__pit_liquidity | 410.000 | 0.05115 | 0.01483 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | ridge | ablation_without__risk_control | 410.000 | 0.04824 | 0.01178 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | ridge | family_only__cross_security | 410.000 | 0.02698 | -0.01596 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | ridge | family_only__past_returns | 410.000 | 0.03931 | 0.00379 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | ridge | family_only__pit_liquidity | 410.000 | 0.02981 | 0.00944 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | B | ridge | family_only__risk_control | 410.000 | 0.07844 | 0.01040 |  |  |  |  |
| wf4 | oos_80_90 | 20.000 | C | constant_baseline | constant_baseline | 410.000 |  | 0.00000 | 0.20416 | 0.50000 | 0.50611 | 0.20416 |
| wf4 | oos_80_90 | 20.000 | C | external_reference | frozen_rs_240_60 | 410.000 | 0.02789 | 0.01048 | 0.28863 | 0.52077 |  | 0.21463 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | combined_all | 410.000 | 0.07760 | 0.04145 | 0.29993 | 0.55574 | 0.50513 | 0.24561 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | ablation_without__cross_security | 410.000 | 0.06156 | 0.03902 | 0.30129 | 0.54371 | 0.50546 | 0.24317 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | ablation_without__past_returns | 410.000 | 0.07224 | 0.04072 | 0.29915 | 0.55201 | 0.50487 | 0.24488 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 410.000 | 0.06685 | 0.03877 | 0.29925 | 0.54841 | 0.50565 | 0.24293 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | ablation_without__risk_control | 410.000 | 0.05525 | 0.03950 | 0.28941 | 0.53936 | 0.50741 | 0.24366 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | family_only__cross_security | 410.000 | 0.04338 | 0.02023 | 0.27587 | 0.53148 | 0.50796 | 0.22439 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | family_only__past_returns | 410.000 | 0.04861 | 0.03511 | 0.29887 | 0.53413 | 0.50593 | 0.23927 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 410.000 | -0.02411 | -0.01513 | 0.25330 | 0.48316 | 0.50920 | 0.18902 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | family_only__risk_control | 410.000 | 0.06840 | 0.02365 | 0.30843 | 0.54893 | 0.50343 | 0.22780 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 410.000 | 0.05834 | 0.02341 | 0.27858 | 0.54201 | 0.50694 | 0.22756 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 410.000 | 0.07643 | 0.03463 | 0.30898 | 0.55535 | 0.50347 | 0.23878 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 410.000 | 0.04673 | 0.02219 | 0.29154 | 0.53365 | 0.50801 | 0.22634 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 410.000 | 0.03770 | 0.03072 | 0.28960 | 0.52630 | 0.50742 | 0.23488 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 410.000 | 0.06855 | 0.04975 | 0.31252 | 0.54881 | 0.50408 | 0.25390 |
| wf4 | oos_80_90 | 20.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 410.000 | 0.07515 | 0.04584 | 0.30684 | 0.55409 | 0.50340 | 0.25000 |
| wf4 | oos_80_90 | 20.000 | C | ridge | combined_all | 410.000 | 0.07762 | 0.03877 | 0.31390 | 0.55620 | 0.50270 | 0.24293 |
| wf4 | oos_80_90 | 20.000 | C | ridge | ablation_without__cross_security | 410.000 | 0.08019 | 0.04463 | 0.31845 | 0.55816 | 0.50227 | 0.24878 |
| wf4 | oos_80_90 | 20.000 | C | ridge | ablation_without__past_returns | 410.000 | 0.08748 | 0.04584 | 0.31031 | 0.56311 | 0.50240 | 0.25000 |
| wf4 | oos_80_90 | 20.000 | C | ridge | ablation_without__pit_liquidity | 410.000 | 0.07765 | 0.04219 | 0.31544 | 0.55621 | 0.50252 | 0.24634 |
| wf4 | oos_80_90 | 20.000 | C | ridge | ablation_without__risk_control | 410.000 | 0.06753 | 0.03682 | 0.30719 | 0.54902 | 0.50348 | 0.24098 |
| wf4 | oos_80_90 | 20.000 | C | ridge | family_only__cross_security | 410.000 | 0.07218 | 0.03560 | 0.30757 | 0.55216 | 0.50331 | 0.23976 |
| wf4 | oos_80_90 | 20.000 | C | ridge | family_only__past_returns | 410.000 | 0.06232 | 0.03292 | 0.29906 | 0.54538 | 0.50383 | 0.23707 |
| wf4 | oos_80_90 | 20.000 | C | ridge | family_only__pit_liquidity | 410.000 | -0.03112 | -0.01708 | 0.26682 | 0.47809 | 0.50638 | 0.18707 |
| wf4 | oos_80_90 | 20.000 | C | ridge | family_only__risk_control | 410.000 | 0.07431 | 0.02560 | 0.30875 | 0.55360 | 0.50343 | 0.22976 |
| wf4 | oos_80_90 | 60.000 | A | constant_baseline | constant_baseline | 410.000 |  | 0.00000 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | external_reference | frozen_rs_240_60 | 410.000 | 0.06572 | -0.00205 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | combined_all | 410.000 | 0.03416 | -0.00520 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | ablation_without__cross_security | 410.000 | 0.07877 | 0.01175 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | ablation_without__past_returns | 410.000 | 0.00530 | -0.00928 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | ablation_without__pit_liquidity | 410.000 | 0.05696 | -0.00292 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | ablation_without__risk_control | 410.000 | 0.04715 | 0.00134 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | family_only__cross_security | 410.000 | 0.01706 | -0.00801 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | family_only__past_returns | 410.000 | 0.07550 | -0.00284 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | family_only__pit_liquidity | 410.000 | 0.04572 | 0.01002 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | family_only__risk_control | 410.000 | -0.00175 | -0.01339 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 410.000 | 0.02447 | -0.00831 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | interaction__cross_security__risk_control | 410.000 | 0.03285 | -0.00407 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__cross_security | 410.000 | 0.02694 | -0.01133 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 410.000 | 0.06219 | 0.00826 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | interaction__past_returns__risk_control | 410.000 | 0.08315 | 0.00796 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 410.000 | 0.04159 | 0.00543 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | ridge | combined_all | 410.000 | 0.10289 | 0.00398 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | ridge | ablation_without__cross_security | 410.000 | 0.10822 | 0.01469 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | ridge | ablation_without__past_returns | 410.000 | 0.10387 | 0.00202 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | ridge | ablation_without__pit_liquidity | 410.000 | 0.09103 | -0.00369 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | ridge | ablation_without__risk_control | 410.000 | 0.09608 | 0.00292 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | ridge | family_only__cross_security | 410.000 | 0.07600 | -0.01064 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | ridge | family_only__past_returns | 410.000 | 0.08228 | 0.00747 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | ridge | family_only__pit_liquidity | 410.000 | 0.06643 | 0.00503 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | A | ridge | family_only__risk_control | 410.000 | 0.09233 | 0.01081 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | constant_baseline | constant_baseline | 410.000 |  | 0.00000 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | external_reference | frozen_rs_240_60 | 410.000 | 0.06572 | -0.00098 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | combined_all | 410.000 | 0.03709 | 0.01282 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | ablation_without__cross_security | 410.000 | 0.08953 | 0.03106 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | ablation_without__past_returns | 410.000 | 0.02186 | 0.00466 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | ablation_without__pit_liquidity | 410.000 | 0.04348 | -0.00064 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | ablation_without__risk_control | 410.000 | 0.04493 | 0.00408 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | family_only__cross_security | 410.000 | 0.01927 | 0.00137 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | family_only__past_returns | 410.000 | 0.06617 | 0.00670 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | family_only__pit_liquidity | 410.000 | 0.05075 | 0.01699 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | family_only__risk_control | 410.000 | 0.01101 | -0.00663 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 410.000 | 0.03475 | -0.00075 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | interaction__cross_security__risk_control | 410.000 | 0.03418 | 0.00742 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__cross_security | 410.000 | 0.01480 | -0.01132 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 410.000 | 0.04605 | 0.02384 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | interaction__past_returns__risk_control | 410.000 | 0.06923 | 0.01019 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 410.000 | 0.04635 | 0.01685 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | ridge | combined_all | 410.000 | 0.09987 | 0.02218 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | ridge | ablation_without__cross_security | 410.000 | 0.10905 | 0.03317 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | ridge | ablation_without__past_returns | 410.000 | 0.10760 | 0.02066 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | ridge | ablation_without__pit_liquidity | 410.000 | 0.08791 | -0.00060 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | ridge | ablation_without__risk_control | 410.000 | 0.08882 | 0.01276 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | ridge | family_only__cross_security | 410.000 | 0.06835 | -0.01591 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | ridge | family_only__past_returns | 410.000 | 0.07934 | 0.00841 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | ridge | family_only__pit_liquidity | 410.000 | 0.06643 | 0.00716 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | B | ridge | family_only__risk_control | 410.000 | 0.09233 | 0.02371 |  |  |  |  |
| wf4 | oos_80_90 | 60.000 | C | constant_baseline | constant_baseline | 410.000 |  | 0.00000 | 0.21623 | 0.50000 | 0.52252 | 0.21623 |
| wf4 | oos_80_90 | 60.000 | C | external_reference | frozen_rs_240_60 | 410.000 | 0.05771 | 0.03621 | 0.31887 | 0.54097 |  | 0.25244 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | combined_all | 410.000 | 0.02470 | 0.02206 | 0.30593 | 0.51726 | 0.53299 | 0.23829 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | ablation_without__cross_security | 410.000 | 0.07033 | 0.03133 | 0.33035 | 0.54942 | 0.52208 | 0.24756 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | ablation_without__past_returns | 410.000 | 0.01880 | 0.00694 | 0.30051 | 0.51300 | 0.53436 | 0.22317 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | ablation_without__pit_liquidity | 410.000 | 0.02727 | 0.02426 | 0.29385 | 0.51927 | 0.53098 | 0.24049 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | ablation_without__risk_control | 410.000 | 0.02772 | 0.01914 | 0.29511 | 0.51908 | 0.53172 | 0.23537 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | family_only__cross_security | 410.000 | 0.01190 | 0.00548 | 0.28971 | 0.50819 | 0.53137 | 0.22171 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | family_only__past_returns | 410.000 | 0.05383 | 0.01987 | 0.30980 | 0.53805 | 0.52382 | 0.23610 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | family_only__pit_liquidity | 410.000 | -0.00919 | -0.01794 | 0.26643 | 0.49313 | 0.52828 | 0.19829 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | family_only__risk_control | 410.000 | 0.03245 | 0.00060 | 0.28786 | 0.52343 | 0.52409 | 0.21683 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | interaction__cross_security__pit_liquidity | 410.000 | 0.03540 | 0.01182 | 0.29535 | 0.52447 | 0.53145 | 0.22805 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | interaction__cross_security__risk_control | 410.000 | 0.01698 | 0.00450 | 0.28769 | 0.51195 | 0.53262 | 0.22073 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__cross_security | 410.000 | 0.02204 | 0.02157 | 0.28729 | 0.51526 | 0.53121 | 0.23780 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__pit_liquidity | 410.000 | 0.06024 | 0.03596 | 0.31988 | 0.54224 | 0.52377 | 0.25220 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | interaction__past_returns__risk_control | 410.000 | 0.05750 | 0.02694 | 0.31084 | 0.54090 | 0.52372 | 0.24317 |
| wf4 | oos_80_90 | 60.000 | C | hist_gradient_boosting | interaction__risk_control__pit_liquidity | 410.000 | 0.04114 | 0.02475 | 0.29650 | 0.52846 | 0.52624 | 0.24098 |
| wf4 | oos_80_90 | 60.000 | C | ridge | combined_all | 410.000 | 0.08509 | 0.03011 | 0.32605 | 0.56003 | 0.51931 | 0.24634 |
| wf4 | oos_80_90 | 60.000 | C | ridge | ablation_without__cross_security | 410.000 | 0.07044 | 0.04792 | 0.33195 | 0.54975 | 0.51879 | 0.26415 |
| wf4 | oos_80_90 | 60.000 | C | ridge | ablation_without__past_returns | 410.000 | 0.08971 | 0.03621 | 0.33361 | 0.56323 | 0.51873 | 0.25244 |
| wf4 | oos_80_90 | 60.000 | C | ridge | ablation_without__pit_liquidity | 410.000 | 0.08508 | 0.02987 | 0.32641 | 0.56003 | 0.51932 | 0.24610 |
| wf4 | oos_80_90 | 60.000 | C | ridge | ablation_without__risk_control | 410.000 | 0.08915 | 0.02816 | 0.32125 | 0.56290 | 0.51878 | 0.24439 |
| wf4 | oos_80_90 | 60.000 | C | ridge | family_only__cross_security | 410.000 | 0.08961 | 0.02694 | 0.32538 | 0.56322 | 0.51827 | 0.24317 |
| wf4 | oos_80_90 | 60.000 | C | ridge | family_only__past_returns | 410.000 | 0.08579 | 0.03304 | 0.32273 | 0.56045 | 0.51770 | 0.24927 |
| wf4 | oos_80_90 | 60.000 | C | ridge | family_only__pit_liquidity | 410.000 | -0.01760 | -0.02404 | 0.27433 | 0.48738 | 0.52263 | 0.19220 |
| wf4 | oos_80_90 | 60.000 | C | ridge | family_only__risk_control | 410.000 | 0.04573 | -0.00794 | 0.30680 | 0.53228 | 0.52227 | 0.20829 |

## Paired incremental comparisons

For full-vs-ablation rows, positive delta means the full model is better than the model with that family removed. For pair-vs-best-single rows, positive delta means the two-family nonlinear model is better than the stronger of its two family-only models on the same date. For combined-vs-frozen-RS rows, positive delta means the combined ML score is better than frozen RS. For log loss, signs are reversed so positive always favors the richer specification.

| Fold | H | Target | Algorithm | Comparison | Metric | Paired dates | Mean delta | Median delta | Share positive |
|---|---:|:---:|---|---|---|---:|---:|---:|---:|
| final_lockbox | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 545 | -0.026156 | -0.026427 | 0.428 |
| final_lockbox | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 545 | -0.002629 | -0.002316 | 0.409 |
| final_lockbox | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 545 | -0.002629 | -0.002316 | 0.409 |
| final_lockbox | 5 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 545 | -0.021924 | -0.028280 | 0.422 |
| final_lockbox | 5 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 545 | -0.002885 | -0.001229 | 0.426 |
| final_lockbox | 5 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 545 | -0.002885 | -0.001229 | 0.426 |
| final_lockbox | 5 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 545 | 0.012406 | 0.013574 | 0.545 |
| final_lockbox | 5 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 545 | -0.000440 | 0.000369 | 0.512 |
| final_lockbox | 5 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 545 | -0.000440 | 0.000369 | 0.512 |
| final_lockbox | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 545 | -0.010691 | -0.015751 | 0.418 |
| final_lockbox | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 545 | -0.000693 | -0.000282 | 0.468 |
| final_lockbox | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 545 | -0.000693 | -0.000282 | 0.468 |
| final_lockbox | 5 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 545 | -0.004363 | -0.000094 | 0.499 |
| final_lockbox | 5 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 545 | -0.001101 | -0.000667 | 0.444 |
| final_lockbox | 5 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 545 | -0.001101 | -0.000667 | 0.444 |
| final_lockbox | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 545 | -0.086036 | -0.066073 | 0.317 |
| final_lockbox | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 545 | -0.007914 | -0.004549 | 0.292 |
| final_lockbox | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 545 | -0.007914 | -0.004549 | 0.292 |
| final_lockbox | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 545 | -0.088023 | -0.066152 | 0.325 |
| final_lockbox | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 545 | -0.008771 | -0.005074 | 0.336 |
| final_lockbox | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 545 | -0.008771 | -0.005074 | 0.336 |
| final_lockbox | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 545 | -0.067267 | -0.068900 | 0.281 |
| final_lockbox | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 545 | -0.006006 | -0.004682 | 0.301 |
| final_lockbox | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 545 | -0.006006 | -0.004682 | 0.301 |
| final_lockbox | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 545 | -0.084523 | -0.073784 | 0.261 |
| final_lockbox | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 545 | -0.007702 | -0.004776 | 0.272 |
| final_lockbox | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 545 | -0.007702 | -0.004776 | 0.272 |
| final_lockbox | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 545 | -0.074759 | -0.045455 | 0.327 |
| final_lockbox | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 545 | -0.006887 | -0.004282 | 0.317 |
| final_lockbox | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 545 | -0.006887 | -0.004282 | 0.317 |
| final_lockbox | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 545 | -0.113436 | -0.108876 | 0.229 |
| final_lockbox | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 545 | -0.008996 | -0.006133 | 0.242 |
| final_lockbox | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 545 | -0.008996 | -0.006133 | 0.242 |
| final_lockbox | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 545 | 0.009059 | 0.008457 | 0.525 |
| final_lockbox | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 545 | 0.000270 | -0.000128 | 0.495 |
| final_lockbox | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 545 | 0.000270 | -0.000128 | 0.495 |
| final_lockbox | 5 | A | ridge | contribution_of__cross_security | spearman | 545 | -0.011892 | -0.011348 | 0.428 |
| final_lockbox | 5 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 545 | -0.000981 | -0.000264 | 0.444 |
| final_lockbox | 5 | A | ridge | contribution_of__cross_security | top10_mean_target | 545 | -0.000981 | -0.000264 | 0.444 |
| final_lockbox | 5 | A | ridge | contribution_of__past_returns | spearman | 545 | 0.006816 | 0.007098 | 0.547 |
| final_lockbox | 5 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 545 | 0.000861 | 0.000000 | 0.475 |
| final_lockbox | 5 | A | ridge | contribution_of__past_returns | top10_mean_target | 545 | 0.000861 | 0.000000 | 0.483 |
| final_lockbox | 5 | A | ridge | contribution_of__pit_liquidity | spearman | 545 | 0.002259 | 0.003946 | 0.563 |
| final_lockbox | 5 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 545 | -0.000194 | 0.000000 | 0.459 |
| final_lockbox | 5 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 545 | -0.000194 | 0.000000 | 0.461 |
| final_lockbox | 5 | A | ridge | contribution_of__risk_control | spearman | 545 | 0.005926 | 0.006129 | 0.578 |
| final_lockbox | 5 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 545 | 0.000258 | 0.000000 | 0.363 |
| final_lockbox | 5 | A | ridge | contribution_of__risk_control | top10_mean_target | 545 | 0.000258 | 0.000000 | 0.380 |
| final_lockbox | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 545 | -0.011651 | -0.017343 | 0.450 |
| final_lockbox | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 545 | -0.005742 | -0.006000 | 0.481 |
| final_lockbox | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 545 | -0.005742 | -0.006000 | 0.481 |
| final_lockbox | 5 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 545 | -0.016470 | -0.013775 | 0.453 |
| final_lockbox | 5 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 545 | -0.011285 | -0.012000 | 0.440 |
| final_lockbox | 5 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 545 | -0.011285 | -0.012000 | 0.440 |
| final_lockbox | 5 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 545 | 0.004690 | 0.004915 | 0.523 |
| final_lockbox | 5 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 545 | 0.001998 | 0.000000 | 0.490 |
| final_lockbox | 5 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 545 | 0.001998 | 0.000000 | 0.490 |
| final_lockbox | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 545 | -0.009810 | -0.010754 | 0.451 |
| final_lockbox | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 545 | -0.003320 | -0.006000 | 0.451 |
| final_lockbox | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 545 | -0.003320 | -0.006000 | 0.451 |
| final_lockbox | 5 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 545 | 0.007976 | 0.007320 | 0.527 |
| final_lockbox | 5 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 545 | 0.001783 | 0.000000 | 0.484 |
| final_lockbox | 5 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 545 | 0.001783 | 0.000000 | 0.484 |
| final_lockbox | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 545 | -0.074058 | -0.056106 | 0.308 |
| final_lockbox | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 545 | -0.040327 | -0.040000 | 0.323 |
| final_lockbox | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 545 | -0.040327 | -0.040000 | 0.323 |
| final_lockbox | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 545 | -0.058592 | -0.046346 | 0.350 |
| final_lockbox | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 545 | -0.034410 | -0.028000 | 0.317 |
| final_lockbox | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 545 | -0.034410 | -0.028000 | 0.317 |
| final_lockbox | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 545 | -0.062057 | -0.066271 | 0.275 |
| final_lockbox | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 545 | -0.038468 | -0.038776 | 0.283 |
| final_lockbox | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 545 | -0.038468 | -0.038776 | 0.283 |
| final_lockbox | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 545 | -0.085681 | -0.072637 | 0.226 |
| final_lockbox | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 545 | -0.039752 | -0.034694 | 0.303 |
| final_lockbox | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 545 | -0.039752 | -0.034694 | 0.303 |
| final_lockbox | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 545 | -0.066293 | -0.055532 | 0.323 |
| final_lockbox | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 545 | -0.037871 | -0.036000 | 0.356 |
| final_lockbox | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 545 | -0.037871 | -0.036000 | 0.356 |
| final_lockbox | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 545 | -0.093054 | -0.086128 | 0.239 |
| final_lockbox | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 545 | -0.032061 | -0.026000 | 0.367 |
| final_lockbox | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 545 | -0.032061 | -0.026000 | 0.367 |
| final_lockbox | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 545 | 0.024739 | 0.022851 | 0.560 |
| final_lockbox | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 545 | 0.008344 | 0.008163 | 0.539 |
| final_lockbox | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 545 | 0.008344 | 0.008163 | 0.539 |
| final_lockbox | 5 | B | ridge | contribution_of__cross_security | spearman | 545 | -0.003758 | -0.000694 | 0.484 |
| final_lockbox | 5 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 545 | 0.000977 | 0.000000 | 0.455 |
| final_lockbox | 5 | B | ridge | contribution_of__cross_security | top10_mean_target | 545 | 0.000977 | 0.000000 | 0.455 |
| final_lockbox | 5 | B | ridge | contribution_of__past_returns | spearman | 545 | 0.008958 | 0.009881 | 0.563 |
| final_lockbox | 5 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 545 | -0.000437 | 0.000000 | 0.437 |
| final_lockbox | 5 | B | ridge | contribution_of__past_returns | top10_mean_target | 545 | -0.000437 | 0.000000 | 0.437 |
| final_lockbox | 5 | B | ridge | contribution_of__pit_liquidity | spearman | 545 | -0.000264 | 0.005714 | 0.538 |
| final_lockbox | 5 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 545 | -0.001002 | -0.002000 | 0.488 |
| final_lockbox | 5 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 545 | -0.001002 | -0.002000 | 0.488 |
| final_lockbox | 5 | B | ridge | contribution_of__risk_control | spearman | 545 | 0.015449 | 0.012488 | 0.567 |
| final_lockbox | 5 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 545 | 0.001259 | 0.000000 | 0.481 |
| final_lockbox | 5 | B | ridge | contribution_of__risk_control | top10_mean_target | 545 | 0.001259 | 0.000000 | 0.481 |
| final_lockbox | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 545 | 0.006129 | 0.004270 | 0.525 |
| final_lockbox | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 545 | 0.032333 | 0.027027 | 0.549 |
| final_lockbox | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 545 | 0.045544 | 0.036853 | 0.549 |
| final_lockbox | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 545 | 0.011376 | 0.000000 | 0.396 |
| final_lockbox | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 545 | 0.011376 | 0.000000 | 0.396 |
| final_lockbox | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 545 | 0.011376 | 0.000000 | 0.396 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 545 | -0.005707 | -0.003517 | 0.464 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 545 | -0.000822 | -0.000572 | 0.453 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 545 | -0.003782 | -0.003086 | 0.461 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 545 | -0.005370 | -0.004320 | 0.457 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 545 | -0.008257 | 0.000000 | 0.268 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 545 | -0.008257 | 0.000000 | 0.268 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 545 | -0.008257 | 0.000000 | 0.268 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 545 | 0.004435 | 0.003190 | 0.525 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 545 | 0.000767 | 0.000707 | 0.547 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 545 | 0.003564 | 0.003472 | 0.517 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 545 | 0.004796 | 0.004640 | 0.510 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 545 | 0.005505 | 0.000000 | 0.308 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 545 | 0.005505 | 0.000000 | 0.308 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 545 | 0.005505 | 0.000000 | 0.308 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 545 | -0.004980 | -0.002604 | 0.462 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 545 | -0.000575 | -0.000381 | 0.470 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 545 | -0.003418 | -0.003125 | 0.457 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 545 | -0.004840 | -0.004437 | 0.450 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 545 | -0.011376 | 0.000000 | 0.213 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 545 | -0.011376 | 0.000000 | 0.213 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 545 | -0.011376 | 0.000000 | 0.213 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 545 | -0.001716 | -0.002239 | 0.477 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 545 | -0.000581 | -0.000045 | 0.495 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 545 | -0.004824 | -0.002941 | 0.479 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 545 | -0.006015 | -0.004128 | 0.475 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 545 | 0.001101 | 0.000000 | 0.292 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 545 | 0.001101 | 0.000000 | 0.292 |
| final_lockbox | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 545 | 0.001101 | 0.000000 | 0.292 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 545 | -0.037563 | -0.027830 | 0.306 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 545 | -0.005395 | -0.004236 | 0.286 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 545 | -0.043292 | -0.022857 | 0.325 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 545 | -0.059585 | -0.030782 | 0.316 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 545 | -0.057064 | 0.000000 | 0.130 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 545 | -0.057064 | 0.000000 | 0.130 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 545 | -0.057064 | 0.000000 | 0.130 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 545 | -0.051279 | -0.043260 | 0.248 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 545 | -0.008003 | -0.007782 | 0.176 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 545 | -0.057920 | -0.053968 | 0.180 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 545 | -0.079760 | -0.072941 | 0.178 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 545 | -0.065505 | -0.100000 | 0.077 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 545 | -0.065505 | -0.100000 | 0.077 |
| final_lockbox | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 545 | -0.065505 | -0.100000 | 0.077 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 545 | -0.038529 | -0.031717 | 0.242 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 545 | -0.005670 | -0.005603 | 0.237 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 545 | -0.045434 | -0.047619 | 0.222 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 545 | -0.062153 | -0.064900 | 0.222 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 545 | -0.050642 | 0.000000 | 0.116 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 545 | -0.050642 | 0.000000 | 0.116 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 545 | -0.050642 | 0.000000 | 0.116 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 545 | -0.034058 | -0.024435 | 0.310 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 545 | -0.005355 | -0.003640 | 0.257 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 545 | -0.044205 | -0.024306 | 0.277 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 545 | -0.061088 | -0.034493 | 0.272 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 545 | -0.054495 | 0.000000 | 0.139 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 545 | -0.054495 | 0.000000 | 0.139 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 545 | -0.054495 | 0.000000 | 0.139 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 545 | -0.050382 | -0.042746 | 0.270 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 545 | -0.008998 | -0.008143 | 0.200 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 545 | -0.070991 | -0.061404 | 0.206 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 545 | -0.097463 | -0.084304 | 0.204 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 545 | -0.063486 | -0.100000 | 0.130 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 545 | -0.063486 | -0.100000 | 0.130 |
| final_lockbox | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 545 | -0.063486 | -0.100000 | 0.130 |
| final_lockbox | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 545 | -0.041979 | -0.039342 | 0.286 |
| final_lockbox | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 545 | -0.009089 | -0.006131 | 0.202 |
| final_lockbox | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 545 | -0.061761 | -0.043860 | 0.250 |
| final_lockbox | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 545 | -0.084413 | -0.059676 | 0.250 |
| final_lockbox | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 545 | -0.060183 | -0.100000 | 0.139 |
| final_lockbox | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 545 | -0.060183 | -0.100000 | 0.139 |
| final_lockbox | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 545 | -0.060183 | -0.100000 | 0.139 |
| final_lockbox | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 545 | 0.015008 | 0.016364 | 0.565 |
| final_lockbox | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 545 | 0.035518 | 0.038889 | 0.572 |
| final_lockbox | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 545 | 0.050478 | 0.053505 | 0.572 |
| final_lockbox | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 545 | 0.019817 | 0.000000 | 0.440 |
| final_lockbox | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 545 | 0.019817 | 0.000000 | 0.440 |
| final_lockbox | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 545 | 0.019817 | 0.000000 | 0.440 |
| final_lockbox | 5 | C | ridge | contribution_of__cross_security | average_precision | 545 | -0.003249 | 0.000111 | 0.503 |
| final_lockbox | 5 | C | ridge | contribution_of__cross_security | log_loss | 545 | -0.000098 | -0.000019 | 0.499 |
| final_lockbox | 5 | C | ridge | contribution_of__cross_security | roc_auc | 545 | 0.001790 | 0.000000 | 0.508 |
| final_lockbox | 5 | C | ridge | contribution_of__cross_security | spearman | 545 | 0.002555 | 0.000000 | 0.497 |
| final_lockbox | 5 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 545 | 0.001651 | 0.000000 | 0.182 |
| final_lockbox | 5 | C | ridge | contribution_of__cross_security | top10_mean_target | 545 | 0.001651 | 0.000000 | 0.182 |
| final_lockbox | 5 | C | ridge | contribution_of__cross_security | top10_precision | 545 | 0.001651 | 0.000000 | 0.182 |
| final_lockbox | 5 | C | ridge | contribution_of__past_returns | average_precision | 545 | 0.003173 | 0.001050 | 0.539 |
| final_lockbox | 5 | C | ridge | contribution_of__past_returns | log_loss | 545 | 0.000244 | 0.000108 | 0.525 |
| final_lockbox | 5 | C | ridge | contribution_of__past_returns | roc_auc | 545 | 0.001657 | 0.002924 | 0.527 |
| final_lockbox | 5 | C | ridge | contribution_of__past_returns | spearman | 545 | 0.002410 | 0.004116 | 0.516 |
| final_lockbox | 5 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 545 | 0.003670 | 0.000000 | 0.194 |
| final_lockbox | 5 | C | ridge | contribution_of__past_returns | top10_mean_target | 545 | 0.003670 | 0.000000 | 0.194 |
| final_lockbox | 5 | C | ridge | contribution_of__past_returns | top10_precision | 545 | 0.003670 | 0.000000 | 0.194 |
| final_lockbox | 5 | C | ridge | contribution_of__pit_liquidity | average_precision | 545 | 0.000442 | 0.000788 | 0.545 |
| final_lockbox | 5 | C | ridge | contribution_of__pit_liquidity | log_loss | 545 | -0.000013 | 0.000019 | 0.505 |
| final_lockbox | 5 | C | ridge | contribution_of__pit_liquidity | roc_auc | 545 | 0.001229 | 0.002703 | 0.517 |
| final_lockbox | 5 | C | ridge | contribution_of__pit_liquidity | spearman | 545 | 0.001756 | 0.003727 | 0.506 |
| final_lockbox | 5 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 545 | 0.003853 | 0.000000 | 0.125 |
| final_lockbox | 5 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 545 | 0.003853 | 0.000000 | 0.125 |
| final_lockbox | 5 | C | ridge | contribution_of__pit_liquidity | top10_precision | 545 | 0.003853 | 0.000000 | 0.125 |
| final_lockbox | 5 | C | ridge | contribution_of__risk_control | average_precision | 545 | 0.011047 | 0.007051 | 0.541 |
| final_lockbox | 5 | C | ridge | contribution_of__risk_control | log_loss | 545 | 0.001811 | 0.001562 | 0.561 |
| final_lockbox | 5 | C | ridge | contribution_of__risk_control | roc_auc | 545 | 0.020132 | 0.012012 | 0.552 |
| final_lockbox | 5 | C | ridge | contribution_of__risk_control | spearman | 545 | 0.028486 | 0.016511 | 0.550 |
| final_lockbox | 5 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 545 | 0.018899 | 0.000000 | 0.396 |
| final_lockbox | 5 | C | ridge | contribution_of__risk_control | top10_mean_target | 545 | 0.018899 | 0.000000 | 0.396 |
| final_lockbox | 5 | C | ridge | contribution_of__risk_control | top10_precision | 545 | 0.018899 | 0.000000 | 0.396 |
| final_lockbox | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 530 | -0.049986 | -0.040536 | 0.364 |
| final_lockbox | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 530 | -0.009291 | -0.006700 | 0.406 |
| final_lockbox | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 530 | -0.009291 | -0.006700 | 0.406 |
| final_lockbox | 20 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 530 | -0.025896 | -0.017838 | 0.419 |
| final_lockbox | 20 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 530 | -0.005783 | -0.005864 | 0.408 |
| final_lockbox | 20 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 530 | -0.005783 | -0.005864 | 0.408 |
| final_lockbox | 20 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 530 | 0.006685 | 0.006258 | 0.521 |
| final_lockbox | 20 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 530 | -0.000005 | 0.000062 | 0.506 |
| final_lockbox | 20 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 530 | -0.000005 | 0.000062 | 0.508 |
| final_lockbox | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 530 | -0.000959 | -0.000368 | 0.498 |
| final_lockbox | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 530 | -0.002136 | -0.000917 | 0.455 |
| final_lockbox | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 530 | -0.002136 | -0.000917 | 0.455 |
| final_lockbox | 20 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 530 | -0.008250 | 0.000924 | 0.502 |
| final_lockbox | 20 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 530 | -0.001776 | -0.000996 | 0.458 |
| final_lockbox | 20 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 530 | -0.001776 | -0.000996 | 0.460 |
| final_lockbox | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 530 | -0.080599 | -0.054264 | 0.298 |
| final_lockbox | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 530 | -0.014924 | -0.009969 | 0.308 |
| final_lockbox | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 530 | -0.014924 | -0.009969 | 0.308 |
| final_lockbox | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 530 | -0.102557 | -0.078265 | 0.285 |
| final_lockbox | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 530 | -0.019238 | -0.012323 | 0.238 |
| final_lockbox | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 530 | -0.019238 | -0.012323 | 0.242 |
| final_lockbox | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 530 | -0.079698 | -0.080386 | 0.243 |
| final_lockbox | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 530 | -0.014153 | -0.011497 | 0.257 |
| final_lockbox | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 530 | -0.014153 | -0.011497 | 0.257 |
| final_lockbox | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 530 | -0.077448 | -0.057999 | 0.289 |
| final_lockbox | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 530 | -0.012932 | -0.009124 | 0.323 |
| final_lockbox | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 530 | -0.012932 | -0.009124 | 0.323 |
| final_lockbox | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 530 | -0.110840 | -0.089435 | 0.230 |
| final_lockbox | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 530 | -0.018952 | -0.013136 | 0.257 |
| final_lockbox | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 530 | -0.018952 | -0.013136 | 0.258 |
| final_lockbox | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 530 | -0.126262 | -0.124418 | 0.200 |
| final_lockbox | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 530 | -0.022665 | -0.017021 | 0.238 |
| final_lockbox | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 530 | -0.022665 | -0.017021 | 0.238 |
| final_lockbox | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 530 | -0.002806 | -0.009472 | 0.464 |
| final_lockbox | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 530 | -0.001815 | -0.000690 | 0.479 |
| final_lockbox | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 530 | -0.001815 | -0.000690 | 0.479 |
| final_lockbox | 20 | A | ridge | contribution_of__cross_security | spearman | 530 | 0.003076 | 0.006519 | 0.540 |
| final_lockbox | 20 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 530 | -0.001110 | 0.000000 | 0.502 |
| final_lockbox | 20 | A | ridge | contribution_of__cross_security | top10_mean_target | 530 | -0.001110 | 0.000000 | 0.502 |
| final_lockbox | 20 | A | ridge | contribution_of__past_returns | spearman | 530 | 0.015454 | 0.015502 | 0.568 |
| final_lockbox | 20 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 530 | 0.002167 | 0.000291 | 0.526 |
| final_lockbox | 20 | A | ridge | contribution_of__past_returns | top10_mean_target | 530 | 0.002167 | 0.000291 | 0.532 |
| final_lockbox | 20 | A | ridge | contribution_of__pit_liquidity | spearman | 530 | 0.005343 | 0.006061 | 0.589 |
| final_lockbox | 20 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 530 | 0.001751 | 0.000000 | 0.496 |
| final_lockbox | 20 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 530 | 0.001751 | 0.000000 | 0.502 |
| final_lockbox | 20 | A | ridge | contribution_of__risk_control | spearman | 530 | 0.005376 | 0.003815 | 0.566 |
| final_lockbox | 20 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 530 | 0.001027 | 0.000000 | 0.328 |
| final_lockbox | 20 | A | ridge | contribution_of__risk_control | top10_mean_target | 530 | 0.001027 | 0.000000 | 0.334 |
| final_lockbox | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 530 | -0.023745 | -0.036825 | 0.398 |
| final_lockbox | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 530 | -0.010426 | -0.011102 | 0.462 |
| final_lockbox | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 530 | -0.010426 | -0.011102 | 0.462 |
| final_lockbox | 20 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 530 | -0.011743 | -0.024173 | 0.408 |
| final_lockbox | 20 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 530 | -0.010799 | -0.010000 | 0.411 |
| final_lockbox | 20 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 530 | -0.010799 | -0.010000 | 0.411 |
| final_lockbox | 20 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 530 | 0.017608 | 0.023838 | 0.575 |
| final_lockbox | 20 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 530 | 0.009773 | 0.008000 | 0.545 |
| final_lockbox | 20 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 530 | 0.009773 | 0.008000 | 0.545 |
| final_lockbox | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 530 | -0.006621 | -0.003058 | 0.491 |
| final_lockbox | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 530 | -0.000769 | 0.002000 | 0.508 |
| final_lockbox | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 530 | -0.000769 | 0.002000 | 0.508 |
| final_lockbox | 20 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 530 | -0.000216 | -0.000591 | 0.498 |
| final_lockbox | 20 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 530 | -0.001003 | 0.000000 | 0.455 |
| final_lockbox | 20 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 530 | -0.001003 | 0.000000 | 0.455 |
| final_lockbox | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 530 | -0.082889 | -0.071955 | 0.300 |
| final_lockbox | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 530 | -0.057793 | -0.046939 | 0.275 |
| final_lockbox | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 530 | -0.057793 | -0.046939 | 0.275 |
| final_lockbox | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 530 | -0.070520 | -0.052105 | 0.362 |
| final_lockbox | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 530 | -0.037567 | -0.028571 | 0.340 |
| final_lockbox | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 530 | -0.037567 | -0.028571 | 0.340 |
| final_lockbox | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 530 | -0.067350 | -0.062094 | 0.240 |
| final_lockbox | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 530 | -0.044207 | -0.042857 | 0.228 |
| final_lockbox | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 530 | -0.044207 | -0.042857 | 0.228 |
| final_lockbox | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 530 | -0.075626 | -0.059762 | 0.275 |
| final_lockbox | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 530 | -0.045610 | -0.040000 | 0.262 |
| final_lockbox | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 530 | -0.045610 | -0.040000 | 0.262 |
| final_lockbox | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 530 | -0.079892 | -0.064685 | 0.309 |
| final_lockbox | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 530 | -0.034382 | -0.026000 | 0.372 |
| final_lockbox | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 530 | -0.034382 | -0.026000 | 0.372 |
| final_lockbox | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 530 | -0.090385 | -0.080888 | 0.243 |
| final_lockbox | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 530 | -0.043584 | -0.044449 | 0.287 |
| final_lockbox | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 530 | -0.043584 | -0.044449 | 0.287 |
| final_lockbox | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 530 | 0.009672 | -0.003309 | 0.492 |
| final_lockbox | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 530 | 0.010626 | 0.014143 | 0.557 |
| final_lockbox | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 530 | 0.010626 | 0.014143 | 0.557 |
| final_lockbox | 20 | B | ridge | contribution_of__cross_security | spearman | 530 | 0.000544 | 0.002502 | 0.538 |
| final_lockbox | 20 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 530 | -0.000773 | 0.000000 | 0.438 |
| final_lockbox | 20 | B | ridge | contribution_of__cross_security | top10_mean_target | 530 | -0.000773 | 0.000000 | 0.438 |
| final_lockbox | 20 | B | ridge | contribution_of__past_returns | spearman | 530 | 0.015073 | 0.014556 | 0.589 |
| final_lockbox | 20 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 530 | 0.010392 | 0.006000 | 0.555 |
| final_lockbox | 20 | B | ridge | contribution_of__past_returns | top10_mean_target | 530 | 0.010392 | 0.006000 | 0.555 |
| final_lockbox | 20 | B | ridge | contribution_of__pit_liquidity | spearman | 530 | 0.005018 | 0.011337 | 0.562 |
| final_lockbox | 20 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 530 | 0.018875 | 0.017163 | 0.615 |
| final_lockbox | 20 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 530 | 0.018875 | 0.017163 | 0.615 |
| final_lockbox | 20 | B | ridge | contribution_of__risk_control | spearman | 530 | 0.010894 | 0.007923 | 0.562 |
| final_lockbox | 20 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 530 | 0.005336 | 0.000000 | 0.468 |
| final_lockbox | 20 | B | ridge | contribution_of__risk_control | top10_mean_target | 530 | 0.005336 | 0.000000 | 0.468 |
| final_lockbox | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 530 | -0.018033 | -0.015250 | 0.436 |
| final_lockbox | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 530 | -0.009465 | -0.017452 | 0.455 |
| final_lockbox | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 530 | -0.011410 | -0.023560 | 0.457 |
| final_lockbox | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 530 | 0.001321 | 0.000000 | 0.334 |
| final_lockbox | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 530 | 0.001321 | 0.000000 | 0.334 |
| final_lockbox | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 530 | 0.001321 | 0.000000 | 0.334 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 530 | -0.000262 | 0.002122 | 0.513 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 530 | 0.000089 | 0.000267 | 0.513 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 530 | -0.005331 | -0.005927 | 0.479 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 530 | -0.007364 | -0.008114 | 0.479 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 530 | 0.011132 | 0.000000 | 0.347 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 530 | 0.011132 | 0.000000 | 0.347 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 530 | 0.011132 | 0.000000 | 0.347 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 530 | 0.002279 | 0.002660 | 0.532 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 530 | 0.001955 | 0.001630 | 0.545 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 530 | 0.006092 | 0.003086 | 0.523 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 530 | 0.009389 | 0.004278 | 0.523 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 530 | 0.003962 | 0.000000 | 0.306 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 530 | 0.003962 | 0.000000 | 0.306 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 530 | 0.003962 | 0.000000 | 0.306 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 530 | -0.005529 | -0.002491 | 0.472 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 530 | -0.000753 | -0.000760 | 0.462 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 530 | -0.007352 | -0.008368 | 0.428 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 530 | -0.009559 | -0.010512 | 0.428 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 530 | -0.000943 | 0.000000 | 0.255 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 530 | -0.000943 | 0.000000 | 0.255 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 530 | -0.000943 | 0.000000 | 0.255 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 530 | -0.014343 | -0.012042 | 0.398 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 530 | -0.002510 | -0.001936 | 0.428 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 530 | -0.019961 | -0.017319 | 0.408 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 530 | -0.026364 | -0.022049 | 0.404 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 530 | -0.012264 | 0.000000 | 0.238 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 530 | -0.012264 | 0.000000 | 0.238 |
| final_lockbox | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 530 | -0.012264 | 0.000000 | 0.238 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 530 | -0.040252 | -0.030499 | 0.368 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 530 | -0.006171 | -0.004627 | 0.340 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 530 | -0.043804 | -0.027859 | 0.355 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 530 | -0.059907 | -0.037740 | 0.349 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 530 | -0.047547 | 0.000000 | 0.189 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 530 | -0.047547 | 0.000000 | 0.189 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 530 | -0.047547 | 0.000000 | 0.189 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 530 | -0.051548 | -0.039135 | 0.243 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 530 | -0.010108 | -0.009301 | 0.166 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 530 | -0.071537 | -0.068264 | 0.164 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 530 | -0.098146 | -0.094386 | 0.166 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 530 | -0.063396 | -0.100000 | 0.123 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 530 | -0.063396 | -0.100000 | 0.123 |
| final_lockbox | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 530 | -0.063396 | -0.100000 | 0.123 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 530 | -0.029895 | -0.022756 | 0.334 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 530 | -0.005225 | -0.004568 | 0.311 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 530 | -0.035838 | -0.030231 | 0.306 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 530 | -0.048411 | -0.041296 | 0.306 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 530 | -0.033962 | 0.000000 | 0.200 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 530 | -0.033962 | 0.000000 | 0.200 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 530 | -0.033962 | 0.000000 | 0.200 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 530 | -0.041623 | -0.035612 | 0.274 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 530 | -0.007365 | -0.006511 | 0.223 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 530 | -0.056698 | -0.045045 | 0.226 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 530 | -0.077274 | -0.060889 | 0.226 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 530 | -0.053962 | 0.000000 | 0.172 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 530 | -0.053962 | 0.000000 | 0.172 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 530 | -0.053962 | 0.000000 | 0.172 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 530 | -0.043371 | -0.041297 | 0.262 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 530 | -0.009937 | -0.008247 | 0.251 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 530 | -0.075086 | -0.067607 | 0.228 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 530 | -0.101846 | -0.091809 | 0.225 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 530 | -0.057925 | -0.100000 | 0.168 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 530 | -0.057925 | -0.100000 | 0.168 |
| final_lockbox | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 530 | -0.057925 | -0.100000 | 0.168 |
| final_lockbox | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 530 | -0.058024 | -0.049075 | 0.204 |
| final_lockbox | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 530 | -0.012695 | -0.010081 | 0.179 |
| final_lockbox | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 530 | -0.090791 | -0.075119 | 0.181 |
| final_lockbox | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 530 | -0.123738 | -0.102293 | 0.185 |
| final_lockbox | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 530 | -0.079623 | -0.100000 | 0.136 |
| final_lockbox | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 530 | -0.079623 | -0.100000 | 0.136 |
| final_lockbox | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 530 | -0.079623 | -0.100000 | 0.136 |
| final_lockbox | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 530 | -0.014702 | -0.000208 | 0.498 |
| final_lockbox | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 530 | 0.001602 | 0.003232 | 0.506 |
| final_lockbox | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 530 | 0.002463 | 0.004379 | 0.506 |
| final_lockbox | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 530 | -0.000943 | 0.000000 | 0.349 |
| final_lockbox | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 530 | -0.000943 | 0.000000 | 0.349 |
| final_lockbox | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 530 | -0.000943 | 0.000000 | 0.349 |
| final_lockbox | 20 | C | ridge | contribution_of__cross_security | average_precision | 530 | -0.001813 | 0.001185 | 0.538 |
| final_lockbox | 20 | C | ridge | contribution_of__cross_security | log_loss | 530 | 0.000312 | -0.000060 | 0.494 |
| final_lockbox | 20 | C | ridge | contribution_of__cross_security | roc_auc | 530 | 0.005978 | 0.003522 | 0.530 |
| final_lockbox | 20 | C | ridge | contribution_of__cross_security | spearman | 530 | 0.008151 | 0.004754 | 0.525 |
| final_lockbox | 20 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 530 | 0.004906 | 0.000000 | 0.198 |
| final_lockbox | 20 | C | ridge | contribution_of__cross_security | top10_mean_target | 530 | 0.004906 | 0.000000 | 0.198 |
| final_lockbox | 20 | C | ridge | contribution_of__cross_security | top10_precision | 530 | 0.004906 | 0.000000 | 0.198 |
| final_lockbox | 20 | C | ridge | contribution_of__past_returns | average_precision | 530 | 0.004165 | 0.004250 | 0.577 |
| final_lockbox | 20 | C | ridge | contribution_of__past_returns | log_loss | 530 | 0.001037 | 0.001112 | 0.608 |
| final_lockbox | 20 | C | ridge | contribution_of__past_returns | roc_auc | 530 | 0.007540 | 0.006579 | 0.560 |
| final_lockbox | 20 | C | ridge | contribution_of__past_returns | spearman | 530 | 0.010571 | 0.008640 | 0.557 |
| final_lockbox | 20 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 530 | -0.005849 | 0.000000 | 0.174 |
| final_lockbox | 20 | C | ridge | contribution_of__past_returns | top10_mean_target | 530 | -0.005849 | 0.000000 | 0.174 |
| final_lockbox | 20 | C | ridge | contribution_of__past_returns | top10_precision | 530 | -0.005849 | 0.000000 | 0.174 |
| final_lockbox | 20 | C | ridge | contribution_of__pit_liquidity | average_precision | 530 | 0.000682 | 0.000000 | 0.470 |
| final_lockbox | 20 | C | ridge | contribution_of__pit_liquidity | log_loss | 530 | 0.000055 | 0.000049 | 0.574 |
| final_lockbox | 20 | C | ridge | contribution_of__pit_liquidity | roc_auc | 530 | 0.000609 | 0.000000 | 0.423 |
| final_lockbox | 20 | C | ridge | contribution_of__pit_liquidity | spearman | 530 | 0.000844 | 0.000000 | 0.402 |
| final_lockbox | 20 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 530 | 0.001132 | 0.000000 | 0.026 |
| final_lockbox | 20 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 530 | 0.001132 | 0.000000 | 0.026 |
| final_lockbox | 20 | C | ridge | contribution_of__pit_liquidity | top10_precision | 530 | 0.001132 | 0.000000 | 0.026 |
| final_lockbox | 20 | C | ridge | contribution_of__risk_control | average_precision | 530 | -0.001027 | -0.005657 | 0.474 |
| final_lockbox | 20 | C | ridge | contribution_of__risk_control | log_loss | 530 | 0.000737 | 0.000611 | 0.545 |
| final_lockbox | 20 | C | ridge | contribution_of__risk_control | roc_auc | 530 | 0.005424 | 0.003089 | 0.509 |
| final_lockbox | 20 | C | ridge | contribution_of__risk_control | spearman | 530 | 0.008047 | 0.004282 | 0.504 |
| final_lockbox | 20 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 530 | 0.002830 | 0.000000 | 0.326 |
| final_lockbox | 20 | C | ridge | contribution_of__risk_control | top10_mean_target | 530 | 0.002830 | 0.000000 | 0.326 |
| final_lockbox | 20 | C | ridge | contribution_of__risk_control | top10_precision | 530 | 0.002830 | 0.000000 | 0.326 |
| final_lockbox | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 490 | -0.047965 | -0.070245 | 0.361 |
| final_lockbox | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 490 | 0.001421 | -0.002226 | 0.484 |
| final_lockbox | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 490 | 0.001421 | -0.002226 | 0.484 |
| final_lockbox | 60 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 490 | 0.021074 | 0.013917 | 0.563 |
| final_lockbox | 60 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 490 | -0.002509 | -0.002413 | 0.478 |
| final_lockbox | 60 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 490 | -0.002509 | -0.002413 | 0.478 |
| final_lockbox | 60 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 490 | -0.000202 | 0.001372 | 0.508 |
| final_lockbox | 60 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 490 | 0.000753 | -0.000932 | 0.482 |
| final_lockbox | 60 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 490 | 0.000753 | -0.000932 | 0.484 |
| final_lockbox | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 490 | 0.012555 | 0.007681 | 0.539 |
| final_lockbox | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 490 | -0.000615 | -0.002214 | 0.473 |
| final_lockbox | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 490 | -0.000615 | -0.002214 | 0.473 |
| final_lockbox | 60 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 490 | 0.004628 | 0.002781 | 0.506 |
| final_lockbox | 60 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 490 | -0.002075 | 0.000000 | 0.467 |
| final_lockbox | 60 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 490 | -0.002075 | 0.000000 | 0.467 |
| final_lockbox | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 490 | -0.063314 | -0.050339 | 0.320 |
| final_lockbox | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 490 | -0.025077 | -0.017959 | 0.347 |
| final_lockbox | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 490 | -0.025077 | -0.017959 | 0.347 |
| final_lockbox | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 490 | -0.058673 | -0.050705 | 0.327 |
| final_lockbox | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 490 | -0.020176 | -0.016414 | 0.294 |
| final_lockbox | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 490 | -0.020176 | -0.016414 | 0.294 |
| final_lockbox | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 490 | -0.058832 | -0.056208 | 0.286 |
| final_lockbox | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 490 | -0.016875 | -0.012221 | 0.322 |
| final_lockbox | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 490 | -0.016875 | -0.012221 | 0.322 |
| final_lockbox | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 490 | -0.076111 | -0.064632 | 0.273 |
| final_lockbox | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 490 | -0.023497 | -0.018102 | 0.261 |
| final_lockbox | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 490 | -0.023497 | -0.018102 | 0.261 |
| final_lockbox | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 490 | -0.075499 | -0.060775 | 0.257 |
| final_lockbox | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 490 | -0.023510 | -0.016621 | 0.263 |
| final_lockbox | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 490 | -0.023510 | -0.016621 | 0.263 |
| final_lockbox | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 490 | -0.098929 | -0.083932 | 0.269 |
| final_lockbox | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 490 | -0.021677 | -0.016655 | 0.288 |
| final_lockbox | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 490 | -0.021677 | -0.016655 | 0.288 |
| final_lockbox | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 490 | -0.007481 | -0.012439 | 0.449 |
| final_lockbox | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 490 | 0.009808 | 0.002525 | 0.535 |
| final_lockbox | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 490 | 0.009808 | 0.002525 | 0.535 |
| final_lockbox | 60 | A | ridge | contribution_of__cross_security | spearman | 490 | 0.004399 | -0.009138 | 0.439 |
| final_lockbox | 60 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 490 | -0.003743 | -0.000950 | 0.443 |
| final_lockbox | 60 | A | ridge | contribution_of__cross_security | top10_mean_target | 490 | -0.003743 | -0.000950 | 0.445 |
| final_lockbox | 60 | A | ridge | contribution_of__past_returns | spearman | 490 | 0.018209 | 0.017690 | 0.643 |
| final_lockbox | 60 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 490 | 0.000295 | 0.000000 | 0.457 |
| final_lockbox | 60 | A | ridge | contribution_of__past_returns | top10_mean_target | 490 | 0.000295 | 0.000000 | 0.463 |
| final_lockbox | 60 | A | ridge | contribution_of__pit_liquidity | spearman | 490 | 0.005962 | 0.007288 | 0.553 |
| final_lockbox | 60 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 490 | 0.001091 | 0.002054 | 0.549 |
| final_lockbox | 60 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 490 | 0.001091 | 0.002054 | 0.553 |
| final_lockbox | 60 | A | ridge | contribution_of__risk_control | spearman | 490 | 0.010213 | 0.009374 | 0.614 |
| final_lockbox | 60 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 490 | 0.003218 | 0.000000 | 0.437 |
| final_lockbox | 60 | A | ridge | contribution_of__risk_control | top10_mean_target | 490 | 0.003218 | 0.000000 | 0.449 |
| final_lockbox | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 490 | -0.057543 | -0.066420 | 0.347 |
| final_lockbox | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 490 | -0.005457 | -0.007143 | 0.461 |
| final_lockbox | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 490 | -0.005457 | -0.007143 | 0.461 |
| final_lockbox | 60 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 490 | -0.014105 | -0.008300 | 0.473 |
| final_lockbox | 60 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 490 | -0.006928 | -0.008163 | 0.455 |
| final_lockbox | 60 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 490 | -0.006928 | -0.008163 | 0.455 |
| final_lockbox | 60 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 490 | 0.003213 | 0.006695 | 0.522 |
| final_lockbox | 60 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 490 | -0.001135 | 0.003042 | 0.527 |
| final_lockbox | 60 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 490 | -0.001135 | 0.003042 | 0.527 |
| final_lockbox | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 490 | 0.007661 | 0.013311 | 0.533 |
| final_lockbox | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 490 | -0.012651 | -0.012245 | 0.433 |
| final_lockbox | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 490 | -0.012651 | -0.012245 | 0.433 |
| final_lockbox | 60 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 490 | -0.009507 | -0.014500 | 0.422 |
| final_lockbox | 60 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 490 | -0.001982 | 0.000000 | 0.445 |
| final_lockbox | 60 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 490 | -0.001982 | 0.000000 | 0.445 |
| final_lockbox | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 490 | -0.060896 | -0.052549 | 0.333 |
| final_lockbox | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 490 | -0.044864 | -0.039388 | 0.329 |
| final_lockbox | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 490 | -0.044864 | -0.039388 | 0.329 |
| final_lockbox | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 490 | -0.056379 | -0.044665 | 0.337 |
| final_lockbox | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 490 | -0.028277 | -0.018367 | 0.382 |
| final_lockbox | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 490 | -0.028277 | -0.018367 | 0.382 |
| final_lockbox | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 490 | -0.071317 | -0.067288 | 0.253 |
| final_lockbox | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 490 | -0.033711 | -0.033667 | 0.310 |
| final_lockbox | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 490 | -0.033711 | -0.033667 | 0.310 |
| final_lockbox | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 490 | -0.067546 | -0.067661 | 0.253 |
| final_lockbox | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 490 | -0.048807 | -0.048980 | 0.257 |
| final_lockbox | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 490 | -0.048807 | -0.048980 | 0.257 |
| final_lockbox | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 490 | -0.062676 | -0.048943 | 0.322 |
| final_lockbox | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 490 | -0.034486 | -0.026531 | 0.320 |
| final_lockbox | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 490 | -0.034486 | -0.026531 | 0.320 |
| final_lockbox | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 490 | -0.086644 | -0.077507 | 0.257 |
| final_lockbox | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 490 | -0.029492 | -0.026531 | 0.349 |
| final_lockbox | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 490 | -0.029492 | -0.026531 | 0.349 |
| final_lockbox | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 490 | -0.000993 | -0.006682 | 0.476 |
| final_lockbox | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 490 | 0.022244 | 0.019184 | 0.588 |
| final_lockbox | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 490 | 0.022244 | 0.019184 | 0.588 |
| final_lockbox | 60 | B | ridge | contribution_of__cross_security | spearman | 490 | 0.008472 | -0.004836 | 0.473 |
| final_lockbox | 60 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 490 | -0.000503 | 0.000000 | 0.473 |
| final_lockbox | 60 | B | ridge | contribution_of__cross_security | top10_mean_target | 490 | -0.000503 | 0.000000 | 0.473 |
| final_lockbox | 60 | B | ridge | contribution_of__past_returns | spearman | 490 | 0.016855 | 0.015066 | 0.643 |
| final_lockbox | 60 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 490 | 0.005562 | 0.000000 | 0.488 |
| final_lockbox | 60 | B | ridge | contribution_of__past_returns | top10_mean_target | 490 | 0.005562 | 0.000000 | 0.488 |
| final_lockbox | 60 | B | ridge | contribution_of__pit_liquidity | spearman | 490 | 0.007915 | 0.005391 | 0.514 |
| final_lockbox | 60 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 490 | 0.005101 | 0.001020 | 0.502 |
| final_lockbox | 60 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 490 | 0.005101 | 0.001020 | 0.502 |
| final_lockbox | 60 | B | ridge | contribution_of__risk_control | spearman | 490 | 0.014298 | 0.015456 | 0.657 |
| final_lockbox | 60 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 490 | 0.008507 | 0.000000 | 0.518 |
| final_lockbox | 60 | B | ridge | contribution_of__risk_control | top10_mean_target | 490 | 0.008507 | 0.000000 | 0.518 |
| final_lockbox | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 490 | -0.037421 | -0.023843 | 0.386 |
| final_lockbox | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 490 | -0.045947 | -0.042257 | 0.396 |
| final_lockbox | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 490 | -0.061586 | -0.056975 | 0.394 |
| final_lockbox | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 490 | -0.020816 | 0.000000 | 0.298 |
| final_lockbox | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 490 | -0.020816 | 0.000000 | 0.298 |
| final_lockbox | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 490 | -0.020816 | 0.000000 | 0.298 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 490 | -0.006831 | -0.007569 | 0.431 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 490 | -0.000948 | -0.001223 | 0.463 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 490 | -0.006140 | -0.006117 | 0.469 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 490 | -0.007408 | -0.008598 | 0.463 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 490 | -0.013673 | 0.000000 | 0.253 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 490 | -0.013673 | 0.000000 | 0.253 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 490 | -0.013673 | 0.000000 | 0.253 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 490 | -0.017909 | -0.006314 | 0.441 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 490 | 0.000170 | 0.000206 | 0.506 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 490 | -0.003025 | -0.005798 | 0.445 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 490 | -0.005052 | -0.008244 | 0.441 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 490 | -0.013673 | 0.000000 | 0.214 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 490 | -0.013673 | 0.000000 | 0.214 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 490 | -0.013673 | 0.000000 | 0.214 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 490 | -0.014995 | 0.002130 | 0.506 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 490 | -0.002354 | -0.000165 | 0.494 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 490 | -0.007885 | 0.000000 | 0.498 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 490 | -0.010684 | 0.000000 | 0.498 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 490 | -0.017143 | 0.000000 | 0.310 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 490 | -0.017143 | 0.000000 | 0.310 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 490 | -0.017143 | 0.000000 | 0.310 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 490 | 0.002442 | 0.003923 | 0.555 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 490 | 0.000407 | 0.002800 | 0.600 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 490 | -0.000385 | 0.011564 | 0.559 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 490 | 0.000248 | 0.016058 | 0.553 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 490 | -0.003061 | 0.000000 | 0.267 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 490 | -0.003061 | 0.000000 | 0.267 |
| final_lockbox | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 490 | -0.003061 | 0.000000 | 0.267 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 490 | -0.033855 | -0.033950 | 0.312 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 490 | -0.015840 | -0.014397 | 0.206 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 490 | -0.056105 | -0.053061 | 0.257 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 490 | -0.076007 | -0.070196 | 0.257 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 490 | -0.057143 | -0.100000 | 0.135 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 490 | -0.057143 | -0.100000 | 0.135 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 490 | -0.057143 | -0.100000 | 0.135 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 490 | -0.047159 | -0.037347 | 0.218 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 490 | -0.014232 | -0.014101 | 0.149 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 490 | -0.070416 | -0.070105 | 0.180 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 490 | -0.095848 | -0.096740 | 0.180 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 490 | -0.064694 | -0.100000 | 0.090 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 490 | -0.064694 | -0.100000 | 0.090 |
| final_lockbox | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 490 | -0.064694 | -0.100000 | 0.090 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 490 | -0.022075 | -0.020650 | 0.327 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 490 | -0.005767 | -0.005992 | 0.300 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 490 | -0.032859 | -0.030635 | 0.302 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 490 | -0.044492 | -0.042634 | 0.300 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 490 | -0.033878 | 0.000000 | 0.157 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 490 | -0.033878 | 0.000000 | 0.157 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 490 | -0.033878 | 0.000000 | 0.157 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 490 | -0.044142 | -0.035012 | 0.247 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 490 | -0.015204 | -0.014022 | 0.143 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 490 | -0.072811 | -0.062679 | 0.182 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 490 | -0.100140 | -0.085858 | 0.180 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 490 | -0.074694 | -0.100000 | 0.122 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 490 | -0.074694 | -0.100000 | 0.122 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 490 | -0.074694 | -0.100000 | 0.122 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 490 | -0.052637 | -0.047324 | 0.229 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 490 | -0.014206 | -0.011842 | 0.178 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 490 | -0.087277 | -0.077246 | 0.190 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 490 | -0.119991 | -0.103776 | 0.188 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 490 | -0.068776 | -0.100000 | 0.118 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 490 | -0.068776 | -0.100000 | 0.118 |
| final_lockbox | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 490 | -0.068776 | -0.100000 | 0.118 |
| final_lockbox | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 490 | -0.011473 | -0.022425 | 0.369 |
| final_lockbox | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 490 | -0.014210 | -0.010685 | 0.241 |
| final_lockbox | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 490 | -0.060352 | -0.049014 | 0.308 |
| final_lockbox | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 490 | -0.082096 | -0.067385 | 0.310 |
| final_lockbox | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 490 | -0.040000 | 0.000000 | 0.202 |
| final_lockbox | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 490 | -0.040000 | 0.000000 | 0.202 |
| final_lockbox | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 490 | -0.040000 | 0.000000 | 0.202 |
| final_lockbox | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 490 | -0.007034 | -0.002560 | 0.482 |
| final_lockbox | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 490 | -0.009677 | 0.009050 | 0.518 |
| final_lockbox | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 490 | -0.012320 | 0.012608 | 0.518 |
| final_lockbox | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 490 | 0.002245 | 0.000000 | 0.359 |
| final_lockbox | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 490 | 0.002245 | 0.000000 | 0.359 |
| final_lockbox | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 490 | 0.002245 | 0.000000 | 0.359 |
| final_lockbox | 60 | C | ridge | contribution_of__cross_security | average_precision | 490 | 0.003119 | 0.003056 | 0.533 |
| final_lockbox | 60 | C | ridge | contribution_of__cross_security | log_loss | 490 | 0.000697 | -0.000010 | 0.498 |
| final_lockbox | 60 | C | ridge | contribution_of__cross_security | roc_auc | 490 | 0.010167 | 0.006762 | 0.533 |
| final_lockbox | 60 | C | ridge | contribution_of__cross_security | spearman | 490 | 0.014335 | 0.009077 | 0.531 |
| final_lockbox | 60 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 490 | 0.015102 | 0.000000 | 0.273 |
| final_lockbox | 60 | C | ridge | contribution_of__cross_security | top10_mean_target | 490 | 0.015102 | 0.000000 | 0.273 |
| final_lockbox | 60 | C | ridge | contribution_of__cross_security | top10_precision | 490 | 0.015102 | 0.000000 | 0.273 |
| final_lockbox | 60 | C | ridge | contribution_of__past_returns | average_precision | 490 | 0.006467 | 0.004712 | 0.604 |
| final_lockbox | 60 | C | ridge | contribution_of__past_returns | log_loss | 490 | 0.001032 | 0.001032 | 0.610 |
| final_lockbox | 60 | C | ridge | contribution_of__past_returns | roc_auc | 490 | 0.007212 | 0.008368 | 0.580 |
| final_lockbox | 60 | C | ridge | contribution_of__past_returns | spearman | 490 | 0.009805 | 0.011433 | 0.571 |
| final_lockbox | 60 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 490 | -0.004286 | 0.000000 | 0.141 |
| final_lockbox | 60 | C | ridge | contribution_of__past_returns | top10_mean_target | 490 | -0.004286 | 0.000000 | 0.141 |
| final_lockbox | 60 | C | ridge | contribution_of__past_returns | top10_precision | 490 | -0.004286 | 0.000000 | 0.141 |
| final_lockbox | 60 | C | ridge | contribution_of__pit_liquidity | average_precision | 490 | -0.000266 | 0.000000 | 0.324 |
| final_lockbox | 60 | C | ridge | contribution_of__pit_liquidity | log_loss | 490 | -0.000001 | 0.000015 | 0.535 |
| final_lockbox | 60 | C | ridge | contribution_of__pit_liquidity | roc_auc | 490 | -0.000071 | 0.000000 | 0.280 |
| final_lockbox | 60 | C | ridge | contribution_of__pit_liquidity | spearman | 490 | -0.000097 | 0.000000 | 0.271 |
| final_lockbox | 60 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 490 | 0.000204 | 0.000000 | 0.006 |
| final_lockbox | 60 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 490 | 0.000204 | 0.000000 | 0.006 |
| final_lockbox | 60 | C | ridge | contribution_of__pit_liquidity | top10_precision | 490 | 0.000204 | 0.000000 | 0.006 |
| final_lockbox | 60 | C | ridge | contribution_of__risk_control | average_precision | 490 | -0.007959 | -0.001494 | 0.478 |
| final_lockbox | 60 | C | ridge | contribution_of__risk_control | log_loss | 490 | -0.000077 | 0.001585 | 0.551 |
| final_lockbox | 60 | C | ridge | contribution_of__risk_control | roc_auc | 490 | -0.004713 | 0.006745 | 0.551 |
| final_lockbox | 60 | C | ridge | contribution_of__risk_control | spearman | 490 | -0.005608 | 0.009197 | 0.547 |
| final_lockbox | 60 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 490 | -0.012653 | 0.000000 | 0.235 |
| final_lockbox | 60 | C | ridge | contribution_of__risk_control | top10_mean_target | 490 | -0.012653 | 0.000000 | 0.235 |
| final_lockbox | 60 | C | ridge | contribution_of__risk_control | top10_precision | 490 | -0.012653 | 0.000000 | 0.235 |
| wf1 | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.008347 | -0.004452 | 0.490 |
| wf1 | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.000245 | -0.000813 | 0.477 |
| wf1 | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.000245 | -0.000813 | 0.477 |
| wf1 | 5 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 549 | 0.009861 | 0.005010 | 0.514 |
| wf1 | 5 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 549 | -0.000349 | -0.000100 | 0.486 |
| wf1 | 5 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 549 | -0.000349 | -0.000100 | 0.486 |
| wf1 | 5 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 549 | -0.001256 | 0.002595 | 0.512 |
| wf1 | 5 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 549 | -0.000357 | 0.000077 | 0.501 |
| wf1 | 5 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 549 | -0.000357 | 0.000077 | 0.501 |
| wf1 | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 549 | 0.002567 | 0.019918 | 0.545 |
| wf1 | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | -0.000387 | 0.000001 | 0.501 |
| wf1 | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 549 | -0.000387 | 0.000001 | 0.501 |
| wf1 | 5 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 549 | 0.004144 | 0.005824 | 0.537 |
| wf1 | 5 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 549 | -0.000571 | -0.000272 | 0.459 |
| wf1 | 5 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 549 | -0.000571 | -0.000272 | 0.459 |
| wf1 | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 549 | -0.073870 | -0.066806 | 0.286 |
| wf1 | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.006734 | -0.005023 | 0.301 |
| wf1 | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 549 | -0.006734 | -0.005023 | 0.301 |
| wf1 | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 549 | -0.076793 | -0.065454 | 0.302 |
| wf1 | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 549 | -0.006255 | -0.004853 | 0.308 |
| wf1 | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 549 | -0.006255 | -0.004853 | 0.308 |
| wf1 | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 549 | -0.076994 | -0.072061 | 0.288 |
| wf1 | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 549 | -0.006624 | -0.005098 | 0.295 |
| wf1 | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 549 | -0.006624 | -0.005098 | 0.295 |
| wf1 | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 549 | -0.069497 | -0.066720 | 0.321 |
| wf1 | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.005709 | -0.004374 | 0.319 |
| wf1 | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 549 | -0.005709 | -0.004374 | 0.319 |
| wf1 | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 549 | -0.090773 | -0.079096 | 0.260 |
| wf1 | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 549 | -0.007866 | -0.006751 | 0.262 |
| wf1 | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 549 | -0.007866 | -0.006751 | 0.262 |
| wf1 | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 549 | -0.088462 | -0.085842 | 0.308 |
| wf1 | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.005858 | -0.005506 | 0.313 |
| wf1 | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 549 | -0.005858 | -0.005506 | 0.313 |
| wf1 | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.012207 | -0.007959 | 0.474 |
| wf1 | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | -0.000544 | -0.000377 | 0.490 |
| wf1 | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | -0.000544 | -0.000377 | 0.490 |
| wf1 | 5 | A | ridge | contribution_of__cross_security | spearman | 549 | -0.008873 | -0.005180 | 0.454 |
| wf1 | 5 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 549 | -0.000608 | -0.000000 | 0.452 |
| wf1 | 5 | A | ridge | contribution_of__cross_security | top10_mean_target | 549 | -0.000608 | -0.000000 | 0.455 |
| wf1 | 5 | A | ridge | contribution_of__past_returns | spearman | 549 | -0.020521 | -0.010994 | 0.464 |
| wf1 | 5 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 549 | -0.001745 | -0.001906 | 0.443 |
| wf1 | 5 | A | ridge | contribution_of__past_returns | top10_mean_target | 549 | -0.001745 | -0.001906 | 0.443 |
| wf1 | 5 | A | ridge | contribution_of__pit_liquidity | spearman | 549 | -0.000745 | -0.000370 | 0.495 |
| wf1 | 5 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | -0.000472 | 0.000000 | 0.350 |
| wf1 | 5 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 549 | -0.000472 | 0.000000 | 0.355 |
| wf1 | 5 | A | ridge | contribution_of__risk_control | spearman | 549 | 0.000195 | 0.000463 | 0.508 |
| wf1 | 5 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 549 | -0.000549 | 0.000000 | 0.390 |
| wf1 | 5 | A | ridge | contribution_of__risk_control | top10_mean_target | 549 | -0.000549 | 0.000000 | 0.392 |
| wf1 | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.011976 | -0.022433 | 0.455 |
| wf1 | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.000312 | 0.000000 | 0.497 |
| wf1 | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.000312 | 0.000000 | 0.497 |
| wf1 | 5 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 549 | 0.004527 | 0.009136 | 0.517 |
| wf1 | 5 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 549 | -0.002241 | -0.000000 | 0.492 |
| wf1 | 5 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 549 | -0.002241 | -0.000000 | 0.492 |
| wf1 | 5 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 549 | 0.015699 | 0.007707 | 0.537 |
| wf1 | 5 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 549 | 0.000948 | 0.000000 | 0.497 |
| wf1 | 5 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 549 | 0.000948 | 0.000000 | 0.497 |
| wf1 | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 549 | -0.003720 | -0.007599 | 0.477 |
| wf1 | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | -0.002165 | -0.005000 | 0.486 |
| wf1 | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 549 | -0.002165 | -0.005000 | 0.486 |
| wf1 | 5 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 549 | 0.001370 | 0.001666 | 0.510 |
| wf1 | 5 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 549 | -0.002077 | 0.000000 | 0.475 |
| wf1 | 5 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 549 | -0.002077 | 0.000000 | 0.475 |
| wf1 | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 549 | -0.083261 | -0.080875 | 0.291 |
| wf1 | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.043003 | -0.041667 | 0.330 |
| wf1 | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 549 | -0.043003 | -0.041667 | 0.330 |
| wf1 | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 549 | -0.088740 | -0.068076 | 0.293 |
| wf1 | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 549 | -0.043816 | -0.042000 | 0.286 |
| wf1 | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 549 | -0.043816 | -0.042000 | 0.286 |
| wf1 | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 549 | -0.062380 | -0.062961 | 0.301 |
| wf1 | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 549 | -0.031538 | -0.028571 | 0.359 |
| wf1 | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 549 | -0.031538 | -0.028571 | 0.359 |
| wf1 | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 549 | -0.082753 | -0.081653 | 0.291 |
| wf1 | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.047365 | -0.042857 | 0.315 |
| wf1 | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 549 | -0.047365 | -0.042857 | 0.315 |
| wf1 | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 549 | -0.084927 | -0.054168 | 0.313 |
| wf1 | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 549 | -0.044602 | -0.029000 | 0.335 |
| wf1 | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 549 | -0.044602 | -0.029000 | 0.335 |
| wf1 | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 549 | -0.092186 | -0.093864 | 0.250 |
| wf1 | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.044631 | -0.043750 | 0.311 |
| wf1 | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 549 | -0.044631 | -0.043750 | 0.311 |
| wf1 | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.004557 | -0.004070 | 0.490 |
| wf1 | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.000520 | -0.008163 | 0.468 |
| wf1 | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.000520 | -0.008163 | 0.468 |
| wf1 | 5 | B | ridge | contribution_of__cross_security | spearman | 549 | -0.006977 | -0.003946 | 0.464 |
| wf1 | 5 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 549 | 0.003052 | 0.000000 | 0.506 |
| wf1 | 5 | B | ridge | contribution_of__cross_security | top10_mean_target | 549 | 0.003052 | 0.000000 | 0.506 |
| wf1 | 5 | B | ridge | contribution_of__past_returns | spearman | 549 | -0.008853 | -0.006244 | 0.472 |
| wf1 | 5 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 549 | -0.006746 | -0.002041 | 0.474 |
| wf1 | 5 | B | ridge | contribution_of__past_returns | top10_mean_target | 549 | -0.006746 | -0.002041 | 0.474 |
| wf1 | 5 | B | ridge | contribution_of__pit_liquidity | spearman | 549 | -0.004201 | -0.002837 | 0.479 |
| wf1 | 5 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | 0.000846 | 0.000000 | 0.485 |
| wf1 | 5 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 549 | 0.000846 | 0.000000 | 0.485 |
| wf1 | 5 | B | ridge | contribution_of__risk_control | spearman | 549 | -0.000158 | 0.000000 | 0.497 |
| wf1 | 5 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 549 | -0.000794 | 0.000000 | 0.073 |
| wf1 | 5 | B | ridge | contribution_of__risk_control | top10_mean_target | 549 | -0.000794 | 0.000000 | 0.073 |
| wf1 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 549 | 0.002435 | 0.004034 | 0.514 |
| wf1 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 549 | 0.012735 | 0.008824 | 0.526 |
| wf1 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 549 | 0.017251 | 0.012812 | 0.525 |
| wf1 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.001275 | 0.000000 | 0.390 |
| wf1 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.001275 | 0.000000 | 0.390 |
| wf1 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 549 | 0.001275 | 0.000000 | 0.390 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 549 | -0.002478 | 0.002600 | 0.508 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 549 | -0.001144 | -0.000233 | 0.494 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 549 | -0.010225 | -0.009009 | 0.448 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 549 | -0.014586 | -0.012383 | 0.446 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 549 | -0.003825 | 0.000000 | 0.313 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 549 | -0.003825 | 0.000000 | 0.313 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 549 | -0.003825 | 0.000000 | 0.313 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 549 | 0.002533 | 0.004326 | 0.526 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 549 | -0.000256 | -0.000640 | 0.486 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 549 | -0.000103 | 0.000000 | 0.492 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 549 | -0.000328 | 0.000000 | 0.490 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 549 | 0.001093 | 0.000000 | 0.317 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 549 | 0.001093 | 0.000000 | 0.317 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 549 | 0.001093 | 0.000000 | 0.317 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 549 | -0.004360 | -0.002407 | 0.468 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 549 | -0.001042 | -0.001198 | 0.443 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 549 | -0.007924 | -0.010256 | 0.428 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 549 | -0.011347 | -0.014322 | 0.426 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | -0.006557 | 0.000000 | 0.282 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 549 | -0.006557 | 0.000000 | 0.282 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 549 | -0.006557 | 0.000000 | 0.282 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 549 | 0.006224 | 0.004603 | 0.545 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 549 | 0.000249 | 0.000277 | 0.510 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 549 | 0.002958 | 0.005556 | 0.534 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 549 | 0.004174 | 0.007940 | 0.534 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 549 | 0.004007 | 0.000000 | 0.328 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 549 | 0.004007 | 0.000000 | 0.328 |
| wf1 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 549 | 0.004007 | 0.000000 | 0.328 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 549 | -0.031241 | -0.030802 | 0.317 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 549 | -0.006707 | -0.005838 | 0.290 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 549 | -0.042626 | -0.039039 | 0.306 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 549 | -0.060024 | -0.053661 | 0.304 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.044262 | 0.000000 | 0.206 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 549 | -0.044262 | 0.000000 | 0.206 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 549 | -0.044262 | 0.000000 | 0.206 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 549 | -0.043446 | -0.038325 | 0.310 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 549 | -0.006600 | -0.007029 | 0.310 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 549 | -0.047428 | -0.043243 | 0.299 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 549 | -0.066418 | -0.059910 | 0.299 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 549 | -0.056466 | -0.100000 | 0.193 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 549 | -0.056466 | -0.100000 | 0.193 |
| wf1 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 549 | -0.056466 | -0.100000 | 0.193 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 549 | -0.042930 | -0.039601 | 0.255 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 549 | -0.006278 | -0.006418 | 0.259 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 549 | -0.046159 | -0.044444 | 0.255 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 549 | -0.064700 | -0.062123 | 0.255 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 549 | -0.054463 | -0.100000 | 0.138 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 549 | -0.054463 | -0.100000 | 0.138 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 549 | -0.054463 | -0.100000 | 0.138 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 549 | -0.030822 | -0.034584 | 0.308 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 549 | -0.004542 | -0.005162 | 0.313 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 549 | -0.034927 | -0.032051 | 0.319 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 549 | -0.049278 | -0.044359 | 0.317 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.050455 | -0.100000 | 0.199 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 549 | -0.050455 | -0.100000 | 0.199 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 549 | -0.050455 | -0.100000 | 0.199 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 549 | -0.037329 | -0.034635 | 0.328 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 549 | -0.004635 | -0.005062 | 0.341 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 549 | -0.038460 | -0.036111 | 0.328 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 549 | -0.053614 | -0.051463 | 0.328 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 549 | -0.047359 | 0.000000 | 0.209 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 549 | -0.047359 | 0.000000 | 0.209 |
| wf1 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 549 | -0.047359 | 0.000000 | 0.209 |
| wf1 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 549 | -0.040343 | -0.039458 | 0.290 |
| wf1 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 549 | -0.005525 | -0.006030 | 0.270 |
| wf1 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 549 | -0.045063 | -0.044444 | 0.273 |
| wf1 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 549 | -0.062728 | -0.062119 | 0.277 |
| wf1 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.057195 | -0.100000 | 0.182 |
| wf1 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 549 | -0.057195 | -0.100000 | 0.182 |
| wf1 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 549 | -0.057195 | -0.100000 | 0.182 |
| wf1 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 549 | 0.018001 | 0.008813 | 0.548 |
| wf1 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 549 | 0.033762 | 0.027273 | 0.577 |
| wf1 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 549 | 0.047185 | 0.038437 | 0.574 |
| wf1 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.014026 | 0.000000 | 0.399 |
| wf1 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.014026 | 0.000000 | 0.399 |
| wf1 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 549 | 0.014026 | 0.000000 | 0.399 |
| wf1 | 5 | C | ridge | contribution_of__cross_security | average_precision | 549 | -0.001052 | -0.000364 | 0.499 |
| wf1 | 5 | C | ridge | contribution_of__cross_security | log_loss | 549 | -0.000245 | -0.000553 | 0.464 |
| wf1 | 5 | C | ridge | contribution_of__cross_security | roc_auc | 549 | -0.002498 | -0.002924 | 0.479 |
| wf1 | 5 | C | ridge | contribution_of__cross_security | spearman | 549 | -0.003718 | -0.003986 | 0.475 |
| wf1 | 5 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 549 | -0.000364 | 0.000000 | 0.279 |
| wf1 | 5 | C | ridge | contribution_of__cross_security | top10_mean_target | 549 | -0.000364 | 0.000000 | 0.279 |
| wf1 | 5 | C | ridge | contribution_of__cross_security | top10_precision | 549 | -0.000364 | 0.000000 | 0.279 |
| wf1 | 5 | C | ridge | contribution_of__past_returns | average_precision | 549 | 0.003040 | 0.000121 | 0.501 |
| wf1 | 5 | C | ridge | contribution_of__past_returns | log_loss | 549 | -0.000424 | -0.000630 | 0.448 |
| wf1 | 5 | C | ridge | contribution_of__past_returns | roc_auc | 549 | -0.002862 | -0.002924 | 0.461 |
| wf1 | 5 | C | ridge | contribution_of__past_returns | spearman | 549 | -0.004074 | -0.003986 | 0.452 |
| wf1 | 5 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 549 | -0.008925 | 0.000000 | 0.211 |
| wf1 | 5 | C | ridge | contribution_of__past_returns | top10_mean_target | 549 | -0.008925 | 0.000000 | 0.211 |
| wf1 | 5 | C | ridge | contribution_of__past_returns | top10_precision | 549 | -0.008925 | 0.000000 | 0.211 |
| wf1 | 5 | C | ridge | contribution_of__pit_liquidity | average_precision | 549 | -0.000310 | 0.000000 | 0.499 |
| wf1 | 5 | C | ridge | contribution_of__pit_liquidity | log_loss | 549 | -0.000010 | -0.000056 | 0.464 |
| wf1 | 5 | C | ridge | contribution_of__pit_liquidity | roc_auc | 549 | 0.000203 | 0.000000 | 0.466 |
| wf1 | 5 | C | ridge | contribution_of__pit_liquidity | spearman | 549 | 0.000270 | 0.000000 | 0.444 |
| wf1 | 5 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | 0.002732 | 0.000000 | 0.077 |
| wf1 | 5 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 549 | 0.002732 | 0.000000 | 0.077 |
| wf1 | 5 | C | ridge | contribution_of__pit_liquidity | top10_precision | 549 | 0.002732 | 0.000000 | 0.077 |
| wf1 | 5 | C | ridge | contribution_of__risk_control | average_precision | 549 | 0.023509 | 0.012562 | 0.568 |
| wf1 | 5 | C | ridge | contribution_of__risk_control | log_loss | 549 | 0.003885 | 0.004415 | 0.639 |
| wf1 | 5 | C | ridge | contribution_of__risk_control | roc_auc | 549 | 0.036142 | 0.040541 | 0.630 |
| wf1 | 5 | C | ridge | contribution_of__risk_control | spearman | 549 | 0.050938 | 0.055809 | 0.627 |
| wf1 | 5 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 549 | 0.017122 | 0.000000 | 0.379 |
| wf1 | 5 | C | ridge | contribution_of__risk_control | top10_mean_target | 549 | 0.017122 | 0.000000 | 0.379 |
| wf1 | 5 | C | ridge | contribution_of__risk_control | top10_precision | 549 | 0.017122 | 0.000000 | 0.379 |
| wf1 | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.029535 | -0.036232 | 0.399 |
| wf1 | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.001136 | 0.000761 | 0.508 |
| wf1 | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.001136 | 0.000761 | 0.508 |
| wf1 | 20 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 549 | 0.013142 | 0.013531 | 0.546 |
| wf1 | 20 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 549 | 0.000931 | 0.001633 | 0.530 |
| wf1 | 20 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 549 | 0.000931 | 0.001633 | 0.530 |
| wf1 | 20 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 549 | -0.008171 | -0.007979 | 0.488 |
| wf1 | 20 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 549 | -0.001698 | -0.001354 | 0.479 |
| wf1 | 20 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 549 | -0.001698 | -0.001354 | 0.479 |
| wf1 | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 549 | -0.028076 | -0.028330 | 0.399 |
| wf1 | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | -0.000146 | 0.001154 | 0.528 |
| wf1 | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 549 | -0.000146 | 0.001154 | 0.528 |
| wf1 | 20 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 549 | -0.009974 | -0.010870 | 0.457 |
| wf1 | 20 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 549 | -0.000856 | -0.000000 | 0.494 |
| wf1 | 20 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 549 | -0.000856 | -0.000000 | 0.495 |
| wf1 | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 549 | -0.066189 | -0.055471 | 0.333 |
| wf1 | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.010193 | -0.011162 | 0.315 |
| wf1 | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 549 | -0.010193 | -0.011162 | 0.315 |
| wf1 | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 549 | -0.056576 | -0.035721 | 0.372 |
| wf1 | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 549 | -0.009537 | -0.008837 | 0.359 |
| wf1 | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 549 | -0.009537 | -0.008837 | 0.359 |
| wf1 | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 549 | -0.052724 | -0.041000 | 0.304 |
| wf1 | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 549 | -0.008622 | -0.006386 | 0.344 |
| wf1 | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 549 | -0.008622 | -0.006386 | 0.344 |
| wf1 | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 549 | -0.079494 | -0.081175 | 0.290 |
| wf1 | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.012188 | -0.010901 | 0.281 |
| wf1 | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 549 | -0.012188 | -0.010901 | 0.281 |
| wf1 | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 549 | -0.096367 | -0.067033 | 0.295 |
| wf1 | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 549 | -0.014909 | -0.010455 | 0.291 |
| wf1 | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 549 | -0.014909 | -0.010455 | 0.291 |
| wf1 | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 549 | -0.087866 | -0.080956 | 0.333 |
| wf1 | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.012344 | -0.012630 | 0.313 |
| wf1 | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 549 | -0.012344 | -0.012630 | 0.313 |
| wf1 | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 549 | 0.008159 | 0.005797 | 0.525 |
| wf1 | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.002764 | 0.004198 | 0.592 |
| wf1 | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.002764 | 0.004198 | 0.592 |
| wf1 | 20 | A | ridge | contribution_of__cross_security | spearman | 549 | 0.009686 | 0.006122 | 0.536 |
| wf1 | 20 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 549 | 0.000902 | 0.000000 | 0.512 |
| wf1 | 20 | A | ridge | contribution_of__cross_security | top10_mean_target | 549 | 0.000902 | 0.000000 | 0.514 |
| wf1 | 20 | A | ridge | contribution_of__past_returns | spearman | 549 | -0.017388 | -0.014094 | 0.452 |
| wf1 | 20 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 549 | -0.002838 | -0.000619 | 0.486 |
| wf1 | 20 | A | ridge | contribution_of__past_returns | top10_mean_target | 549 | -0.002838 | -0.000619 | 0.486 |
| wf1 | 20 | A | ridge | contribution_of__pit_liquidity | spearman | 549 | -0.000725 | 0.002416 | 0.526 |
| wf1 | 20 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | -0.000576 | 0.000000 | 0.452 |
| wf1 | 20 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 549 | -0.000576 | 0.000000 | 0.454 |
| wf1 | 20 | A | ridge | contribution_of__risk_control | spearman | 549 | 0.000255 | -0.001510 | 0.470 |
| wf1 | 20 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 549 | -0.000207 | 0.000000 | 0.328 |
| wf1 | 20 | A | ridge | contribution_of__risk_control | top10_mean_target | 549 | -0.000207 | 0.000000 | 0.335 |
| wf1 | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.027354 | -0.037581 | 0.390 |
| wf1 | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.011185 | 0.008333 | 0.534 |
| wf1 | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.011185 | 0.008333 | 0.534 |
| wf1 | 20 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 549 | 0.014800 | 0.014223 | 0.534 |
| wf1 | 20 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 549 | 0.016522 | 0.018367 | 0.565 |
| wf1 | 20 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 549 | 0.016522 | 0.018367 | 0.565 |
| wf1 | 20 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 549 | 0.003904 | 0.003469 | 0.523 |
| wf1 | 20 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 549 | 0.003061 | 0.002000 | 0.506 |
| wf1 | 20 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 549 | 0.003061 | 0.002000 | 0.506 |
| wf1 | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 549 | -0.003803 | -0.003390 | 0.483 |
| wf1 | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | 0.011999 | 0.010000 | 0.545 |
| wf1 | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 549 | 0.011999 | 0.010000 | 0.545 |
| wf1 | 20 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 549 | -0.017088 | -0.016762 | 0.423 |
| wf1 | 20 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 549 | -0.002512 | -0.002083 | 0.464 |
| wf1 | 20 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 549 | -0.002512 | -0.002083 | 0.464 |
| wf1 | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 549 | -0.060297 | -0.069242 | 0.319 |
| wf1 | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.036219 | -0.036000 | 0.342 |
| wf1 | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 549 | -0.036219 | -0.036000 | 0.342 |
| wf1 | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 549 | -0.075911 | -0.060079 | 0.313 |
| wf1 | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 549 | -0.042992 | -0.038000 | 0.330 |
| wf1 | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 549 | -0.042992 | -0.038000 | 0.330 |
| wf1 | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 549 | -0.054522 | -0.050768 | 0.326 |
| wf1 | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 549 | -0.033962 | -0.036000 | 0.321 |
| wf1 | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 549 | -0.033962 | -0.036000 | 0.321 |
| wf1 | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 549 | -0.086293 | -0.082935 | 0.251 |
| wf1 | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.043959 | -0.044000 | 0.262 |
| wf1 | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 549 | -0.043959 | -0.044000 | 0.262 |
| wf1 | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 549 | -0.096069 | -0.059597 | 0.291 |
| wf1 | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 549 | -0.051803 | -0.040816 | 0.266 |
| wf1 | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 549 | -0.051803 | -0.040816 | 0.266 |
| wf1 | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 549 | -0.113293 | -0.102378 | 0.228 |
| wf1 | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.057088 | -0.054000 | 0.275 |
| wf1 | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 549 | -0.057088 | -0.054000 | 0.275 |
| wf1 | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.008132 | -0.012155 | 0.439 |
| wf1 | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.014071 | 0.012766 | 0.566 |
| wf1 | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.014071 | 0.012766 | 0.566 |
| wf1 | 20 | B | ridge | contribution_of__cross_security | spearman | 549 | 0.003178 | 0.000578 | 0.506 |
| wf1 | 20 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 549 | 0.011320 | 0.004255 | 0.539 |
| wf1 | 20 | B | ridge | contribution_of__cross_security | top10_mean_target | 549 | 0.011320 | 0.004255 | 0.539 |
| wf1 | 20 | B | ridge | contribution_of__past_returns | spearman | 549 | -0.017669 | -0.010291 | 0.461 |
| wf1 | 20 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 549 | -0.004250 | 0.002000 | 0.503 |
| wf1 | 20 | B | ridge | contribution_of__past_returns | top10_mean_target | 549 | -0.004250 | 0.002000 | 0.503 |
| wf1 | 20 | B | ridge | contribution_of__pit_liquidity | spearman | 549 | -0.006165 | -0.005738 | 0.461 |
| wf1 | 20 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | 0.002539 | -0.000000 | 0.481 |
| wf1 | 20 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 549 | 0.002539 | -0.000000 | 0.481 |
| wf1 | 20 | B | ridge | contribution_of__risk_control | spearman | 549 | 0.000405 | -0.000863 | 0.485 |
| wf1 | 20 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 549 | -0.002885 | 0.000000 | 0.268 |
| wf1 | 20 | B | ridge | contribution_of__risk_control | top10_mean_target | 549 | -0.002885 | 0.000000 | 0.268 |
| wf1 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 549 | -0.025211 | -0.023223 | 0.406 |
| wf1 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 549 | -0.027772 | -0.015789 | 0.437 |
| wf1 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.039533 | -0.022218 | 0.434 |
| wf1 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | -0.019854 | 0.000000 | 0.324 |
| wf1 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | -0.019854 | 0.000000 | 0.324 |
| wf1 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 549 | -0.019854 | 0.000000 | 0.324 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 549 | 0.008637 | -0.000262 | 0.495 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 549 | 0.000184 | -0.000895 | 0.486 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 549 | 0.000393 | -0.002632 | 0.481 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 549 | 0.000283 | -0.003703 | 0.475 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 549 | 0.008379 | 0.000000 | 0.348 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 549 | 0.008379 | 0.000000 | 0.348 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 549 | 0.008379 | 0.000000 | 0.348 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 549 | 0.001470 | 0.002301 | 0.515 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 549 | 0.000479 | 0.000799 | 0.521 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 549 | 0.004551 | 0.006006 | 0.515 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 549 | 0.006385 | 0.008255 | 0.514 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 549 | 0.001639 | 0.000000 | 0.301 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 549 | 0.001639 | 0.000000 | 0.301 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 549 | 0.001639 | 0.000000 | 0.301 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 549 | -0.018958 | -0.012652 | 0.401 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 549 | -0.004091 | -0.004086 | 0.401 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 549 | -0.014654 | -0.016667 | 0.428 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 549 | -0.020476 | -0.023606 | 0.428 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | -0.008743 | 0.000000 | 0.291 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 549 | -0.008743 | 0.000000 | 0.291 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 549 | -0.008743 | 0.000000 | 0.291 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 549 | 0.003385 | 0.001243 | 0.512 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 549 | -0.000187 | -0.000735 | 0.475 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 549 | 0.009009 | 0.009804 | 0.563 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 549 | 0.012945 | 0.013820 | 0.561 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 549 | 0.020401 | 0.000000 | 0.373 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 549 | 0.020401 | 0.000000 | 0.373 |
| wf1 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 549 | 0.020401 | 0.000000 | 0.373 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 549 | -0.031936 | -0.027500 | 0.330 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 549 | -0.011012 | -0.011065 | 0.291 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 549 | -0.059403 | -0.060060 | 0.222 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 549 | -0.083213 | -0.082569 | 0.220 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.042623 | 0.000000 | 0.209 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 549 | -0.042623 | 0.000000 | 0.209 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 549 | -0.042623 | 0.000000 | 0.209 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 549 | -0.049001 | -0.039604 | 0.317 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 549 | -0.011067 | -0.010176 | 0.277 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 549 | -0.043957 | -0.032432 | 0.344 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 549 | -0.062012 | -0.045995 | 0.342 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 549 | -0.050273 | 0.000000 | 0.222 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 549 | -0.050273 | 0.000000 | 0.222 |
| wf1 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 549 | -0.050273 | 0.000000 | 0.222 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 549 | -0.037032 | -0.037688 | 0.299 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 549 | -0.008753 | -0.008476 | 0.268 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 549 | -0.063271 | -0.054054 | 0.231 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 549 | -0.088697 | -0.076086 | 0.230 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 549 | -0.053370 | -0.100000 | 0.166 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 549 | -0.053370 | -0.100000 | 0.166 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 549 | -0.053370 | -0.100000 | 0.166 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 549 | -0.047134 | -0.042627 | 0.246 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 549 | -0.011748 | -0.011568 | 0.235 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 549 | -0.060508 | -0.056410 | 0.248 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 549 | -0.084252 | -0.077003 | 0.250 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.066302 | -0.100000 | 0.138 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 549 | -0.066302 | -0.100000 | 0.138 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 549 | -0.066302 | -0.100000 | 0.138 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 549 | -0.049621 | -0.034544 | 0.295 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 549 | -0.009610 | -0.008232 | 0.282 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 549 | -0.051728 | -0.045752 | 0.290 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 549 | -0.072612 | -0.063581 | 0.291 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 549 | -0.059745 | -0.100000 | 0.164 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 549 | -0.059745 | -0.100000 | 0.164 |
| wf1 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 549 | -0.059745 | -0.100000 | 0.164 |
| wf1 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 549 | -0.064707 | -0.051328 | 0.255 |
| wf1 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 549 | -0.013134 | -0.013355 | 0.222 |
| wf1 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 549 | -0.068528 | -0.064474 | 0.244 |
| wf1 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 549 | -0.096135 | -0.089333 | 0.251 |
| wf1 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.078689 | -0.100000 | 0.140 |
| wf1 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 549 | -0.078689 | -0.100000 | 0.140 |
| wf1 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 549 | -0.078689 | -0.100000 | 0.140 |
| wf1 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 549 | 0.013657 | 0.003331 | 0.521 |
| wf1 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 549 | 0.018803 | 0.005128 | 0.506 |
| wf1 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 549 | 0.024916 | 0.007161 | 0.506 |
| wf1 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.001457 | 0.000000 | 0.352 |
| wf1 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.001457 | 0.000000 | 0.352 |
| wf1 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 549 | 0.001457 | 0.000000 | 0.352 |
| wf1 | 20 | C | ridge | contribution_of__cross_security | average_precision | 549 | 0.001011 | -0.001917 | 0.485 |
| wf1 | 20 | C | ridge | contribution_of__cross_security | log_loss | 549 | -0.001314 | -0.002025 | 0.415 |
| wf1 | 20 | C | ridge | contribution_of__cross_security | roc_auc | 549 | -0.009860 | -0.011696 | 0.410 |
| wf1 | 20 | C | ridge | contribution_of__cross_security | spearman | 549 | -0.014663 | -0.016463 | 0.403 |
| wf1 | 20 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 549 | -0.002368 | 0.000000 | 0.301 |
| wf1 | 20 | C | ridge | contribution_of__cross_security | top10_mean_target | 549 | -0.002368 | 0.000000 | 0.301 |
| wf1 | 20 | C | ridge | contribution_of__cross_security | top10_precision | 549 | -0.002368 | 0.000000 | 0.301 |
| wf1 | 20 | C | ridge | contribution_of__past_returns | average_precision | 549 | 0.018847 | 0.012572 | 0.597 |
| wf1 | 20 | C | ridge | contribution_of__past_returns | log_loss | 549 | 0.000262 | 0.000747 | 0.546 |
| wf1 | 20 | C | ridge | contribution_of__past_returns | roc_auc | 549 | -0.001283 | 0.000000 | 0.481 |
| wf1 | 20 | C | ridge | contribution_of__past_returns | spearman | 549 | -0.001650 | 0.000000 | 0.474 |
| wf1 | 20 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 549 | -0.002368 | 0.000000 | 0.273 |
| wf1 | 20 | C | ridge | contribution_of__past_returns | top10_mean_target | 549 | -0.002368 | 0.000000 | 0.273 |
| wf1 | 20 | C | ridge | contribution_of__past_returns | top10_precision | 549 | -0.002368 | 0.000000 | 0.273 |
| wf1 | 20 | C | ridge | contribution_of__pit_liquidity | average_precision | 549 | -0.000897 | -0.000529 | 0.448 |
| wf1 | 20 | C | ridge | contribution_of__pit_liquidity | log_loss | 549 | -0.000257 | -0.000248 | 0.426 |
| wf1 | 20 | C | ridge | contribution_of__pit_liquidity | roc_auc | 549 | -0.003008 | -0.002703 | 0.366 |
| wf1 | 20 | C | ridge | contribution_of__pit_liquidity | spearman | 549 | -0.004176 | -0.003833 | 0.344 |
| wf1 | 20 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | -0.001093 | 0.000000 | 0.056 |
| wf1 | 20 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 549 | -0.001093 | 0.000000 | 0.056 |
| wf1 | 20 | C | ridge | contribution_of__pit_liquidity | top10_precision | 549 | -0.001093 | 0.000000 | 0.056 |
| wf1 | 20 | C | ridge | contribution_of__risk_control | average_precision | 549 | 0.022861 | 0.013192 | 0.583 |
| wf1 | 20 | C | ridge | contribution_of__risk_control | log_loss | 549 | 0.002856 | 0.002736 | 0.581 |
| wf1 | 20 | C | ridge | contribution_of__risk_control | roc_auc | 549 | 0.022090 | 0.018421 | 0.568 |
| wf1 | 20 | C | ridge | contribution_of__risk_control | spearman | 549 | 0.031598 | 0.025921 | 0.568 |
| wf1 | 20 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 549 | -0.008561 | 0.000000 | 0.268 |
| wf1 | 20 | C | ridge | contribution_of__risk_control | top10_mean_target | 549 | -0.008561 | 0.000000 | 0.268 |
| wf1 | 20 | C | ridge | contribution_of__risk_control | top10_precision | 549 | -0.008561 | 0.000000 | 0.268 |
| wf1 | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.053292 | -0.062211 | 0.384 |
| wf1 | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.004712 | 0.009286 | 0.574 |
| wf1 | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.004712 | 0.009286 | 0.574 |
| wf1 | 60 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 549 | 0.027925 | 0.030938 | 0.550 |
| wf1 | 60 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 549 | 0.008760 | 0.009679 | 0.577 |
| wf1 | 60 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 549 | 0.008760 | 0.009679 | 0.577 |
| wf1 | 60 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 549 | -0.019553 | -0.021045 | 0.441 |
| wf1 | 60 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 549 | -0.001659 | -0.001801 | 0.485 |
| wf1 | 60 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 549 | -0.001659 | -0.001801 | 0.486 |
| wf1 | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 549 | -0.006561 | -0.001272 | 0.499 |
| wf1 | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | 0.005048 | 0.002247 | 0.521 |
| wf1 | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 549 | 0.005048 | 0.002247 | 0.521 |
| wf1 | 60 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 549 | -0.006565 | -0.007401 | 0.454 |
| wf1 | 60 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 549 | 0.004090 | 0.002443 | 0.523 |
| wf1 | 60 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 549 | 0.004090 | 0.002443 | 0.523 |
| wf1 | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 549 | -0.059499 | -0.054213 | 0.359 |
| wf1 | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.014259 | -0.013006 | 0.372 |
| wf1 | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 549 | -0.014259 | -0.013006 | 0.372 |
| wf1 | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 549 | -0.079201 | -0.059952 | 0.242 |
| wf1 | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 549 | -0.025207 | -0.022652 | 0.255 |
| wf1 | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 549 | -0.025207 | -0.022652 | 0.255 |
| wf1 | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 549 | -0.078616 | -0.073427 | 0.270 |
| wf1 | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 549 | -0.024979 | -0.023809 | 0.271 |
| wf1 | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 549 | -0.024979 | -0.023809 | 0.271 |
| wf1 | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 549 | -0.092575 | -0.086895 | 0.270 |
| wf1 | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.025017 | -0.023711 | 0.246 |
| wf1 | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 549 | -0.025017 | -0.023711 | 0.246 |
| wf1 | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 549 | -0.093689 | -0.070999 | 0.273 |
| wf1 | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 549 | -0.019908 | -0.015234 | 0.324 |
| wf1 | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 549 | -0.019908 | -0.015234 | 0.324 |
| wf1 | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 549 | -0.034804 | -0.037861 | 0.401 |
| wf1 | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.005916 | -0.004114 | 0.450 |
| wf1 | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 549 | -0.005916 | -0.004114 | 0.450 |
| wf1 | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.019044 | -0.026249 | 0.399 |
| wf1 | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.006312 | 0.008556 | 0.587 |
| wf1 | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.006312 | 0.008556 | 0.587 |
| wf1 | 60 | A | ridge | contribution_of__cross_security | spearman | 549 | 0.006825 | 0.003585 | 0.505 |
| wf1 | 60 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 549 | 0.004655 | 0.005905 | 0.566 |
| wf1 | 60 | A | ridge | contribution_of__cross_security | top10_mean_target | 549 | 0.004655 | 0.005905 | 0.566 |
| wf1 | 60 | A | ridge | contribution_of__past_returns | spearman | 549 | -0.008534 | -0.010731 | 0.463 |
| wf1 | 60 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 549 | -0.002942 | -0.000514 | 0.497 |
| wf1 | 60 | A | ridge | contribution_of__past_returns | top10_mean_target | 549 | -0.002942 | -0.000514 | 0.497 |
| wf1 | 60 | A | ridge | contribution_of__pit_liquidity | spearman | 549 | -0.013087 | -0.011594 | 0.434 |
| wf1 | 60 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | 0.001787 | 0.000000 | 0.506 |
| wf1 | 60 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 549 | 0.001787 | 0.000000 | 0.506 |
| wf1 | 60 | A | ridge | contribution_of__risk_control | spearman | 549 | 0.000340 | 0.000116 | 0.501 |
| wf1 | 60 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 549 | 0.001343 | 0.000000 | 0.235 |
| wf1 | 60 | A | ridge | contribution_of__risk_control | top10_mean_target | 549 | 0.001343 | 0.000000 | 0.235 |
| wf1 | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.017937 | -0.033549 | 0.430 |
| wf1 | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.024689 | 0.019149 | 0.572 |
| wf1 | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.024689 | 0.019149 | 0.572 |
| wf1 | 60 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 549 | 0.055880 | 0.059551 | 0.594 |
| wf1 | 60 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 549 | 0.017914 | 0.016327 | 0.537 |
| wf1 | 60 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 549 | 0.017914 | 0.016327 | 0.537 |
| wf1 | 60 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 549 | 0.010137 | 0.011224 | 0.543 |
| wf1 | 60 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 549 | 0.000658 | 0.000000 | 0.499 |
| wf1 | 60 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 549 | 0.000658 | 0.000000 | 0.499 |
| wf1 | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 549 | 0.016414 | 0.024383 | 0.566 |
| wf1 | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | 0.016747 | 0.012500 | 0.561 |
| wf1 | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 549 | 0.016747 | 0.012500 | 0.561 |
| wf1 | 60 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 549 | 0.007795 | 0.013108 | 0.561 |
| wf1 | 60 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 549 | 0.004539 | 0.002174 | 0.525 |
| wf1 | 60 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 549 | 0.004539 | 0.002174 | 0.525 |
| wf1 | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 549 | -0.047391 | -0.032847 | 0.399 |
| wf1 | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.028585 | -0.034043 | 0.373 |
| wf1 | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 549 | -0.028585 | -0.034043 | 0.373 |
| wf1 | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 549 | -0.082938 | -0.074707 | 0.246 |
| wf1 | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 549 | -0.052690 | -0.054000 | 0.282 |
| wf1 | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 549 | -0.052690 | -0.054000 | 0.282 |
| wf1 | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 549 | -0.076372 | -0.070369 | 0.275 |
| wf1 | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 549 | -0.046288 | -0.048936 | 0.259 |
| wf1 | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 549 | -0.046288 | -0.048936 | 0.259 |
| wf1 | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 549 | -0.070269 | -0.072528 | 0.275 |
| wf1 | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.049932 | -0.051064 | 0.259 |
| wf1 | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 549 | -0.049932 | -0.051064 | 0.259 |
| wf1 | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 549 | -0.107173 | -0.087969 | 0.251 |
| wf1 | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 549 | -0.050832 | -0.042857 | 0.260 |
| wf1 | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 549 | -0.050832 | -0.042857 | 0.260 |
| wf1 | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 549 | -0.053669 | -0.052966 | 0.362 |
| wf1 | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.033650 | -0.028571 | 0.319 |
| wf1 | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 549 | -0.033650 | -0.028571 | 0.319 |
| wf1 | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.032029 | -0.034582 | 0.413 |
| wf1 | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | 0.023014 | 0.021739 | 0.599 |
| wf1 | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | 0.023014 | 0.021739 | 0.599 |
| wf1 | 60 | B | ridge | contribution_of__cross_security | spearman | 549 | 0.000121 | -0.000651 | 0.497 |
| wf1 | 60 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 549 | 0.016848 | 0.018000 | 0.590 |
| wf1 | 60 | B | ridge | contribution_of__cross_security | top10_mean_target | 549 | 0.016848 | 0.018000 | 0.590 |
| wf1 | 60 | B | ridge | contribution_of__past_returns | spearman | 549 | -0.006397 | -0.003207 | 0.483 |
| wf1 | 60 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 549 | -0.006657 | -0.002041 | 0.486 |
| wf1 | 60 | B | ridge | contribution_of__past_returns | top10_mean_target | 549 | -0.006657 | -0.002041 | 0.486 |
| wf1 | 60 | B | ridge | contribution_of__pit_liquidity | spearman | 549 | -0.020043 | -0.017260 | 0.404 |
| wf1 | 60 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | 0.009040 | 0.010417 | 0.574 |
| wf1 | 60 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 549 | 0.009040 | 0.010417 | 0.574 |
| wf1 | 60 | B | ridge | contribution_of__risk_control | spearman | 549 | 0.000200 | 0.000247 | 0.510 |
| wf1 | 60 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 549 | 0.000408 | 0.000000 | 0.140 |
| wf1 | 60 | B | ridge | contribution_of__risk_control | top10_mean_target | 549 | 0.000408 | 0.000000 | 0.140 |
| wf1 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 549 | 0.012161 | 0.000505 | 0.503 |
| wf1 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 549 | -0.052797 | -0.067568 | 0.330 |
| wf1 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.074957 | -0.095279 | 0.330 |
| wf1 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | -0.002550 | 0.000000 | 0.383 |
| wf1 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | -0.002550 | 0.000000 | 0.383 |
| wf1 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 549 | -0.002550 | 0.000000 | 0.383 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 549 | 0.005340 | 0.008029 | 0.545 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 549 | -0.002796 | -0.000603 | 0.488 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 549 | -0.024561 | -0.010989 | 0.435 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 549 | -0.035206 | -0.015330 | 0.435 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 549 | 0.010200 | 0.000000 | 0.397 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 549 | 0.010200 | 0.000000 | 0.397 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 549 | 0.010200 | 0.000000 | 0.397 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 549 | -0.000331 | -0.004753 | 0.461 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 549 | -0.001183 | -0.001325 | 0.474 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 549 | -0.006867 | -0.006410 | 0.452 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 549 | -0.009217 | -0.008874 | 0.452 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 549 | -0.005282 | 0.000000 | 0.262 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 549 | -0.005282 | 0.000000 | 0.262 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 549 | -0.005282 | 0.000000 | 0.262 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 549 | 0.023975 | 0.019364 | 0.607 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 549 | 0.002119 | 0.003956 | 0.550 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 549 | -0.004757 | -0.002778 | 0.492 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 549 | -0.007162 | -0.003970 | 0.486 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | 0.010929 | 0.000000 | 0.377 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 549 | 0.010929 | 0.000000 | 0.377 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 549 | 0.010929 | 0.000000 | 0.377 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 549 | 0.011796 | 0.008746 | 0.592 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 549 | 0.000779 | 0.001241 | 0.539 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 549 | -0.001946 | -0.003268 | 0.483 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 549 | -0.002672 | -0.004607 | 0.481 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 549 | -0.000364 | 0.000000 | 0.295 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 549 | -0.000364 | 0.000000 | 0.295 |
| wf1 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 549 | -0.000364 | 0.000000 | 0.295 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 549 | -0.022432 | -0.026680 | 0.404 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 549 | -0.014035 | -0.011424 | 0.362 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 549 | -0.063718 | -0.062162 | 0.308 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 549 | -0.090006 | -0.087632 | 0.304 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.039709 | 0.000000 | 0.220 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 549 | -0.039709 | 0.000000 | 0.220 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 549 | -0.039709 | 0.000000 | 0.220 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 549 | -0.037450 | -0.030160 | 0.330 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 549 | -0.012424 | -0.010722 | 0.310 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 549 | -0.049965 | -0.039189 | 0.339 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 549 | -0.070707 | -0.055279 | 0.339 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 549 | -0.047905 | 0.000000 | 0.204 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 549 | -0.047905 | 0.000000 | 0.204 |
| wf1 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 549 | -0.047905 | 0.000000 | 0.204 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 549 | -0.040703 | -0.035134 | 0.324 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 549 | -0.014500 | -0.013011 | 0.275 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 549 | -0.071370 | -0.068421 | 0.273 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 549 | -0.100338 | -0.093678 | 0.273 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 549 | -0.058470 | -0.100000 | 0.148 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 549 | -0.058470 | -0.100000 | 0.148 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 549 | -0.058470 | -0.100000 | 0.148 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 549 | -0.005879 | -0.002762 | 0.470 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 549 | -0.004494 | -0.002955 | 0.441 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 549 | -0.023457 | -0.020000 | 0.403 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 549 | -0.033190 | -0.027790 | 0.401 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.006011 | 0.000000 | 0.319 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 549 | -0.006011 | 0.000000 | 0.319 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 549 | -0.006011 | 0.000000 | 0.319 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 549 | -0.044026 | -0.035739 | 0.321 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 549 | -0.012580 | -0.012175 | 0.275 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 549 | -0.042088 | -0.037500 | 0.362 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 549 | -0.059391 | -0.050005 | 0.362 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 549 | -0.060656 | -0.100000 | 0.193 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 549 | -0.060656 | -0.100000 | 0.193 |
| wf1 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 549 | -0.060656 | -0.100000 | 0.193 |
| wf1 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 549 | -0.050414 | -0.039469 | 0.262 |
| wf1 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 549 | -0.010731 | -0.009654 | 0.321 |
| wf1 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 549 | -0.042741 | -0.031579 | 0.346 |
| wf1 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 549 | -0.060422 | -0.044433 | 0.346 |
| wf1 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 549 | -0.051730 | 0.000000 | 0.180 |
| wf1 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 549 | -0.051730 | 0.000000 | 0.180 |
| wf1 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 549 | -0.051730 | 0.000000 | 0.180 |
| wf1 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 549 | -0.004117 | -0.009616 | 0.448 |
| wf1 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 549 | -0.016962 | -0.032432 | 0.399 |
| wf1 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 549 | -0.024750 | -0.045991 | 0.399 |
| wf1 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 549 | -0.027505 | 0.000000 | 0.344 |
| wf1 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 549 | -0.027505 | 0.000000 | 0.344 |
| wf1 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 549 | -0.027505 | 0.000000 | 0.344 |
| wf1 | 60 | C | ridge | contribution_of__cross_security | average_precision | 549 | -0.005547 | -0.001659 | 0.490 |
| wf1 | 60 | C | ridge | contribution_of__cross_security | log_loss | 549 | -0.004485 | -0.004912 | 0.384 |
| wf1 | 60 | C | ridge | contribution_of__cross_security | roc_auc | 549 | -0.028602 | -0.027027 | 0.368 |
| wf1 | 60 | C | ridge | contribution_of__cross_security | spearman | 549 | -0.040620 | -0.038326 | 0.366 |
| wf1 | 60 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 549 | -0.033333 | 0.000000 | 0.311 |
| wf1 | 60 | C | ridge | contribution_of__cross_security | top10_mean_target | 549 | -0.033333 | 0.000000 | 0.311 |
| wf1 | 60 | C | ridge | contribution_of__cross_security | top10_precision | 549 | -0.033333 | 0.000000 | 0.311 |
| wf1 | 60 | C | ridge | contribution_of__past_returns | average_precision | 549 | 0.012296 | 0.008111 | 0.599 |
| wf1 | 60 | C | ridge | contribution_of__past_returns | log_loss | 549 | 0.000340 | -0.000312 | 0.492 |
| wf1 | 60 | C | ridge | contribution_of__past_returns | roc_auc | 549 | 0.005302 | 0.000000 | 0.503 |
| wf1 | 60 | C | ridge | contribution_of__past_returns | spearman | 549 | 0.007443 | 0.000000 | 0.499 |
| wf1 | 60 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 549 | 0.001093 | 0.000000 | 0.230 |
| wf1 | 60 | C | ridge | contribution_of__past_returns | top10_mean_target | 549 | 0.001093 | 0.000000 | 0.230 |
| wf1 | 60 | C | ridge | contribution_of__past_returns | top10_precision | 549 | 0.001093 | 0.000000 | 0.230 |
| wf1 | 60 | C | ridge | contribution_of__pit_liquidity | average_precision | 549 | 0.001044 | 0.000408 | 0.508 |
| wf1 | 60 | C | ridge | contribution_of__pit_liquidity | log_loss | 549 | -0.000615 | -0.000690 | 0.397 |
| wf1 | 60 | C | ridge | contribution_of__pit_liquidity | roc_auc | 549 | -0.003487 | -0.003086 | 0.412 |
| wf1 | 60 | C | ridge | contribution_of__pit_liquidity | spearman | 549 | -0.004802 | -0.004174 | 0.406 |
| wf1 | 60 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 549 | -0.006011 | 0.000000 | 0.075 |
| wf1 | 60 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 549 | -0.006011 | 0.000000 | 0.075 |
| wf1 | 60 | C | ridge | contribution_of__pit_liquidity | top10_precision | 549 | -0.006011 | 0.000000 | 0.075 |
| wf1 | 60 | C | ridge | contribution_of__risk_control | average_precision | 549 | 0.018675 | 0.019561 | 0.647 |
| wf1 | 60 | C | ridge | contribution_of__risk_control | log_loss | 549 | 0.002826 | 0.003384 | 0.638 |
| wf1 | 60 | C | ridge | contribution_of__risk_control | roc_auc | 549 | 0.025915 | 0.023569 | 0.634 |
| wf1 | 60 | C | ridge | contribution_of__risk_control | spearman | 549 | 0.036893 | 0.033327 | 0.630 |
| wf1 | 60 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 549 | 0.013297 | 0.000000 | 0.352 |
| wf1 | 60 | C | ridge | contribution_of__risk_control | top10_mean_target | 549 | 0.013297 | 0.000000 | 0.352 |
| wf1 | 60 | C | ridge | contribution_of__risk_control | top10_precision | 549 | 0.013297 | 0.000000 | 0.352 |
| wf2 | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 550 | -0.022456 | -0.028000 | 0.436 |
| wf2 | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | -0.000758 | -0.000542 | 0.476 |
| wf2 | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | -0.000758 | -0.000542 | 0.476 |
| wf2 | 5 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 550 | -0.004359 | -0.002639 | 0.487 |
| wf2 | 5 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 550 | -0.000204 | 0.000351 | 0.513 |
| wf2 | 5 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 550 | -0.000204 | 0.000351 | 0.513 |
| wf2 | 5 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 550 | 0.006359 | 0.002232 | 0.511 |
| wf2 | 5 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 550 | 0.000492 | 0.000630 | 0.527 |
| wf2 | 5 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 550 | 0.000492 | 0.000630 | 0.527 |
| wf2 | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 550 | -0.005793 | -0.004526 | 0.475 |
| wf2 | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | -0.000754 | -0.000889 | 0.460 |
| wf2 | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 550 | -0.000754 | -0.000889 | 0.460 |
| wf2 | 5 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 550 | 0.003592 | 0.004287 | 0.516 |
| wf2 | 5 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 550 | 0.000571 | 0.000965 | 0.544 |
| wf2 | 5 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 550 | 0.000571 | 0.000965 | 0.544 |
| wf2 | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 550 | -0.076745 | -0.066939 | 0.284 |
| wf2 | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.006802 | -0.004736 | 0.293 |
| wf2 | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 550 | -0.006802 | -0.004736 | 0.293 |
| wf2 | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 550 | -0.080443 | -0.067824 | 0.282 |
| wf2 | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 550 | -0.007161 | -0.004885 | 0.295 |
| wf2 | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 550 | -0.007161 | -0.004885 | 0.295 |
| wf2 | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 550 | -0.065444 | -0.059410 | 0.273 |
| wf2 | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 550 | -0.006289 | -0.005020 | 0.258 |
| wf2 | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 550 | -0.006289 | -0.005020 | 0.258 |
| wf2 | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 550 | -0.060061 | -0.046880 | 0.338 |
| wf2 | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.005654 | -0.004445 | 0.311 |
| wf2 | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 550 | -0.005654 | -0.004445 | 0.311 |
| wf2 | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 550 | -0.085563 | -0.069956 | 0.276 |
| wf2 | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 550 | -0.006467 | -0.004817 | 0.305 |
| wf2 | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 550 | -0.006467 | -0.004817 | 0.307 |
| wf2 | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 550 | -0.097822 | -0.090436 | 0.247 |
| wf2 | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.007672 | -0.006794 | 0.269 |
| wf2 | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 550 | -0.007672 | -0.006794 | 0.269 |
| wf2 | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 550 | -0.018540 | -0.008310 | 0.449 |
| wf2 | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | -0.000262 | -0.000809 | 0.484 |
| wf2 | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | -0.000262 | -0.000809 | 0.484 |
| wf2 | 5 | A | ridge | contribution_of__cross_security | spearman | 550 | -0.011431 | -0.012914 | 0.431 |
| wf2 | 5 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 550 | -0.000484 | -0.000594 | 0.422 |
| wf2 | 5 | A | ridge | contribution_of__cross_security | top10_mean_target | 550 | -0.000484 | -0.000594 | 0.422 |
| wf2 | 5 | A | ridge | contribution_of__past_returns | spearman | 550 | -0.003932 | -0.002428 | 0.487 |
| wf2 | 5 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 550 | -0.000787 | -0.000540 | 0.469 |
| wf2 | 5 | A | ridge | contribution_of__past_returns | top10_mean_target | 550 | -0.000787 | -0.000540 | 0.469 |
| wf2 | 5 | A | ridge | contribution_of__pit_liquidity | spearman | 550 | 0.001416 | 0.000612 | 0.513 |
| wf2 | 5 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | 0.000412 | 0.000036 | 0.518 |
| wf2 | 5 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 550 | 0.000412 | 0.000036 | 0.522 |
| wf2 | 5 | A | ridge | contribution_of__risk_control | spearman | 550 | -0.006212 | -0.007371 | 0.409 |
| wf2 | 5 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 550 | -0.000085 | 0.000000 | 0.420 |
| wf2 | 5 | A | ridge | contribution_of__risk_control | top10_mean_target | 550 | -0.000085 | 0.000000 | 0.431 |
| wf2 | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 550 | 0.002719 | 0.005726 | 0.515 |
| wf2 | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | 0.005106 | 0.010000 | 0.540 |
| wf2 | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | 0.005106 | 0.010000 | 0.540 |
| wf2 | 5 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 550 | -0.001559 | -0.001715 | 0.487 |
| wf2 | 5 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 550 | 0.002253 | 0.003020 | 0.509 |
| wf2 | 5 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 550 | 0.002253 | 0.003020 | 0.509 |
| wf2 | 5 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 550 | 0.025176 | 0.027373 | 0.625 |
| wf2 | 5 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 550 | 0.011685 | 0.014000 | 0.569 |
| wf2 | 5 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 550 | 0.011685 | 0.014000 | 0.569 |
| wf2 | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 550 | -0.001279 | 0.001729 | 0.515 |
| wf2 | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | 0.001053 | -0.002000 | 0.489 |
| wf2 | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 550 | 0.001053 | -0.002000 | 0.489 |
| wf2 | 5 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 550 | 0.001637 | 0.000919 | 0.504 |
| wf2 | 5 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 550 | 0.000089 | 0.000000 | 0.489 |
| wf2 | 5 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 550 | 0.000089 | 0.000000 | 0.489 |
| wf2 | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 550 | -0.069368 | -0.052343 | 0.307 |
| wf2 | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.042751 | -0.040000 | 0.287 |
| wf2 | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 550 | -0.042751 | -0.040000 | 0.287 |
| wf2 | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 550 | -0.067821 | -0.048963 | 0.329 |
| wf2 | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 550 | -0.041912 | -0.033327 | 0.302 |
| wf2 | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 550 | -0.041912 | -0.033327 | 0.302 |
| wf2 | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 550 | -0.065159 | -0.073166 | 0.300 |
| wf2 | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 550 | -0.033231 | -0.036000 | 0.284 |
| wf2 | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 550 | -0.033231 | -0.036000 | 0.284 |
| wf2 | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 550 | -0.065170 | -0.055386 | 0.327 |
| wf2 | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.040171 | -0.036000 | 0.345 |
| wf2 | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 550 | -0.040171 | -0.036000 | 0.345 |
| wf2 | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 550 | -0.075531 | -0.070492 | 0.273 |
| wf2 | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 550 | -0.041649 | -0.036367 | 0.311 |
| wf2 | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 550 | -0.041649 | -0.036367 | 0.311 |
| wf2 | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 550 | -0.102551 | -0.089263 | 0.202 |
| wf2 | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.050931 | -0.052531 | 0.273 |
| wf2 | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 550 | -0.050931 | -0.052531 | 0.273 |
| wf2 | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 550 | 0.005956 | 0.006050 | 0.522 |
| wf2 | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | -0.000457 | 0.002000 | 0.505 |
| wf2 | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | -0.000457 | 0.002000 | 0.505 |
| wf2 | 5 | B | ridge | contribution_of__cross_security | spearman | 550 | -0.007858 | -0.008316 | 0.422 |
| wf2 | 5 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 550 | -0.004282 | 0.000000 | 0.435 |
| wf2 | 5 | B | ridge | contribution_of__cross_security | top10_mean_target | 550 | -0.004282 | 0.000000 | 0.435 |
| wf2 | 5 | B | ridge | contribution_of__past_returns | spearman | 550 | 0.004405 | 0.002728 | 0.518 |
| wf2 | 5 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 550 | -0.005490 | -0.006061 | 0.429 |
| wf2 | 5 | B | ridge | contribution_of__past_returns | top10_mean_target | 550 | -0.005490 | -0.006061 | 0.429 |
| wf2 | 5 | B | ridge | contribution_of__pit_liquidity | spearman | 550 | 0.002661 | 0.000686 | 0.516 |
| wf2 | 5 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | -0.000564 | -0.000000 | 0.476 |
| wf2 | 5 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 550 | -0.000564 | -0.000000 | 0.476 |
| wf2 | 5 | B | ridge | contribution_of__risk_control | spearman | 550 | 0.000783 | 0.000683 | 0.527 |
| wf2 | 5 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 550 | -0.000425 | 0.000000 | 0.185 |
| wf2 | 5 | B | ridge | contribution_of__risk_control | top10_mean_target | 550 | -0.000425 | 0.000000 | 0.185 |
| wf2 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 550 | 0.018749 | 0.017183 | 0.564 |
| wf2 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 550 | 0.030348 | 0.023077 | 0.564 |
| wf2 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 550 | 0.042051 | 0.032225 | 0.564 |
| wf2 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | 0.006727 | 0.000000 | 0.398 |
| wf2 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | 0.006727 | 0.000000 | 0.398 |
| wf2 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 550 | 0.006727 | 0.000000 | 0.398 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 550 | 0.011055 | 0.007355 | 0.564 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 550 | 0.000737 | 0.001021 | 0.556 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 550 | 0.003245 | 0.002667 | 0.516 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 550 | 0.004430 | 0.003715 | 0.513 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 550 | 0.007091 | 0.000000 | 0.331 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 550 | 0.007091 | 0.000000 | 0.331 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 550 | 0.007091 | 0.000000 | 0.331 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 550 | 0.010619 | 0.006839 | 0.549 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 550 | 0.002005 | 0.001731 | 0.571 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 550 | 0.010634 | 0.008440 | 0.560 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 550 | 0.014821 | 0.011370 | 0.556 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 550 | 0.005273 | 0.000000 | 0.316 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 550 | 0.005273 | 0.000000 | 0.316 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 550 | 0.005273 | 0.000000 | 0.316 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 550 | 0.001432 | 0.001281 | 0.515 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 550 | 0.000016 | 0.000214 | 0.511 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 550 | -0.001165 | -0.002500 | 0.467 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 550 | -0.001653 | -0.003465 | 0.467 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | -0.002364 | 0.000000 | 0.244 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 550 | -0.002364 | 0.000000 | 0.244 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 550 | -0.002364 | 0.000000 | 0.244 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 550 | -0.001524 | 0.000946 | 0.507 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 550 | 0.000553 | 0.000937 | 0.542 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 550 | 0.007465 | 0.011111 | 0.565 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 550 | 0.010181 | 0.014907 | 0.565 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 550 | -0.000727 | 0.000000 | 0.305 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 550 | -0.000727 | 0.000000 | 0.305 |
| wf2 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 550 | -0.000727 | 0.000000 | 0.305 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 550 | -0.034131 | -0.031573 | 0.331 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 550 | -0.006003 | -0.005579 | 0.305 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 550 | -0.051677 | -0.045994 | 0.291 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 550 | -0.071382 | -0.063153 | 0.287 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.048182 | 0.000000 | 0.198 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 550 | -0.048182 | 0.000000 | 0.198 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 550 | -0.048182 | 0.000000 | 0.198 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 550 | -0.043419 | -0.042720 | 0.282 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 550 | -0.007375 | -0.007117 | 0.256 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 550 | -0.056723 | -0.052778 | 0.213 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 550 | -0.078316 | -0.074060 | 0.213 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 550 | -0.056727 | -0.100000 | 0.153 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 550 | -0.056727 | -0.100000 | 0.153 |
| wf2 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 550 | -0.056727 | -0.100000 | 0.153 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 550 | -0.029644 | -0.026209 | 0.316 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 550 | -0.003928 | -0.004055 | 0.284 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 550 | -0.029905 | -0.030385 | 0.271 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 550 | -0.041222 | -0.041980 | 0.267 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 550 | -0.042909 | 0.000000 | 0.140 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 550 | -0.042909 | 0.000000 | 0.140 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 550 | -0.042909 | 0.000000 | 0.140 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 550 | -0.037322 | -0.027622 | 0.309 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 550 | -0.005255 | -0.004443 | 0.255 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 550 | -0.046181 | -0.036842 | 0.260 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 550 | -0.063841 | -0.051842 | 0.253 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.054909 | 0.000000 | 0.165 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 550 | -0.054909 | 0.000000 | 0.165 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 550 | -0.054909 | 0.000000 | 0.165 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 550 | -0.044102 | -0.038409 | 0.240 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 550 | -0.006346 | -0.005972 | 0.233 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 550 | -0.046226 | -0.040513 | 0.229 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 550 | -0.063829 | -0.055723 | 0.224 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 550 | -0.057455 | -0.100000 | 0.151 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 550 | -0.057455 | -0.100000 | 0.151 |
| wf2 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 550 | -0.057455 | -0.100000 | 0.151 |
| wf2 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 550 | -0.043316 | -0.036865 | 0.265 |
| wf2 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 550 | -0.006827 | -0.005525 | 0.236 |
| wf2 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 550 | -0.053460 | -0.044658 | 0.251 |
| wf2 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 550 | -0.074058 | -0.061767 | 0.253 |
| wf2 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.059091 | -0.100000 | 0.164 |
| wf2 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 550 | -0.059091 | -0.100000 | 0.164 |
| wf2 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 550 | -0.059091 | -0.100000 | 0.164 |
| wf2 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 550 | 0.002662 | 0.008184 | 0.538 |
| wf2 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 550 | 0.023144 | 0.017724 | 0.553 |
| wf2 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 550 | 0.032029 | 0.024659 | 0.553 |
| wf2 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | -0.006545 | 0.000000 | 0.349 |
| wf2 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | -0.006545 | 0.000000 | 0.349 |
| wf2 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 550 | -0.006545 | 0.000000 | 0.349 |
| wf2 | 5 | C | ridge | contribution_of__cross_security | average_precision | 550 | -0.001736 | 0.003146 | 0.549 |
| wf2 | 5 | C | ridge | contribution_of__cross_security | log_loss | 550 | -0.000145 | -0.000295 | 0.480 |
| wf2 | 5 | C | ridge | contribution_of__cross_security | roc_auc | 550 | 0.001085 | 0.000000 | 0.491 |
| wf2 | 5 | C | ridge | contribution_of__cross_security | spearman | 550 | 0.001464 | 0.000000 | 0.491 |
| wf2 | 5 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 550 | 0.002182 | 0.000000 | 0.256 |
| wf2 | 5 | C | ridge | contribution_of__cross_security | top10_mean_target | 550 | 0.002182 | 0.000000 | 0.256 |
| wf2 | 5 | C | ridge | contribution_of__cross_security | top10_precision | 550 | 0.002182 | 0.000000 | 0.256 |
| wf2 | 5 | C | ridge | contribution_of__past_returns | average_precision | 550 | 0.001610 | 0.000113 | 0.505 |
| wf2 | 5 | C | ridge | contribution_of__past_returns | log_loss | 550 | -0.000224 | -0.000271 | 0.476 |
| wf2 | 5 | C | ridge | contribution_of__past_returns | roc_auc | 550 | -0.001170 | 0.000000 | 0.485 |
| wf2 | 5 | C | ridge | contribution_of__past_returns | spearman | 550 | -0.001536 | 0.000000 | 0.480 |
| wf2 | 5 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 550 | -0.000182 | 0.000000 | 0.211 |
| wf2 | 5 | C | ridge | contribution_of__past_returns | top10_mean_target | 550 | -0.000182 | 0.000000 | 0.211 |
| wf2 | 5 | C | ridge | contribution_of__past_returns | top10_precision | 550 | -0.000182 | 0.000000 | 0.211 |
| wf2 | 5 | C | ridge | contribution_of__pit_liquidity | average_precision | 550 | 0.000284 | 0.000000 | 0.349 |
| wf2 | 5 | C | ridge | contribution_of__pit_liquidity | log_loss | 550 | -0.000011 | -0.000011 | 0.462 |
| wf2 | 5 | C | ridge | contribution_of__pit_liquidity | roc_auc | 550 | -0.000016 | 0.000000 | 0.316 |
| wf2 | 5 | C | ridge | contribution_of__pit_liquidity | spearman | 550 | -0.000012 | 0.000000 | 0.302 |
| wf2 | 5 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | 0.000182 | 0.000000 | 0.013 |
| wf2 | 5 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 550 | 0.000182 | 0.000000 | 0.013 |
| wf2 | 5 | C | ridge | contribution_of__pit_liquidity | top10_precision | 550 | 0.000182 | 0.000000 | 0.013 |
| wf2 | 5 | C | ridge | contribution_of__risk_control | average_precision | 550 | -0.001838 | 0.004355 | 0.520 |
| wf2 | 5 | C | ridge | contribution_of__risk_control | log_loss | 550 | 0.001403 | 0.001222 | 0.538 |
| wf2 | 5 | C | ridge | contribution_of__risk_control | roc_auc | 550 | 0.021737 | 0.012821 | 0.535 |
| wf2 | 5 | C | ridge | contribution_of__risk_control | spearman | 550 | 0.029839 | 0.017903 | 0.531 |
| wf2 | 5 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 550 | 0.006727 | 0.000000 | 0.371 |
| wf2 | 5 | C | ridge | contribution_of__risk_control | top10_mean_target | 550 | 0.006727 | 0.000000 | 0.371 |
| wf2 | 5 | C | ridge | contribution_of__risk_control | top10_precision | 550 | 0.006727 | 0.000000 | 0.371 |
| wf2 | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 550 | -0.035539 | -0.038747 | 0.396 |
| wf2 | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | -0.002968 | -0.002854 | 0.460 |
| wf2 | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | -0.002968 | -0.002854 | 0.460 |
| wf2 | 20 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 550 | -0.008068 | -0.010393 | 0.453 |
| wf2 | 20 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 550 | -0.000074 | -0.001212 | 0.478 |
| wf2 | 20 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 550 | -0.000074 | -0.001212 | 0.478 |
| wf2 | 20 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 550 | 0.003528 | 0.011622 | 0.531 |
| wf2 | 20 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 550 | -0.000127 | -0.000682 | 0.485 |
| wf2 | 20 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 550 | -0.000127 | -0.000682 | 0.485 |
| wf2 | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 550 | -0.019559 | -0.026062 | 0.427 |
| wf2 | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | -0.004642 | -0.003827 | 0.420 |
| wf2 | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 550 | -0.004642 | -0.003827 | 0.420 |
| wf2 | 20 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 550 | -0.009123 | -0.015636 | 0.440 |
| wf2 | 20 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 550 | 0.000056 | 0.000295 | 0.515 |
| wf2 | 20 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 550 | 0.000056 | 0.000295 | 0.516 |
| wf2 | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 550 | -0.081314 | -0.078947 | 0.264 |
| wf2 | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.010951 | -0.009575 | 0.318 |
| wf2 | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 550 | -0.010951 | -0.009575 | 0.318 |
| wf2 | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 550 | -0.066104 | -0.047337 | 0.338 |
| wf2 | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 550 | -0.012410 | -0.008745 | 0.311 |
| wf2 | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 550 | -0.012410 | -0.008745 | 0.311 |
| wf2 | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 550 | -0.056089 | -0.062953 | 0.298 |
| wf2 | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 550 | -0.008928 | -0.006856 | 0.324 |
| wf2 | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 550 | -0.008928 | -0.006856 | 0.324 |
| wf2 | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 550 | -0.049832 | -0.045819 | 0.336 |
| wf2 | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.008737 | -0.007737 | 0.315 |
| wf2 | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 550 | -0.008737 | -0.007737 | 0.315 |
| wf2 | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 550 | -0.060184 | -0.048053 | 0.345 |
| wf2 | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 550 | -0.010409 | -0.007067 | 0.325 |
| wf2 | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 550 | -0.010409 | -0.007067 | 0.325 |
| wf2 | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 550 | -0.114690 | -0.112874 | 0.198 |
| wf2 | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.011236 | -0.009111 | 0.298 |
| wf2 | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 550 | -0.011236 | -0.009111 | 0.298 |
| wf2 | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 550 | -0.014001 | -0.009451 | 0.455 |
| wf2 | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | 0.001093 | -0.000032 | 0.500 |
| wf2 | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | 0.001093 | -0.000032 | 0.500 |
| wf2 | 20 | A | ridge | contribution_of__cross_security | spearman | 550 | -0.001557 | -0.004997 | 0.464 |
| wf2 | 20 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 550 | -0.000519 | -0.000000 | 0.462 |
| wf2 | 20 | A | ridge | contribution_of__cross_security | top10_mean_target | 550 | -0.000519 | -0.000000 | 0.465 |
| wf2 | 20 | A | ridge | contribution_of__past_returns | spearman | 550 | -0.005535 | -0.008886 | 0.484 |
| wf2 | 20 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 550 | 0.001150 | 0.000515 | 0.520 |
| wf2 | 20 | A | ridge | contribution_of__past_returns | top10_mean_target | 550 | 0.001150 | 0.000515 | 0.520 |
| wf2 | 20 | A | ridge | contribution_of__pit_liquidity | spearman | 550 | 0.003860 | 0.006991 | 0.585 |
| wf2 | 20 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | -0.000551 | 0.000000 | 0.473 |
| wf2 | 20 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 550 | -0.000551 | 0.000000 | 0.480 |
| wf2 | 20 | A | ridge | contribution_of__risk_control | spearman | 550 | -0.002896 | -0.003673 | 0.447 |
| wf2 | 20 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 550 | 0.000016 | 0.000000 | 0.380 |
| wf2 | 20 | A | ridge | contribution_of__risk_control | top10_mean_target | 550 | 0.000016 | 0.000000 | 0.389 |
| wf2 | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 550 | -0.027520 | -0.018304 | 0.447 |
| wf2 | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | -0.013611 | -0.016000 | 0.436 |
| wf2 | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | -0.013611 | -0.016000 | 0.436 |
| wf2 | 20 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 550 | 0.005113 | 0.005262 | 0.525 |
| wf2 | 20 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 550 | 0.002744 | 0.004000 | 0.524 |
| wf2 | 20 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 550 | 0.002744 | 0.004000 | 0.524 |
| wf2 | 20 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 550 | 0.031116 | 0.030341 | 0.616 |
| wf2 | 20 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 550 | 0.010384 | 0.016000 | 0.573 |
| wf2 | 20 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 550 | 0.010384 | 0.016000 | 0.573 |
| wf2 | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 550 | -0.021868 | -0.014949 | 0.427 |
| wf2 | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | -0.011141 | -0.012383 | 0.429 |
| wf2 | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 550 | -0.011141 | -0.012383 | 0.429 |
| wf2 | 20 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 550 | -0.005309 | -0.009400 | 0.447 |
| wf2 | 20 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 550 | -0.001804 | -0.006000 | 0.455 |
| wf2 | 20 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 550 | -0.001804 | -0.006000 | 0.455 |
| wf2 | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 550 | -0.082124 | -0.078571 | 0.287 |
| wf2 | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.053916 | -0.055000 | 0.278 |
| wf2 | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 550 | -0.053916 | -0.055000 | 0.278 |
| wf2 | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 550 | -0.050451 | -0.043636 | 0.329 |
| wf2 | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 550 | -0.040310 | -0.032000 | 0.329 |
| wf2 | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 550 | -0.040310 | -0.032000 | 0.329 |
| wf2 | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 550 | -0.058481 | -0.058010 | 0.280 |
| wf2 | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 550 | -0.047410 | -0.046000 | 0.258 |
| wf2 | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 550 | -0.047410 | -0.046000 | 0.258 |
| wf2 | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 550 | -0.055279 | -0.043635 | 0.356 |
| wf2 | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.045861 | -0.041000 | 0.307 |
| wf2 | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 550 | -0.045861 | -0.041000 | 0.307 |
| wf2 | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 550 | -0.071284 | -0.059034 | 0.265 |
| wf2 | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 550 | -0.040733 | -0.034000 | 0.304 |
| wf2 | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 550 | -0.040733 | -0.034000 | 0.304 |
| wf2 | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 550 | -0.104504 | -0.096556 | 0.200 |
| wf2 | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.053452 | -0.052042 | 0.265 |
| wf2 | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 550 | -0.053452 | -0.052042 | 0.265 |
| wf2 | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 550 | 0.004516 | 0.004158 | 0.525 |
| wf2 | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | 0.008603 | 0.014000 | 0.576 |
| wf2 | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | 0.008603 | 0.014000 | 0.576 |
| wf2 | 20 | B | ridge | contribution_of__cross_security | spearman | 550 | -0.004029 | -0.008310 | 0.456 |
| wf2 | 20 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 550 | -0.001453 | 0.000000 | 0.456 |
| wf2 | 20 | B | ridge | contribution_of__cross_security | top10_mean_target | 550 | -0.001453 | 0.000000 | 0.456 |
| wf2 | 20 | B | ridge | contribution_of__past_returns | spearman | 550 | 0.000009 | -0.000918 | 0.493 |
| wf2 | 20 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 550 | -0.000908 | -0.000000 | 0.485 |
| wf2 | 20 | B | ridge | contribution_of__past_returns | top10_mean_target | 550 | -0.000908 | -0.000000 | 0.485 |
| wf2 | 20 | B | ridge | contribution_of__pit_liquidity | spearman | 550 | 0.008748 | 0.014790 | 0.611 |
| wf2 | 20 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | 0.011638 | 0.012245 | 0.575 |
| wf2 | 20 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 550 | 0.011638 | 0.012245 | 0.575 |
| wf2 | 20 | B | ridge | contribution_of__risk_control | spearman | 550 | -0.000824 | -0.001369 | 0.473 |
| wf2 | 20 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 550 | 0.000109 | 0.000000 | 0.225 |
| wf2 | 20 | B | ridge | contribution_of__risk_control | top10_mean_target | 550 | 0.000109 | 0.000000 | 0.225 |
| wf2 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 550 | -0.015810 | -0.016687 | 0.427 |
| wf2 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 550 | -0.004586 | 0.001250 | 0.504 |
| wf2 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 550 | -0.005951 | 0.001732 | 0.500 |
| wf2 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | -0.022364 | 0.000000 | 0.284 |
| wf2 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | -0.022364 | 0.000000 | 0.284 |
| wf2 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 550 | -0.022364 | 0.000000 | 0.284 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 550 | -0.008166 | -0.002563 | 0.482 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 550 | 0.000038 | 0.000040 | 0.502 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 550 | 0.001759 | 0.000000 | 0.500 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 550 | 0.002567 | 0.000000 | 0.498 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 550 | -0.010364 | 0.000000 | 0.316 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 550 | -0.010364 | 0.000000 | 0.316 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 550 | -0.010364 | 0.000000 | 0.316 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 550 | 0.005739 | 0.001317 | 0.509 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 550 | 0.000438 | -0.000114 | 0.495 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 550 | -0.000787 | 0.002564 | 0.505 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 550 | -0.001212 | 0.003581 | 0.504 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 550 | 0.012000 | 0.000000 | 0.349 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 550 | 0.012000 | 0.000000 | 0.349 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 550 | 0.012000 | 0.000000 | 0.349 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 550 | -0.006284 | -0.006029 | 0.465 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 550 | -0.002474 | -0.001834 | 0.447 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 550 | -0.010522 | -0.002532 | 0.484 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 550 | -0.014599 | -0.003523 | 0.482 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | 0.011455 | 0.000000 | 0.376 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 550 | 0.011455 | 0.000000 | 0.376 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 550 | 0.011455 | 0.000000 | 0.376 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 550 | -0.011414 | -0.007861 | 0.447 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 550 | -0.001306 | -0.001405 | 0.460 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 550 | 0.004860 | 0.002671 | 0.511 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 550 | 0.006503 | 0.003654 | 0.509 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 550 | 0.000545 | 0.000000 | 0.293 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 550 | 0.000545 | 0.000000 | 0.293 |
| wf2 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 550 | 0.000545 | 0.000000 | 0.293 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 550 | -0.023904 | -0.025499 | 0.365 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 550 | -0.005586 | -0.005998 | 0.347 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 550 | -0.049692 | -0.047368 | 0.305 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 550 | -0.068725 | -0.066242 | 0.304 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.048000 | -0.100000 | 0.189 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 550 | -0.048000 | -0.100000 | 0.189 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 550 | -0.048000 | -0.100000 | 0.189 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 550 | -0.046511 | -0.044949 | 0.244 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 550 | -0.009049 | -0.008673 | 0.193 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 550 | -0.052990 | -0.051282 | 0.238 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 550 | -0.073594 | -0.070357 | 0.238 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 550 | -0.064000 | -0.100000 | 0.129 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 550 | -0.064000 | -0.100000 | 0.129 |
| wf2 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 550 | -0.064000 | -0.100000 | 0.129 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 550 | -0.039748 | -0.037466 | 0.289 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 550 | -0.005654 | -0.004669 | 0.289 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 550 | -0.037385 | -0.035897 | 0.291 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 550 | -0.051645 | -0.050128 | 0.289 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 550 | -0.060727 | -0.100000 | 0.142 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 550 | -0.060727 | -0.100000 | 0.142 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 550 | -0.060727 | -0.100000 | 0.142 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 550 | -0.037460 | -0.035017 | 0.311 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 550 | -0.008693 | -0.007547 | 0.262 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 550 | -0.054521 | -0.050000 | 0.273 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 550 | -0.075665 | -0.069123 | 0.269 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.051091 | 0.000000 | 0.187 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 550 | -0.051091 | 0.000000 | 0.187 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 550 | -0.051091 | 0.000000 | 0.187 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 550 | -0.046314 | -0.041736 | 0.256 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 550 | -0.009038 | -0.008519 | 0.247 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 550 | -0.052296 | -0.046154 | 0.235 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 550 | -0.072706 | -0.064450 | 0.238 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 550 | -0.056909 | -0.100000 | 0.156 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 550 | -0.056909 | -0.100000 | 0.156 |
| wf2 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 550 | -0.056909 | -0.100000 | 0.156 |
| wf2 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 550 | -0.061868 | -0.052113 | 0.229 |
| wf2 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 550 | -0.013986 | -0.014469 | 0.176 |
| wf2 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 550 | -0.086223 | -0.080516 | 0.209 |
| wf2 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 550 | -0.119641 | -0.112790 | 0.209 |
| wf2 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.063818 | -0.100000 | 0.187 |
| wf2 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 550 | -0.063818 | -0.100000 | 0.187 |
| wf2 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 550 | -0.063818 | -0.100000 | 0.187 |
| wf2 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 550 | 0.010695 | 0.004307 | 0.538 |
| wf2 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 550 | 0.015429 | 0.012989 | 0.536 |
| wf2 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 550 | 0.021709 | 0.018209 | 0.536 |
| wf2 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | -0.003273 | 0.000000 | 0.336 |
| wf2 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | -0.003273 | 0.000000 | 0.336 |
| wf2 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 550 | -0.003273 | 0.000000 | 0.336 |
| wf2 | 20 | C | ridge | contribution_of__cross_security | average_precision | 550 | 0.000140 | 0.000424 | 0.507 |
| wf2 | 20 | C | ridge | contribution_of__cross_security | log_loss | 550 | 0.000420 | 0.000160 | 0.511 |
| wf2 | 20 | C | ridge | contribution_of__cross_security | roc_auc | 550 | 0.001131 | 0.002564 | 0.518 |
| wf2 | 20 | C | ridge | contribution_of__cross_security | spearman | 550 | 0.001624 | 0.003581 | 0.509 |
| wf2 | 20 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 550 | -0.010000 | 0.000000 | 0.227 |
| wf2 | 20 | C | ridge | contribution_of__cross_security | top10_mean_target | 550 | -0.010000 | 0.000000 | 0.227 |
| wf2 | 20 | C | ridge | contribution_of__cross_security | top10_precision | 550 | -0.010000 | 0.000000 | 0.227 |
| wf2 | 20 | C | ridge | contribution_of__past_returns | average_precision | 550 | 0.012845 | 0.002971 | 0.533 |
| wf2 | 20 | C | ridge | contribution_of__past_returns | log_loss | 550 | -0.000180 | 0.000050 | 0.500 |
| wf2 | 20 | C | ridge | contribution_of__past_returns | roc_auc | 550 | -0.005337 | -0.002564 | 0.469 |
| wf2 | 20 | C | ridge | contribution_of__past_returns | spearman | 550 | -0.007321 | -0.003581 | 0.464 |
| wf2 | 20 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 550 | -0.002727 | 0.000000 | 0.298 |
| wf2 | 20 | C | ridge | contribution_of__past_returns | top10_mean_target | 550 | -0.002727 | 0.000000 | 0.298 |
| wf2 | 20 | C | ridge | contribution_of__past_returns | top10_precision | 550 | -0.002727 | 0.000000 | 0.298 |
| wf2 | 20 | C | ridge | contribution_of__pit_liquidity | average_precision | 550 | -0.000981 | -0.000486 | 0.476 |
| wf2 | 20 | C | ridge | contribution_of__pit_liquidity | log_loss | 550 | -0.000180 | -0.000140 | 0.451 |
| wf2 | 20 | C | ridge | contribution_of__pit_liquidity | roc_auc | 550 | -0.000845 | 0.000000 | 0.455 |
| wf2 | 20 | C | ridge | contribution_of__pit_liquidity | spearman | 550 | -0.001160 | 0.000000 | 0.438 |
| wf2 | 20 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | 0.001455 | 0.000000 | 0.071 |
| wf2 | 20 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 550 | 0.001455 | 0.000000 | 0.071 |
| wf2 | 20 | C | ridge | contribution_of__pit_liquidity | top10_precision | 550 | 0.001455 | 0.000000 | 0.071 |
| wf2 | 20 | C | ridge | contribution_of__risk_control | average_precision | 550 | 0.007529 | 0.006108 | 0.529 |
| wf2 | 20 | C | ridge | contribution_of__risk_control | log_loss | 550 | 0.001003 | 0.000394 | 0.504 |
| wf2 | 20 | C | ridge | contribution_of__risk_control | roc_auc | 550 | 0.015564 | 0.010256 | 0.536 |
| wf2 | 20 | C | ridge | contribution_of__risk_control | spearman | 550 | 0.021512 | 0.014322 | 0.536 |
| wf2 | 20 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 550 | -0.000364 | 0.000000 | 0.333 |
| wf2 | 20 | C | ridge | contribution_of__risk_control | top10_mean_target | 550 | -0.000364 | 0.000000 | 0.333 |
| wf2 | 20 | C | ridge | contribution_of__risk_control | top10_precision | 550 | -0.000364 | 0.000000 | 0.333 |
| wf2 | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 550 | -0.065552 | -0.058727 | 0.391 |
| wf2 | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | -0.006605 | -0.008077 | 0.435 |
| wf2 | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | -0.006605 | -0.008077 | 0.435 |
| wf2 | 60 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 550 | -0.030189 | -0.021872 | 0.447 |
| wf2 | 60 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 550 | 0.002043 | 0.001679 | 0.522 |
| wf2 | 60 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 550 | 0.002043 | 0.001679 | 0.522 |
| wf2 | 60 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 550 | 0.015653 | 0.018217 | 0.575 |
| wf2 | 60 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 550 | 0.001791 | 0.000165 | 0.511 |
| wf2 | 60 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 550 | 0.001791 | 0.000165 | 0.511 |
| wf2 | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 550 | -0.020739 | -0.019518 | 0.433 |
| wf2 | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | -0.004203 | -0.004930 | 0.445 |
| wf2 | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 550 | -0.004203 | -0.004930 | 0.445 |
| wf2 | 60 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 550 | -0.014004 | -0.013122 | 0.453 |
| wf2 | 60 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 550 | -0.001869 | -0.000475 | 0.484 |
| wf2 | 60 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 550 | -0.001869 | -0.000475 | 0.485 |
| wf2 | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 550 | -0.066826 | -0.062809 | 0.287 |
| wf2 | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.013456 | -0.013072 | 0.309 |
| wf2 | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 550 | -0.013456 | -0.013072 | 0.309 |
| wf2 | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 550 | -0.081657 | -0.066441 | 0.260 |
| wf2 | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 550 | -0.018552 | -0.017653 | 0.302 |
| wf2 | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 550 | -0.018552 | -0.017653 | 0.304 |
| wf2 | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 550 | -0.064897 | -0.057857 | 0.304 |
| wf2 | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 550 | -0.009980 | -0.007702 | 0.393 |
| wf2 | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 550 | -0.009980 | -0.007702 | 0.393 |
| wf2 | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 550 | -0.073705 | -0.074974 | 0.293 |
| wf2 | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.017278 | -0.017767 | 0.282 |
| wf2 | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 550 | -0.017278 | -0.017767 | 0.282 |
| wf2 | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 550 | -0.086491 | -0.087943 | 0.229 |
| wf2 | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 550 | -0.014777 | -0.012820 | 0.322 |
| wf2 | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 550 | -0.014777 | -0.012820 | 0.322 |
| wf2 | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 550 | -0.094408 | -0.089835 | 0.255 |
| wf2 | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.021556 | -0.019417 | 0.236 |
| wf2 | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 550 | -0.021556 | -0.019417 | 0.236 |
| wf2 | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 550 | -0.001813 | 0.014139 | 0.553 |
| wf2 | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | 0.004610 | 0.004590 | 0.571 |
| wf2 | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | 0.004610 | 0.004590 | 0.571 |
| wf2 | 60 | A | ridge | contribution_of__cross_security | spearman | 550 | -0.003952 | 0.005357 | 0.535 |
| wf2 | 60 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 550 | 0.004242 | 0.000000 | 0.498 |
| wf2 | 60 | A | ridge | contribution_of__cross_security | top10_mean_target | 550 | 0.004242 | 0.000000 | 0.500 |
| wf2 | 60 | A | ridge | contribution_of__past_returns | spearman | 550 | -0.013161 | -0.009847 | 0.469 |
| wf2 | 60 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 550 | -0.002070 | -0.000914 | 0.467 |
| wf2 | 60 | A | ridge | contribution_of__past_returns | top10_mean_target | 550 | -0.002070 | -0.000914 | 0.467 |
| wf2 | 60 | A | ridge | contribution_of__pit_liquidity | spearman | 550 | 0.006176 | 0.003673 | 0.540 |
| wf2 | 60 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | 0.002052 | 0.000000 | 0.507 |
| wf2 | 60 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 550 | 0.002052 | 0.000000 | 0.511 |
| wf2 | 60 | A | ridge | contribution_of__risk_control | spearman | 550 | -0.000901 | -0.001221 | 0.418 |
| wf2 | 60 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 550 | 0.000253 | 0.000000 | 0.138 |
| wf2 | 60 | A | ridge | contribution_of__risk_control | top10_mean_target | 550 | 0.000253 | 0.000000 | 0.138 |
| wf2 | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 550 | -0.055492 | -0.046559 | 0.404 |
| wf2 | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | -0.008590 | -0.010000 | 0.467 |
| wf2 | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | -0.008590 | -0.010000 | 0.467 |
| wf2 | 60 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 550 | -0.024163 | -0.022992 | 0.436 |
| wf2 | 60 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 550 | 0.004837 | 0.006122 | 0.527 |
| wf2 | 60 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 550 | 0.004837 | 0.006122 | 0.527 |
| wf2 | 60 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 550 | 0.035637 | 0.035053 | 0.649 |
| wf2 | 60 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 550 | 0.011643 | 0.008000 | 0.538 |
| wf2 | 60 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 550 | 0.011643 | 0.008000 | 0.538 |
| wf2 | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 550 | -0.015440 | -0.016726 | 0.442 |
| wf2 | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | -0.000519 | -0.001000 | 0.487 |
| wf2 | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 550 | -0.000519 | -0.001000 | 0.487 |
| wf2 | 60 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 550 | 0.007693 | 0.009898 | 0.549 |
| wf2 | 60 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 550 | -0.000672 | -0.002000 | 0.482 |
| wf2 | 60 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 550 | -0.000672 | -0.002000 | 0.482 |
| wf2 | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 550 | -0.060130 | -0.047218 | 0.338 |
| wf2 | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.031543 | -0.031625 | 0.340 |
| wf2 | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 550 | -0.031543 | -0.031625 | 0.340 |
| wf2 | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 550 | -0.086348 | -0.076966 | 0.225 |
| wf2 | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 550 | -0.065052 | -0.060612 | 0.245 |
| wf2 | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 550 | -0.065052 | -0.060612 | 0.245 |
| wf2 | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 550 | -0.063668 | -0.055946 | 0.316 |
| wf2 | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 550 | -0.034011 | -0.038776 | 0.293 |
| wf2 | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 550 | -0.034011 | -0.038776 | 0.293 |
| wf2 | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 550 | -0.055959 | -0.046809 | 0.342 |
| wf2 | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.040005 | -0.037000 | 0.325 |
| wf2 | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 550 | -0.040005 | -0.037000 | 0.325 |
| wf2 | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 550 | -0.079601 | -0.072831 | 0.235 |
| wf2 | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 550 | -0.035642 | -0.033667 | 0.336 |
| wf2 | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 550 | -0.035642 | -0.033667 | 0.336 |
| wf2 | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 550 | -0.084803 | -0.073115 | 0.244 |
| wf2 | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.050962 | -0.042000 | 0.282 |
| wf2 | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 550 | -0.050962 | -0.042000 | 0.282 |
| wf2 | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 550 | -0.003076 | -0.000510 | 0.498 |
| wf2 | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | 0.007040 | 0.008000 | 0.544 |
| wf2 | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | 0.007040 | 0.008000 | 0.544 |
| wf2 | 60 | B | ridge | contribution_of__cross_security | spearman | 550 | -0.010821 | -0.002455 | 0.487 |
| wf2 | 60 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 550 | -0.005366 | -0.007125 | 0.436 |
| wf2 | 60 | B | ridge | contribution_of__cross_security | top10_mean_target | 550 | -0.005366 | -0.007125 | 0.436 |
| wf2 | 60 | B | ridge | contribution_of__past_returns | spearman | 550 | -0.018358 | -0.014831 | 0.420 |
| wf2 | 60 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 550 | -0.007136 | -0.008163 | 0.447 |
| wf2 | 60 | B | ridge | contribution_of__past_returns | top10_mean_target | 550 | -0.007136 | -0.008163 | 0.447 |
| wf2 | 60 | B | ridge | contribution_of__pit_liquidity | spearman | 550 | 0.010719 | 0.004082 | 0.524 |
| wf2 | 60 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | 0.011589 | 0.008000 | 0.560 |
| wf2 | 60 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 550 | 0.011589 | 0.008000 | 0.560 |
| wf2 | 60 | B | ridge | contribution_of__risk_control | spearman | 550 | -0.004221 | -0.004439 | 0.409 |
| wf2 | 60 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 550 | 0.000906 | 0.000000 | 0.307 |
| wf2 | 60 | B | ridge | contribution_of__risk_control | top10_mean_target | 550 | 0.000906 | 0.000000 | 0.307 |
| wf2 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 550 | -0.035855 | -0.032854 | 0.371 |
| wf2 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 550 | -0.035929 | -0.048043 | 0.367 |
| wf2 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 550 | -0.049540 | -0.066868 | 0.365 |
| wf2 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | -0.050000 | 0.000000 | 0.265 |
| wf2 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | -0.050000 | 0.000000 | 0.265 |
| wf2 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 550 | -0.050000 | 0.000000 | 0.265 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 550 | -0.004494 | -0.007887 | 0.424 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 550 | -0.001835 | -0.002154 | 0.447 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 550 | -0.008582 | -0.013701 | 0.429 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 550 | -0.011878 | -0.018898 | 0.427 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 550 | -0.001455 | 0.000000 | 0.324 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 550 | -0.001455 | 0.000000 | 0.324 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 550 | -0.001455 | 0.000000 | 0.324 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 550 | -0.011311 | -0.006456 | 0.435 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 550 | -0.000854 | -0.001007 | 0.478 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 550 | -0.007393 | -0.005196 | 0.451 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 550 | -0.010317 | -0.007281 | 0.447 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 550 | 0.004727 | 0.000000 | 0.316 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 550 | 0.004727 | 0.000000 | 0.316 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 550 | 0.004727 | 0.000000 | 0.316 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 550 | -0.018617 | -0.012112 | 0.420 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 550 | -0.009456 | -0.007504 | 0.378 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 550 | -0.034489 | -0.032006 | 0.375 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 550 | -0.047613 | -0.045213 | 0.373 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | -0.041091 | 0.000000 | 0.209 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 550 | -0.041091 | 0.000000 | 0.209 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 550 | -0.041091 | 0.000000 | 0.209 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 550 | -0.009315 | -0.002000 | 0.484 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 550 | -0.004072 | -0.004220 | 0.411 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 550 | -0.006494 | -0.007692 | 0.451 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 550 | -0.009153 | -0.010742 | 0.440 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 550 | 0.004909 | 0.000000 | 0.315 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 550 | 0.004909 | 0.000000 | 0.315 |
| wf2 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 550 | 0.004909 | 0.000000 | 0.315 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 550 | -0.040824 | -0.041094 | 0.278 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 550 | -0.019121 | -0.019388 | 0.264 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 550 | -0.067643 | -0.064288 | 0.240 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 550 | -0.093601 | -0.088797 | 0.242 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.072000 | -0.100000 | 0.125 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 550 | -0.072000 | -0.100000 | 0.125 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 550 | -0.072000 | -0.100000 | 0.125 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 550 | -0.067162 | -0.056310 | 0.173 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 550 | -0.017284 | -0.016635 | 0.144 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 550 | -0.054861 | -0.048718 | 0.218 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 550 | -0.076410 | -0.068033 | 0.216 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 550 | -0.079636 | -0.100000 | 0.104 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 550 | -0.079636 | -0.100000 | 0.104 |
| wf2 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 550 | -0.079636 | -0.100000 | 0.104 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 550 | -0.039302 | -0.034339 | 0.264 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 550 | -0.009894 | -0.008973 | 0.240 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 550 | -0.042836 | -0.036538 | 0.251 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 550 | -0.059724 | -0.051020 | 0.251 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 550 | -0.052364 | 0.000000 | 0.116 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 550 | -0.052364 | 0.000000 | 0.116 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 550 | -0.052364 | 0.000000 | 0.116 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 550 | -0.056661 | -0.047428 | 0.269 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 550 | -0.019528 | -0.019226 | 0.209 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 550 | -0.076764 | -0.069338 | 0.220 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 550 | -0.106627 | -0.096675 | 0.220 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.076909 | -0.100000 | 0.144 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 550 | -0.076909 | -0.100000 | 0.144 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 550 | -0.076909 | -0.100000 | 0.144 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 550 | -0.060889 | -0.051793 | 0.205 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 550 | -0.015119 | -0.014020 | 0.173 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 550 | -0.061082 | -0.053846 | 0.202 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 550 | -0.084822 | -0.075192 | 0.200 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 550 | -0.059091 | -0.100000 | 0.185 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 550 | -0.059091 | -0.100000 | 0.185 |
| wf2 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 550 | -0.059091 | -0.100000 | 0.185 |
| wf2 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 550 | -0.052900 | -0.044852 | 0.236 |
| wf2 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 550 | -0.021781 | -0.020610 | 0.162 |
| wf2 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 550 | -0.069650 | -0.061538 | 0.202 |
| wf2 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 550 | -0.097091 | -0.085937 | 0.204 |
| wf2 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 550 | -0.066727 | -0.100000 | 0.176 |
| wf2 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 550 | -0.066727 | -0.100000 | 0.176 |
| wf2 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 550 | -0.066727 | -0.100000 | 0.176 |
| wf2 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 550 | -0.020736 | -0.015903 | 0.402 |
| wf2 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 550 | -0.015098 | -0.016441 | 0.396 |
| wf2 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 550 | -0.020876 | -0.022361 | 0.396 |
| wf2 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 550 | -0.033636 | 0.000000 | 0.258 |
| wf2 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 550 | -0.033636 | 0.000000 | 0.258 |
| wf2 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 550 | -0.033636 | 0.000000 | 0.258 |
| wf2 | 60 | C | ridge | contribution_of__cross_security | average_precision | 550 | 0.001356 | -0.001549 | 0.482 |
| wf2 | 60 | C | ridge | contribution_of__cross_security | log_loss | 550 | -0.001167 | -0.002121 | 0.433 |
| wf2 | 60 | C | ridge | contribution_of__cross_security | roc_auc | 550 | -0.005806 | -0.005556 | 0.447 |
| wf2 | 60 | C | ridge | contribution_of__cross_security | spearman | 550 | -0.008168 | -0.007454 | 0.444 |
| wf2 | 60 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 550 | -0.015636 | 0.000000 | 0.220 |
| wf2 | 60 | C | ridge | contribution_of__cross_security | top10_mean_target | 550 | -0.015636 | 0.000000 | 0.220 |
| wf2 | 60 | C | ridge | contribution_of__cross_security | top10_precision | 550 | -0.015636 | 0.000000 | 0.220 |
| wf2 | 60 | C | ridge | contribution_of__past_returns | average_precision | 550 | 0.001795 | -0.004670 | 0.427 |
| wf2 | 60 | C | ridge | contribution_of__past_returns | log_loss | 550 | -0.002415 | -0.003051 | 0.360 |
| wf2 | 60 | C | ridge | contribution_of__past_returns | roc_auc | 550 | -0.010830 | -0.010256 | 0.385 |
| wf2 | 60 | C | ridge | contribution_of__past_returns | spearman | 550 | -0.014964 | -0.014322 | 0.376 |
| wf2 | 60 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 550 | -0.032364 | 0.000000 | 0.162 |
| wf2 | 60 | C | ridge | contribution_of__past_returns | top10_mean_target | 550 | -0.032364 | 0.000000 | 0.162 |
| wf2 | 60 | C | ridge | contribution_of__past_returns | top10_precision | 550 | -0.032364 | 0.000000 | 0.162 |
| wf2 | 60 | C | ridge | contribution_of__pit_liquidity | average_precision | 550 | -0.005265 | -0.003288 | 0.385 |
| wf2 | 60 | C | ridge | contribution_of__pit_liquidity | log_loss | 550 | -0.000588 | -0.000413 | 0.442 |
| wf2 | 60 | C | ridge | contribution_of__pit_liquidity | roc_auc | 550 | -0.004849 | -0.002778 | 0.405 |
| wf2 | 60 | C | ridge | contribution_of__pit_liquidity | spearman | 550 | -0.006764 | -0.003780 | 0.393 |
| wf2 | 60 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 550 | -0.005455 | 0.000000 | 0.087 |
| wf2 | 60 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 550 | -0.005455 | 0.000000 | 0.087 |
| wf2 | 60 | C | ridge | contribution_of__pit_liquidity | top10_precision | 550 | -0.005455 | 0.000000 | 0.087 |
| wf2 | 60 | C | ridge | contribution_of__risk_control | average_precision | 550 | -0.005114 | -0.001725 | 0.485 |
| wf2 | 60 | C | ridge | contribution_of__risk_control | log_loss | 550 | -0.001998 | -0.002554 | 0.435 |
| wf2 | 60 | C | ridge | contribution_of__risk_control | roc_auc | 550 | -0.004570 | -0.006528 | 0.453 |
| wf2 | 60 | C | ridge | contribution_of__risk_control | spearman | 550 | -0.006347 | -0.008924 | 0.451 |
| wf2 | 60 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 550 | -0.019455 | 0.000000 | 0.307 |
| wf2 | 60 | C | ridge | contribution_of__risk_control | top10_mean_target | 550 | -0.019455 | 0.000000 | 0.307 |
| wf2 | 60 | C | ridge | contribution_of__risk_control | top10_precision | 550 | -0.019455 | 0.000000 | 0.307 |
| wf3 | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 410 | -0.020201 | -0.016320 | 0.454 |
| wf3 | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | -0.001828 | -0.001779 | 0.444 |
| wf3 | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | -0.001828 | -0.001779 | 0.444 |
| wf3 | 5 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 410 | 0.009209 | 0.010079 | 0.532 |
| wf3 | 5 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 410 | 0.002086 | 0.000960 | 0.541 |
| wf3 | 5 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 410 | 0.002086 | 0.000960 | 0.541 |
| wf3 | 5 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 410 | -0.019990 | -0.005979 | 0.480 |
| wf3 | 5 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 410 | -0.001100 | -0.001548 | 0.444 |
| wf3 | 5 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 410 | -0.001100 | -0.001548 | 0.444 |
| wf3 | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 410 | 0.000636 | -0.000867 | 0.495 |
| wf3 | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.000689 | 0.000537 | 0.539 |
| wf3 | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.000689 | 0.000537 | 0.541 |
| wf3 | 5 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 410 | -0.001186 | 0.000284 | 0.505 |
| wf3 | 5 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 410 | -0.001000 | -0.000322 | 0.461 |
| wf3 | 5 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 410 | -0.001000 | -0.000322 | 0.461 |
| wf3 | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 410 | -0.111084 | -0.080253 | 0.293 |
| wf3 | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.007454 | -0.005413 | 0.317 |
| wf3 | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 410 | -0.007454 | -0.005413 | 0.317 |
| wf3 | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 410 | -0.079864 | -0.061061 | 0.359 |
| wf3 | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 410 | -0.006859 | -0.003598 | 0.346 |
| wf3 | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 410 | -0.006859 | -0.003598 | 0.346 |
| wf3 | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 410 | -0.062518 | -0.062879 | 0.276 |
| wf3 | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 410 | -0.006172 | -0.005185 | 0.273 |
| wf3 | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 410 | -0.006172 | -0.005185 | 0.273 |
| wf3 | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 410 | -0.114942 | -0.104429 | 0.217 |
| wf3 | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.008657 | -0.006563 | 0.246 |
| wf3 | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 410 | -0.008657 | -0.006563 | 0.246 |
| wf3 | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 410 | -0.101602 | -0.087774 | 0.273 |
| wf3 | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 410 | -0.009069 | -0.007220 | 0.249 |
| wf3 | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 410 | -0.009069 | -0.007220 | 0.249 |
| wf3 | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 410 | -0.093630 | -0.090809 | 0.244 |
| wf3 | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.007697 | -0.006968 | 0.259 |
| wf3 | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 410 | -0.007697 | -0.006968 | 0.259 |
| wf3 | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 410 | -0.013234 | -0.015974 | 0.434 |
| wf3 | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | -0.002161 | -0.002033 | 0.424 |
| wf3 | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | -0.002161 | -0.002033 | 0.424 |
| wf3 | 5 | A | ridge | contribution_of__cross_security | spearman | 410 | -0.005121 | -0.007998 | 0.468 |
| wf3 | 5 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.000246 | 0.000000 | 0.490 |
| wf3 | 5 | A | ridge | contribution_of__cross_security | top10_mean_target | 410 | -0.000246 | 0.000000 | 0.493 |
| wf3 | 5 | A | ridge | contribution_of__past_returns | spearman | 410 | -0.020799 | -0.024423 | 0.361 |
| wf3 | 5 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 410 | -0.001488 | -0.001450 | 0.422 |
| wf3 | 5 | A | ridge | contribution_of__past_returns | top10_mean_target | 410 | -0.001488 | -0.001450 | 0.422 |
| wf3 | 5 | A | ridge | contribution_of__pit_liquidity | spearman | 410 | 0.010029 | 0.011216 | 0.620 |
| wf3 | 5 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.000668 | 0.000000 | 0.512 |
| wf3 | 5 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.000668 | 0.000000 | 0.515 |
| wf3 | 5 | A | ridge | contribution_of__risk_control | spearman | 410 | -0.000279 | 0.000109 | 0.507 |
| wf3 | 5 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 410 | -0.000199 | 0.000000 | 0.117 |
| wf3 | 5 | A | ridge | contribution_of__risk_control | top10_mean_target | 410 | -0.000199 | 0.000000 | 0.122 |
| wf3 | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 410 | -0.013110 | -0.016392 | 0.461 |
| wf3 | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | -0.005246 | 0.001000 | 0.502 |
| wf3 | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | -0.005246 | 0.001000 | 0.502 |
| wf3 | 5 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 410 | 0.002003 | 0.005016 | 0.520 |
| wf3 | 5 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 410 | 0.006278 | 0.008000 | 0.544 |
| wf3 | 5 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 410 | 0.006278 | 0.008000 | 0.544 |
| wf3 | 5 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 410 | -0.015288 | -0.014853 | 0.432 |
| wf3 | 5 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 410 | -0.006897 | -0.006000 | 0.454 |
| wf3 | 5 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 410 | -0.006897 | -0.006000 | 0.454 |
| wf3 | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 410 | 0.003142 | 0.001110 | 0.507 |
| wf3 | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | -0.002628 | -0.004000 | 0.449 |
| wf3 | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 410 | -0.002628 | -0.004000 | 0.449 |
| wf3 | 5 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 410 | -0.003181 | -0.003947 | 0.495 |
| wf3 | 5 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 410 | -0.002735 | -0.002000 | 0.463 |
| wf3 | 5 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 410 | -0.002735 | -0.002000 | 0.463 |
| wf3 | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 410 | -0.110826 | -0.094946 | 0.244 |
| wf3 | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.053620 | -0.046000 | 0.293 |
| wf3 | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 410 | -0.053620 | -0.046000 | 0.293 |
| wf3 | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 410 | -0.091270 | -0.069205 | 0.295 |
| wf3 | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 410 | -0.048064 | -0.038000 | 0.295 |
| wf3 | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 410 | -0.048064 | -0.038000 | 0.295 |
| wf3 | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 410 | -0.054927 | -0.049546 | 0.324 |
| wf3 | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 410 | -0.040869 | -0.038000 | 0.288 |
| wf3 | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 410 | -0.040869 | -0.038000 | 0.288 |
| wf3 | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 410 | -0.118297 | -0.105949 | 0.241 |
| wf3 | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.060772 | -0.048000 | 0.266 |
| wf3 | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 410 | -0.060772 | -0.048000 | 0.266 |
| wf3 | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 410 | -0.108714 | -0.097715 | 0.261 |
| wf3 | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 410 | -0.051910 | -0.046000 | 0.288 |
| wf3 | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 410 | -0.051910 | -0.046000 | 0.288 |
| wf3 | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 410 | -0.102036 | -0.093916 | 0.188 |
| wf3 | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.051166 | -0.050510 | 0.268 |
| wf3 | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 410 | -0.051166 | -0.050510 | 0.268 |
| wf3 | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.005327 | 0.011688 | 0.529 |
| wf3 | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | -0.003645 | -0.004000 | 0.478 |
| wf3 | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | -0.003645 | -0.004000 | 0.478 |
| wf3 | 5 | B | ridge | contribution_of__cross_security | spearman | 410 | 0.005453 | 0.003583 | 0.546 |
| wf3 | 5 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 410 | 0.003322 | 0.000000 | 0.429 |
| wf3 | 5 | B | ridge | contribution_of__cross_security | top10_mean_target | 410 | 0.003322 | 0.000000 | 0.429 |
| wf3 | 5 | B | ridge | contribution_of__past_returns | spearman | 410 | -0.007870 | -0.008562 | 0.454 |
| wf3 | 5 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 410 | -0.007694 | -0.006000 | 0.444 |
| wf3 | 5 | B | ridge | contribution_of__past_returns | top10_mean_target | 410 | -0.007694 | -0.006000 | 0.444 |
| wf3 | 5 | B | ridge | contribution_of__pit_liquidity | spearman | 410 | 0.013660 | 0.013367 | 0.585 |
| wf3 | 5 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.002446 | 0.000000 | 0.488 |
| wf3 | 5 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.002446 | 0.000000 | 0.488 |
| wf3 | 5 | B | ridge | contribution_of__risk_control | spearman | 410 | 0.005536 | 0.006208 | 0.556 |
| wf3 | 5 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 410 | -0.000287 | 0.000000 | 0.446 |
| wf3 | 5 | B | ridge | contribution_of__risk_control | top10_mean_target | 410 | -0.000287 | 0.000000 | 0.446 |
| wf3 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 410 | 0.001925 | 0.004126 | 0.517 |
| wf3 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 410 | 0.025319 | 0.015841 | 0.563 |
| wf3 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.034700 | 0.021716 | 0.561 |
| wf3 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.005610 | 0.000000 | 0.334 |
| wf3 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.005610 | 0.000000 | 0.334 |
| wf3 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 410 | 0.005610 | 0.000000 | 0.334 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 410 | 0.010955 | 0.005302 | 0.546 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 410 | 0.001190 | 0.001068 | 0.556 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 410 | 0.008864 | 0.005852 | 0.539 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 410 | 0.011946 | 0.008005 | 0.539 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 410 | 0.012927 | 0.000000 | 0.315 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 410 | 0.012927 | 0.000000 | 0.315 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 410 | 0.012927 | 0.000000 | 0.315 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 410 | 0.003696 | 0.000096 | 0.500 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 410 | 0.000682 | 0.000109 | 0.502 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 410 | 0.004137 | 0.002963 | 0.522 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 410 | 0.005726 | 0.004057 | 0.517 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 410 | 0.008537 | 0.000000 | 0.310 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 410 | 0.008537 | 0.000000 | 0.310 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 410 | 0.008537 | 0.000000 | 0.310 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 410 | 0.004139 | 0.001971 | 0.546 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 410 | -0.000245 | 0.000173 | 0.507 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 410 | -0.000038 | -0.000000 | 0.495 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 410 | -0.000074 | 0.000000 | 0.488 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.005854 | 0.000000 | 0.261 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.005854 | 0.000000 | 0.261 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 410 | 0.005854 | 0.000000 | 0.261 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 410 | -0.000249 | -0.000080 | 0.500 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 410 | 0.000786 | 0.000385 | 0.507 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 410 | 0.003166 | 0.000000 | 0.500 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 410 | 0.004093 | 0.000000 | 0.498 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 410 | -0.003415 | 0.000000 | 0.295 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 410 | -0.003415 | 0.000000 | 0.295 |
| wf3 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 410 | -0.003415 | 0.000000 | 0.295 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 410 | -0.022974 | -0.018696 | 0.385 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 410 | -0.003035 | -0.002231 | 0.395 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 410 | -0.029194 | -0.020767 | 0.366 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 410 | -0.040026 | -0.028852 | 0.366 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.050244 | 0.000000 | 0.205 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 410 | -0.050244 | 0.000000 | 0.205 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 410 | -0.050244 | 0.000000 | 0.205 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 410 | -0.029550 | -0.028175 | 0.317 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 410 | -0.002821 | -0.002843 | 0.410 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 410 | -0.032485 | -0.027778 | 0.305 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 410 | -0.045048 | -0.037825 | 0.305 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 410 | -0.052683 | 0.000000 | 0.159 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 410 | -0.052683 | 0.000000 | 0.159 |
| wf3 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 410 | -0.052683 | 0.000000 | 0.159 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 410 | -0.034123 | -0.028290 | 0.295 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 410 | -0.003580 | -0.003345 | 0.307 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 410 | -0.030665 | -0.028719 | 0.271 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 410 | -0.042070 | -0.039546 | 0.268 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 410 | -0.053171 | 0.000000 | 0.110 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 410 | -0.053171 | 0.000000 | 0.110 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 410 | -0.053171 | 0.000000 | 0.110 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 410 | -0.026905 | -0.020826 | 0.390 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 410 | -0.003174 | -0.002349 | 0.385 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 410 | -0.029996 | -0.016670 | 0.356 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 410 | -0.041228 | -0.022304 | 0.354 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.047073 | 0.000000 | 0.180 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 410 | -0.047073 | 0.000000 | 0.180 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 410 | -0.047073 | 0.000000 | 0.180 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 410 | -0.033916 | -0.027272 | 0.305 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 410 | -0.003652 | -0.003167 | 0.366 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 410 | -0.036959 | -0.033784 | 0.256 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 410 | -0.050983 | -0.046822 | 0.256 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 410 | -0.053171 | -0.100000 | 0.122 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 410 | -0.053171 | -0.100000 | 0.122 |
| wf3 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 410 | -0.053171 | -0.100000 | 0.122 |
| wf3 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 410 | -0.010367 | -0.007377 | 0.451 |
| wf3 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 410 | -0.001123 | -0.000660 | 0.461 |
| wf3 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 410 | -0.026099 | -0.022295 | 0.356 |
| wf3 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 410 | -0.036058 | -0.030969 | 0.351 |
| wf3 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.052195 | 0.000000 | 0.171 |
| wf3 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 410 | -0.052195 | 0.000000 | 0.171 |
| wf3 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 410 | -0.052195 | 0.000000 | 0.171 |
| wf3 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 410 | 0.007754 | 0.003196 | 0.524 |
| wf3 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 410 | 0.031756 | 0.030872 | 0.605 |
| wf3 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.043699 | 0.041830 | 0.605 |
| wf3 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.004634 | 0.000000 | 0.324 |
| wf3 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.004634 | 0.000000 | 0.324 |
| wf3 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 410 | 0.004634 | 0.000000 | 0.324 |
| wf3 | 5 | C | ridge | contribution_of__cross_security | average_precision | 410 | -0.003873 | -0.002943 | 0.466 |
| wf3 | 5 | C | ridge | contribution_of__cross_security | log_loss | 410 | 0.000055 | -0.000295 | 0.476 |
| wf3 | 5 | C | ridge | contribution_of__cross_security | roc_auc | 410 | 0.000146 | -0.001316 | 0.488 |
| wf3 | 5 | C | ridge | contribution_of__cross_security | spearman | 410 | 0.000042 | -0.001851 | 0.485 |
| wf3 | 5 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.000732 | 0.000000 | 0.229 |
| wf3 | 5 | C | ridge | contribution_of__cross_security | top10_mean_target | 410 | -0.000732 | 0.000000 | 0.229 |
| wf3 | 5 | C | ridge | contribution_of__cross_security | top10_precision | 410 | -0.000732 | 0.000000 | 0.229 |
| wf3 | 5 | C | ridge | contribution_of__past_returns | average_precision | 410 | 0.000757 | -0.001632 | 0.451 |
| wf3 | 5 | C | ridge | contribution_of__past_returns | log_loss | 410 | -0.000232 | -0.000249 | 0.429 |
| wf3 | 5 | C | ridge | contribution_of__past_returns | roc_auc | 410 | -0.000835 | -0.000000 | 0.454 |
| wf3 | 5 | C | ridge | contribution_of__past_returns | spearman | 410 | -0.001116 | 0.000000 | 0.444 |
| wf3 | 5 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 410 | -0.004390 | 0.000000 | 0.115 |
| wf3 | 5 | C | ridge | contribution_of__past_returns | top10_mean_target | 410 | -0.004390 | 0.000000 | 0.115 |
| wf3 | 5 | C | ridge | contribution_of__past_returns | top10_precision | 410 | -0.004390 | 0.000000 | 0.115 |
| wf3 | 5 | C | ridge | contribution_of__pit_liquidity | average_precision | 410 | 0.004058 | 0.001624 | 0.576 |
| wf3 | 5 | C | ridge | contribution_of__pit_liquidity | log_loss | 410 | 0.000322 | 0.000363 | 0.622 |
| wf3 | 5 | C | ridge | contribution_of__pit_liquidity | roc_auc | 410 | 0.002355 | 0.002778 | 0.541 |
| wf3 | 5 | C | ridge | contribution_of__pit_liquidity | spearman | 410 | 0.003283 | 0.003853 | 0.534 |
| wf3 | 5 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.003902 | 0.000000 | 0.090 |
| wf3 | 5 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.003902 | 0.000000 | 0.090 |
| wf3 | 5 | C | ridge | contribution_of__pit_liquidity | top10_precision | 410 | 0.003902 | 0.000000 | 0.090 |
| wf3 | 5 | C | ridge | contribution_of__risk_control | average_precision | 410 | 0.008969 | 0.000720 | 0.505 |
| wf3 | 5 | C | ridge | contribution_of__risk_control | log_loss | 410 | 0.004720 | 0.004847 | 0.661 |
| wf3 | 5 | C | ridge | contribution_of__risk_control | roc_auc | 410 | 0.022843 | 0.015841 | 0.566 |
| wf3 | 5 | C | ridge | contribution_of__risk_control | spearman | 410 | 0.031508 | 0.021500 | 0.566 |
| wf3 | 5 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.008780 | 0.000000 | 0.361 |
| wf3 | 5 | C | ridge | contribution_of__risk_control | top10_mean_target | 410 | 0.008780 | 0.000000 | 0.361 |
| wf3 | 5 | C | ridge | contribution_of__risk_control | top10_precision | 410 | 0.008780 | 0.000000 | 0.361 |
| wf3 | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 395 | 0.000402 | 0.021953 | 0.557 |
| wf3 | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 395 | 0.000917 | 0.002201 | 0.542 |
| wf3 | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 395 | 0.000917 | 0.002201 | 0.542 |
| wf3 | 20 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 395 | 0.009232 | 0.013432 | 0.559 |
| wf3 | 20 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 395 | 0.002856 | 0.003977 | 0.562 |
| wf3 | 20 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 395 | 0.002856 | 0.003977 | 0.562 |
| wf3 | 20 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 395 | -0.018784 | -0.026280 | 0.413 |
| wf3 | 20 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 395 | -0.003543 | -0.003134 | 0.435 |
| wf3 | 20 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 395 | -0.003543 | -0.003134 | 0.435 |
| wf3 | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 395 | 0.022705 | 0.009621 | 0.542 |
| wf3 | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 395 | 0.002206 | 0.000969 | 0.522 |
| wf3 | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 395 | 0.002206 | 0.000969 | 0.522 |
| wf3 | 20 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 395 | 0.033156 | 0.029949 | 0.620 |
| wf3 | 20 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 395 | 0.006750 | 0.005063 | 0.618 |
| wf3 | 20 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 395 | 0.006750 | 0.005063 | 0.618 |
| wf3 | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 395 | -0.078236 | -0.055110 | 0.291 |
| wf3 | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 395 | -0.010088 | -0.009735 | 0.354 |
| wf3 | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 395 | -0.010088 | -0.009735 | 0.354 |
| wf3 | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 395 | -0.083480 | -0.074338 | 0.251 |
| wf3 | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 395 | -0.010853 | -0.010044 | 0.273 |
| wf3 | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 395 | -0.010853 | -0.010044 | 0.273 |
| wf3 | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 395 | -0.077193 | -0.083067 | 0.223 |
| wf3 | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 395 | -0.012236 | -0.012006 | 0.286 |
| wf3 | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 395 | -0.012236 | -0.012006 | 0.286 |
| wf3 | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 395 | -0.115635 | -0.098670 | 0.220 |
| wf3 | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 395 | -0.015606 | -0.013069 | 0.258 |
| wf3 | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 395 | -0.015606 | -0.013069 | 0.258 |
| wf3 | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 395 | -0.099041 | -0.097444 | 0.230 |
| wf3 | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 395 | -0.012049 | -0.010447 | 0.284 |
| wf3 | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 395 | -0.012049 | -0.010447 | 0.284 |
| wf3 | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 395 | -0.074398 | -0.063898 | 0.306 |
| wf3 | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 395 | -0.010429 | -0.007980 | 0.339 |
| wf3 | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 395 | -0.010429 | -0.007980 | 0.339 |
| wf3 | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 395 | -0.018403 | -0.025692 | 0.405 |
| wf3 | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 395 | -0.002716 | -0.001391 | 0.481 |
| wf3 | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 395 | -0.002716 | -0.001391 | 0.481 |
| wf3 | 20 | A | ridge | contribution_of__cross_security | spearman | 395 | -0.008566 | -0.011331 | 0.461 |
| wf3 | 20 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 395 | 0.003550 | 0.002242 | 0.570 |
| wf3 | 20 | A | ridge | contribution_of__cross_security | top10_mean_target | 395 | 0.003550 | 0.002242 | 0.570 |
| wf3 | 20 | A | ridge | contribution_of__past_returns | spearman | 395 | -0.038085 | -0.043347 | 0.271 |
| wf3 | 20 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 395 | -0.002767 | -0.001208 | 0.461 |
| wf3 | 20 | A | ridge | contribution_of__past_returns | top10_mean_target | 395 | -0.002767 | -0.001208 | 0.461 |
| wf3 | 20 | A | ridge | contribution_of__pit_liquidity | spearman | 395 | 0.015879 | 0.015665 | 0.663 |
| wf3 | 20 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 395 | 0.001599 | 0.000000 | 0.516 |
| wf3 | 20 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 395 | 0.001599 | 0.000000 | 0.519 |
| wf3 | 20 | A | ridge | contribution_of__risk_control | spearman | 395 | 0.000110 | 0.000347 | 0.527 |
| wf3 | 20 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 395 | 0.000120 | 0.000000 | 0.185 |
| wf3 | 20 | A | ridge | contribution_of__risk_control | top10_mean_target | 395 | 0.000120 | 0.000000 | 0.192 |
| wf3 | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 395 | 0.006083 | 0.044833 | 0.590 |
| wf3 | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 395 | 0.014860 | 0.012245 | 0.552 |
| wf3 | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 395 | 0.014860 | 0.012245 | 0.552 |
| wf3 | 20 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 395 | -0.000413 | 0.000647 | 0.501 |
| wf3 | 20 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 395 | 0.010404 | 0.012000 | 0.582 |
| wf3 | 20 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 395 | 0.010404 | 0.012000 | 0.582 |
| wf3 | 20 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 395 | -0.008614 | -0.007979 | 0.466 |
| wf3 | 20 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 395 | -0.007909 | -0.008000 | 0.415 |
| wf3 | 20 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 395 | -0.007909 | -0.008000 | 0.415 |
| wf3 | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 395 | 0.048121 | 0.036016 | 0.661 |
| wf3 | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 395 | 0.018888 | 0.018000 | 0.592 |
| wf3 | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 395 | 0.018888 | 0.018000 | 0.592 |
| wf3 | 20 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 395 | 0.012302 | 0.007863 | 0.537 |
| wf3 | 20 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 395 | 0.002683 | 0.000000 | 0.478 |
| wf3 | 20 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 395 | 0.002683 | 0.000000 | 0.478 |
| wf3 | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 395 | -0.115469 | -0.091628 | 0.203 |
| wf3 | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 395 | -0.047972 | -0.040000 | 0.316 |
| wf3 | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 395 | -0.047972 | -0.040000 | 0.316 |
| wf3 | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 395 | -0.090029 | -0.081118 | 0.273 |
| wf3 | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 395 | -0.039515 | -0.038000 | 0.306 |
| wf3 | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 395 | -0.039515 | -0.038000 | 0.306 |
| wf3 | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 395 | -0.072543 | -0.078716 | 0.258 |
| wf3 | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 395 | -0.038190 | -0.040000 | 0.263 |
| wf3 | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 395 | -0.038190 | -0.040000 | 0.263 |
| wf3 | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 395 | -0.097850 | -0.075736 | 0.241 |
| wf3 | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 395 | -0.044114 | -0.036000 | 0.284 |
| wf3 | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 395 | -0.044114 | -0.036000 | 0.284 |
| wf3 | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 395 | -0.089419 | -0.085062 | 0.256 |
| wf3 | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 395 | -0.048563 | -0.048000 | 0.261 |
| wf3 | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 395 | -0.048563 | -0.048000 | 0.261 |
| wf3 | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 395 | -0.094931 | -0.100159 | 0.230 |
| wf3 | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 395 | -0.037266 | -0.038000 | 0.327 |
| wf3 | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 395 | -0.037266 | -0.038000 | 0.327 |
| wf3 | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 395 | -0.001250 | 0.003577 | 0.514 |
| wf3 | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 395 | 0.011077 | 0.008000 | 0.539 |
| wf3 | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 395 | 0.011077 | 0.008000 | 0.539 |
| wf3 | 20 | B | ridge | contribution_of__cross_security | spearman | 395 | -0.004061 | -0.009694 | 0.461 |
| wf3 | 20 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 395 | 0.006936 | 0.008000 | 0.529 |
| wf3 | 20 | B | ridge | contribution_of__cross_security | top10_mean_target | 395 | 0.006936 | 0.008000 | 0.529 |
| wf3 | 20 | B | ridge | contribution_of__past_returns | spearman | 395 | -0.025381 | -0.028369 | 0.339 |
| wf3 | 20 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 395 | -0.008968 | -0.010000 | 0.418 |
| wf3 | 20 | B | ridge | contribution_of__past_returns | top10_mean_target | 395 | -0.008968 | -0.010000 | 0.418 |
| wf3 | 20 | B | ridge | contribution_of__pit_liquidity | spearman | 395 | 0.020006 | 0.023556 | 0.610 |
| wf3 | 20 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 395 | 0.014574 | 0.008000 | 0.587 |
| wf3 | 20 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 395 | 0.014574 | 0.008000 | 0.587 |
| wf3 | 20 | B | ridge | contribution_of__risk_control | spearman | 395 | 0.001721 | 0.002775 | 0.542 |
| wf3 | 20 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 395 | 0.002782 | 0.000000 | 0.324 |
| wf3 | 20 | B | ridge | contribution_of__risk_control | top10_mean_target | 395 | 0.002782 | 0.000000 | 0.324 |
| wf3 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 395 | -0.014804 | -0.019358 | 0.408 |
| wf3 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 395 | -0.006358 | -0.012500 | 0.446 |
| wf3 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 395 | -0.009083 | -0.016511 | 0.441 |
| wf3 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 395 | 0.002785 | 0.000000 | 0.301 |
| wf3 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 395 | 0.002785 | 0.000000 | 0.301 |
| wf3 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 395 | 0.002785 | 0.000000 | 0.301 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 395 | 0.005198 | 0.000580 | 0.506 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 395 | 0.000258 | 0.000257 | 0.511 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 395 | 0.006428 | 0.006006 | 0.534 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 395 | 0.008163 | 0.008255 | 0.534 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 395 | 0.021013 | 0.000000 | 0.370 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 395 | 0.021013 | 0.000000 | 0.370 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 395 | 0.021013 | 0.000000 | 0.370 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 395 | -0.017760 | -0.018283 | 0.344 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 395 | -0.000625 | -0.001173 | 0.433 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 395 | -0.011966 | -0.013889 | 0.370 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 395 | -0.016276 | -0.019265 | 0.370 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 395 | -0.004051 | 0.000000 | 0.261 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 395 | -0.004051 | 0.000000 | 0.261 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 395 | -0.004051 | 0.000000 | 0.261 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 395 | 0.004627 | 0.004168 | 0.544 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 395 | 0.000528 | 0.000692 | 0.549 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 395 | -0.009336 | -0.006006 | 0.418 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 395 | -0.012917 | -0.008255 | 0.418 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 395 | 0.015696 | 0.000000 | 0.357 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 395 | 0.015696 | 0.000000 | 0.357 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 395 | 0.015696 | 0.000000 | 0.357 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 395 | -0.001465 | 0.003247 | 0.534 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 395 | 0.000175 | 0.001092 | 0.537 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 395 | 0.009339 | 0.015015 | 0.597 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 395 | 0.012662 | 0.020639 | 0.595 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 395 | 0.007848 | 0.000000 | 0.286 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 395 | 0.007848 | 0.000000 | 0.286 |
| wf3 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 395 | 0.007848 | 0.000000 | 0.286 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 395 | -0.041143 | -0.042131 | 0.294 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 395 | -0.006814 | -0.006364 | 0.263 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 395 | -0.033345 | -0.029240 | 0.344 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 395 | -0.046075 | -0.039878 | 0.344 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 395 | -0.038228 | 0.000000 | 0.218 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 395 | -0.038228 | 0.000000 | 0.218 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 395 | -0.038228 | 0.000000 | 0.218 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 395 | -0.043468 | -0.038080 | 0.309 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 395 | -0.005534 | -0.003135 | 0.370 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 395 | -0.028482 | -0.019444 | 0.377 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 395 | -0.039505 | -0.025926 | 0.380 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 395 | -0.038987 | 0.000000 | 0.185 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 395 | -0.038987 | 0.000000 | 0.185 |
| wf3 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 395 | -0.038987 | 0.000000 | 0.185 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 395 | -0.049136 | -0.037416 | 0.228 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 395 | -0.006669 | -0.006861 | 0.248 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 395 | -0.034418 | -0.033033 | 0.273 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 395 | -0.047039 | -0.044395 | 0.271 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 395 | -0.054177 | -0.100000 | 0.119 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 395 | -0.054177 | -0.100000 | 0.119 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 395 | -0.054177 | -0.100000 | 0.119 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 395 | -0.035435 | -0.027998 | 0.319 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 395 | -0.005602 | -0.005117 | 0.322 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 395 | -0.046151 | -0.042735 | 0.296 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 395 | -0.063614 | -0.057794 | 0.294 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 395 | -0.047342 | 0.000000 | 0.170 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 395 | -0.047342 | 0.000000 | 0.170 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 395 | -0.047342 | 0.000000 | 0.170 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 395 | -0.061388 | -0.051196 | 0.208 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 395 | -0.006951 | -0.004696 | 0.284 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 395 | -0.042502 | -0.030702 | 0.291 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 395 | -0.058560 | -0.042378 | 0.289 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 395 | -0.055696 | 0.000000 | 0.162 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 395 | -0.055696 | 0.000000 | 0.162 |
| wf3 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 395 | -0.055696 | 0.000000 | 0.162 |
| wf3 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 395 | -0.046095 | -0.045034 | 0.281 |
| wf3 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 395 | -0.004574 | -0.005174 | 0.311 |
| wf3 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 395 | -0.051513 | -0.050676 | 0.258 |
| wf3 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 395 | -0.069655 | -0.069354 | 0.256 |
| wf3 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 395 | -0.035190 | 0.000000 | 0.225 |
| wf3 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 395 | -0.035190 | 0.000000 | 0.225 |
| wf3 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 395 | -0.035190 | 0.000000 | 0.225 |
| wf3 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 395 | -0.020055 | -0.007492 | 0.448 |
| wf3 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 395 | -0.001531 | -0.005405 | 0.484 |
| wf3 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 395 | -0.002415 | -0.007665 | 0.484 |
| wf3 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 395 | -0.009367 | 0.000000 | 0.243 |
| wf3 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 395 | -0.009367 | 0.000000 | 0.243 |
| wf3 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 395 | -0.009367 | 0.000000 | 0.243 |
| wf3 | 20 | C | ridge | contribution_of__cross_security | average_precision | 395 | -0.015321 | -0.014504 | 0.377 |
| wf3 | 20 | C | ridge | contribution_of__cross_security | log_loss | 395 | -0.002062 | -0.002077 | 0.418 |
| wf3 | 20 | C | ridge | contribution_of__cross_security | roc_auc | 395 | -0.010511 | -0.008772 | 0.428 |
| wf3 | 20 | C | ridge | contribution_of__cross_security | spearman | 395 | -0.014655 | -0.011959 | 0.425 |
| wf3 | 20 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 395 | -0.010633 | 0.000000 | 0.187 |
| wf3 | 20 | C | ridge | contribution_of__cross_security | top10_mean_target | 395 | -0.010633 | 0.000000 | 0.187 |
| wf3 | 20 | C | ridge | contribution_of__cross_security | top10_precision | 395 | -0.010633 | 0.000000 | 0.187 |
| wf3 | 20 | C | ridge | contribution_of__past_returns | average_precision | 395 | -0.030597 | -0.026832 | 0.251 |
| wf3 | 20 | C | ridge | contribution_of__past_returns | log_loss | 395 | -0.004789 | -0.004583 | 0.215 |
| wf3 | 20 | C | ridge | contribution_of__past_returns | roc_auc | 395 | -0.032724 | -0.033333 | 0.210 |
| wf3 | 20 | C | ridge | contribution_of__past_returns | spearman | 395 | -0.044568 | -0.044755 | 0.208 |
| wf3 | 20 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 395 | -0.014684 | 0.000000 | 0.129 |
| wf3 | 20 | C | ridge | contribution_of__past_returns | top10_mean_target | 395 | -0.014684 | 0.000000 | 0.129 |
| wf3 | 20 | C | ridge | contribution_of__past_returns | top10_precision | 395 | -0.014684 | 0.000000 | 0.129 |
| wf3 | 20 | C | ridge | contribution_of__pit_liquidity | average_precision | 395 | 0.000921 | 0.000000 | 0.342 |
| wf3 | 20 | C | ridge | contribution_of__pit_liquidity | log_loss | 395 | -0.000075 | -0.000071 | 0.380 |
| wf3 | 20 | C | ridge | contribution_of__pit_liquidity | roc_auc | 395 | -0.000565 | 0.000000 | 0.291 |
| wf3 | 20 | C | ridge | contribution_of__pit_liquidity | spearman | 395 | -0.000793 | 0.000000 | 0.278 |
| wf3 | 20 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 395 | 0.001013 | 0.000000 | 0.018 |
| wf3 | 20 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 395 | 0.001013 | 0.000000 | 0.018 |
| wf3 | 20 | C | ridge | contribution_of__pit_liquidity | top10_precision | 395 | 0.001013 | 0.000000 | 0.018 |
| wf3 | 20 | C | ridge | contribution_of__risk_control | average_precision | 395 | 0.018101 | 0.014496 | 0.633 |
| wf3 | 20 | C | ridge | contribution_of__risk_control | log_loss | 395 | 0.003770 | 0.003642 | 0.661 |
| wf3 | 20 | C | ridge | contribution_of__risk_control | roc_auc | 395 | 0.036492 | 0.036184 | 0.734 |
| wf3 | 20 | C | ridge | contribution_of__risk_control | spearman | 395 | 0.049996 | 0.047836 | 0.732 |
| wf3 | 20 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 395 | 0.019241 | 0.000000 | 0.322 |
| wf3 | 20 | C | ridge | contribution_of__risk_control | top10_mean_target | 395 | 0.019241 | 0.000000 | 0.322 |
| wf3 | 20 | C | ridge | contribution_of__risk_control | top10_precision | 395 | 0.019241 | 0.000000 | 0.322 |
| wf3 | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 355 | 0.039712 | 0.050817 | 0.617 |
| wf3 | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 355 | 0.007621 | 0.008430 | 0.592 |
| wf3 | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 355 | 0.007621 | 0.008430 | 0.592 |
| wf3 | 60 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 355 | 0.023009 | 0.021580 | 0.580 |
| wf3 | 60 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 355 | 0.006858 | 0.008026 | 0.586 |
| wf3 | 60 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 355 | 0.006858 | 0.008026 | 0.586 |
| wf3 | 60 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 355 | -0.049812 | -0.042372 | 0.318 |
| wf3 | 60 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 355 | -0.008033 | -0.004691 | 0.397 |
| wf3 | 60 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 355 | -0.008033 | -0.004691 | 0.397 |
| wf3 | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 355 | 0.067800 | 0.065125 | 0.730 |
| wf3 | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 355 | 0.023820 | 0.022939 | 0.727 |
| wf3 | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 355 | 0.023820 | 0.022939 | 0.727 |
| wf3 | 60 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 355 | 0.002455 | 0.006061 | 0.510 |
| wf3 | 60 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 355 | -0.004188 | -0.001955 | 0.462 |
| wf3 | 60 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 355 | -0.004188 | -0.001955 | 0.462 |
| wf3 | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 355 | -0.051884 | -0.036263 | 0.349 |
| wf3 | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 355 | -0.006499 | -0.006864 | 0.408 |
| wf3 | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 355 | -0.006499 | -0.006864 | 0.408 |
| wf3 | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 355 | -0.090913 | -0.082051 | 0.234 |
| wf3 | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 355 | -0.022832 | -0.020521 | 0.217 |
| wf3 | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 355 | -0.022832 | -0.020521 | 0.217 |
| wf3 | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 355 | -0.064297 | -0.072082 | 0.279 |
| wf3 | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 355 | -0.020752 | -0.020137 | 0.282 |
| wf3 | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 355 | -0.020752 | -0.020137 | 0.282 |
| wf3 | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 355 | -0.112529 | -0.112859 | 0.177 |
| wf3 | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 355 | -0.021669 | -0.022364 | 0.301 |
| wf3 | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 355 | -0.021669 | -0.022364 | 0.301 |
| wf3 | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 355 | -0.122452 | -0.127068 | 0.158 |
| wf3 | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 355 | -0.026461 | -0.029843 | 0.259 |
| wf3 | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 355 | -0.026461 | -0.029843 | 0.259 |
| wf3 | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 355 | -0.029382 | -0.027161 | 0.408 |
| wf3 | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 355 | 0.000480 | -0.002642 | 0.476 |
| wf3 | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 355 | 0.000480 | -0.002642 | 0.476 |
| wf3 | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 355 | -0.015848 | -0.012648 | 0.459 |
| wf3 | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 355 | -0.007990 | -0.007601 | 0.375 |
| wf3 | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 355 | -0.007990 | -0.007601 | 0.375 |
| wf3 | 60 | A | ridge | contribution_of__cross_security | spearman | 355 | -0.011372 | -0.002081 | 0.485 |
| wf3 | 60 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 355 | -0.008601 | -0.002177 | 0.465 |
| wf3 | 60 | A | ridge | contribution_of__cross_security | top10_mean_target | 355 | -0.008601 | -0.002177 | 0.465 |
| wf3 | 60 | A | ridge | contribution_of__past_returns | spearman | 355 | -0.055714 | -0.059081 | 0.189 |
| wf3 | 60 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 355 | -0.015953 | -0.014658 | 0.293 |
| wf3 | 60 | A | ridge | contribution_of__past_returns | top10_mean_target | 355 | -0.015953 | -0.014658 | 0.293 |
| wf3 | 60 | A | ridge | contribution_of__pit_liquidity | spearman | 355 | 0.020506 | 0.026149 | 0.701 |
| wf3 | 60 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 355 | 0.001218 | 0.000000 | 0.482 |
| wf3 | 60 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 355 | 0.001218 | 0.000000 | 0.485 |
| wf3 | 60 | A | ridge | contribution_of__risk_control | spearman | 355 | -0.004550 | -0.005057 | 0.414 |
| wf3 | 60 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 355 | -0.000957 | 0.000000 | 0.394 |
| wf3 | 60 | A | ridge | contribution_of__risk_control | top10_mean_target | 355 | -0.000957 | 0.000000 | 0.397 |
| wf3 | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 355 | 0.025964 | 0.044650 | 0.572 |
| wf3 | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 355 | 0.034392 | 0.028571 | 0.620 |
| wf3 | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 355 | 0.034392 | 0.028571 | 0.620 |
| wf3 | 60 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 355 | 0.011056 | 0.004451 | 0.527 |
| wf3 | 60 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 355 | 0.001769 | 0.000000 | 0.501 |
| wf3 | 60 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 355 | 0.001769 | 0.000000 | 0.501 |
| wf3 | 60 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 355 | -0.023993 | -0.022266 | 0.389 |
| wf3 | 60 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 355 | -0.015730 | -0.012245 | 0.380 |
| wf3 | 60 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 355 | -0.015730 | -0.012245 | 0.380 |
| wf3 | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 355 | 0.063501 | 0.066482 | 0.651 |
| wf3 | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 355 | 0.043636 | 0.042857 | 0.693 |
| wf3 | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 355 | 0.043636 | 0.042857 | 0.693 |
| wf3 | 60 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 355 | 0.020250 | 0.022759 | 0.594 |
| wf3 | 60 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 355 | -0.004860 | -0.002000 | 0.456 |
| wf3 | 60 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 355 | -0.004860 | -0.002000 | 0.456 |
| wf3 | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 355 | -0.085572 | -0.082459 | 0.245 |
| wf3 | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 355 | -0.037994 | -0.036735 | 0.304 |
| wf3 | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 355 | -0.037994 | -0.036735 | 0.304 |
| wf3 | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 355 | -0.072339 | -0.066260 | 0.270 |
| wf3 | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 355 | -0.051966 | -0.052000 | 0.206 |
| wf3 | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 355 | -0.051966 | -0.052000 | 0.206 |
| wf3 | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 355 | -0.071839 | -0.067478 | 0.237 |
| wf3 | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 355 | -0.058355 | -0.054000 | 0.177 |
| wf3 | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 355 | -0.058355 | -0.054000 | 0.177 |
| wf3 | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 355 | -0.102877 | -0.098404 | 0.220 |
| wf3 | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 355 | -0.046266 | -0.046000 | 0.239 |
| wf3 | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 355 | -0.046266 | -0.046000 | 0.239 |
| wf3 | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 355 | -0.126799 | -0.126220 | 0.146 |
| wf3 | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 355 | -0.068248 | -0.066000 | 0.158 |
| wf3 | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 355 | -0.068248 | -0.066000 | 0.158 |
| wf3 | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 355 | -0.061320 | -0.062032 | 0.304 |
| wf3 | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 355 | -0.037983 | -0.036000 | 0.268 |
| wf3 | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 355 | -0.037983 | -0.036000 | 0.268 |
| wf3 | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 355 | 0.016152 | 0.024915 | 0.566 |
| wf3 | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 355 | 0.014187 | 0.008000 | 0.552 |
| wf3 | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 355 | 0.014187 | 0.008000 | 0.552 |
| wf3 | 60 | B | ridge | contribution_of__cross_security | spearman | 355 | -0.019795 | -0.014801 | 0.470 |
| wf3 | 60 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 355 | -0.010568 | -0.006122 | 0.445 |
| wf3 | 60 | B | ridge | contribution_of__cross_security | top10_mean_target | 355 | -0.010568 | -0.006122 | 0.445 |
| wf3 | 60 | B | ridge | contribution_of__past_returns | spearman | 355 | -0.026626 | -0.022530 | 0.287 |
| wf3 | 60 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 355 | -0.018807 | -0.018000 | 0.355 |
| wf3 | 60 | B | ridge | contribution_of__past_returns | top10_mean_target | 355 | -0.018807 | -0.018000 | 0.355 |
| wf3 | 60 | B | ridge | contribution_of__pit_liquidity | spearman | 355 | 0.030073 | 0.043540 | 0.718 |
| wf3 | 60 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 355 | 0.004007 | 0.000000 | 0.507 |
| wf3 | 60 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 355 | 0.004007 | 0.000000 | 0.507 |
| wf3 | 60 | B | ridge | contribution_of__risk_control | spearman | 355 | -0.004267 | -0.005180 | 0.442 |
| wf3 | 60 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 355 | 0.002367 | 0.000000 | 0.431 |
| wf3 | 60 | B | ridge | contribution_of__risk_control | top10_mean_target | 355 | 0.002367 | 0.000000 | 0.431 |
| wf3 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 355 | 0.016572 | 0.017239 | 0.569 |
| wf3 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 355 | 0.033361 | 0.016892 | 0.566 |
| wf3 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 355 | 0.045720 | 0.023820 | 0.569 |
| wf3 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 355 | 0.018028 | 0.000000 | 0.377 |
| wf3 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 355 | 0.018028 | 0.000000 | 0.377 |
| wf3 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 355 | 0.018028 | 0.000000 | 0.377 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 355 | 0.000629 | -0.002792 | 0.482 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 355 | -0.001660 | -0.001886 | 0.451 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 355 | -0.005397 | -0.006006 | 0.459 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 355 | -0.007864 | -0.008255 | 0.456 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 355 | 0.003380 | 0.000000 | 0.321 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 355 | 0.003380 | 0.000000 | 0.321 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 355 | 0.003380 | 0.000000 | 0.321 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 355 | 0.004717 | 0.000338 | 0.504 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 355 | 0.001555 | 0.000931 | 0.538 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 355 | 0.014956 | 0.012012 | 0.589 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 355 | 0.020169 | 0.016511 | 0.586 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 355 | 0.000282 | 0.000000 | 0.307 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 355 | 0.000282 | 0.000000 | 0.307 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 355 | 0.000282 | 0.000000 | 0.307 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 355 | 0.019260 | 0.021471 | 0.594 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 355 | 0.001594 | 0.002142 | 0.541 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 355 | -0.002143 | 0.006006 | 0.524 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 355 | -0.003981 | 0.008255 | 0.521 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 355 | 0.011831 | 0.000000 | 0.358 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 355 | 0.011831 | 0.000000 | 0.358 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 355 | 0.011831 | 0.000000 | 0.358 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 355 | 0.006056 | 0.003270 | 0.527 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 355 | 0.002432 | 0.001717 | 0.580 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 355 | 0.012503 | 0.011111 | 0.541 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 355 | 0.017585 | 0.015880 | 0.535 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 355 | 0.005915 | 0.000000 | 0.299 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 355 | 0.005915 | 0.000000 | 0.299 |
| wf3 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 355 | 0.005915 | 0.000000 | 0.299 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 355 | -0.041243 | -0.042278 | 0.318 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 355 | -0.011414 | -0.011346 | 0.290 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 355 | -0.052858 | -0.042398 | 0.318 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 355 | -0.074112 | -0.057797 | 0.318 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 355 | -0.053521 | 0.000000 | 0.155 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 355 | -0.053521 | 0.000000 | 0.155 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 355 | -0.053521 | 0.000000 | 0.155 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 355 | -0.026094 | -0.030075 | 0.358 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 355 | -0.004905 | -0.002847 | 0.414 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 355 | -0.034461 | -0.029240 | 0.330 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 355 | -0.047651 | -0.039178 | 0.327 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 355 | -0.058028 | 0.000000 | 0.101 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 355 | -0.058028 | 0.000000 | 0.101 |
| wf3 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 355 | -0.058028 | 0.000000 | 0.101 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 355 | -0.044966 | -0.035187 | 0.239 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 355 | -0.006973 | -0.006168 | 0.285 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 355 | -0.029620 | -0.025000 | 0.262 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 355 | -0.040186 | -0.033031 | 0.259 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 355 | -0.056620 | 0.000000 | 0.085 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 355 | -0.056620 | 0.000000 | 0.085 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 355 | -0.056620 | 0.000000 | 0.085 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 355 | -0.038376 | -0.029179 | 0.355 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 355 | -0.009503 | -0.009619 | 0.296 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 355 | -0.054104 | -0.040541 | 0.293 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 355 | -0.075401 | -0.055579 | 0.290 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 355 | -0.047324 | -0.100000 | 0.194 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 355 | -0.047324 | -0.100000 | 0.194 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 355 | -0.047324 | -0.100000 | 0.194 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 355 | -0.061440 | -0.058335 | 0.206 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 355 | -0.009901 | -0.009218 | 0.237 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 355 | -0.056297 | -0.050926 | 0.192 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 355 | -0.077228 | -0.068538 | 0.192 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 355 | -0.070704 | -0.100000 | 0.101 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 355 | -0.070704 | -0.100000 | 0.101 |
| wf3 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 355 | -0.070704 | -0.100000 | 0.101 |
| wf3 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 355 | -0.038458 | -0.029712 | 0.389 |
| wf3 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 355 | -0.003530 | -0.002512 | 0.400 |
| wf3 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 355 | -0.037107 | -0.019943 | 0.369 |
| wf3 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 355 | -0.050862 | -0.027842 | 0.375 |
| wf3 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 355 | -0.044225 | 0.000000 | 0.208 |
| wf3 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 355 | -0.044225 | 0.000000 | 0.208 |
| wf3 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 355 | -0.044225 | 0.000000 | 0.208 |
| wf3 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 355 | 0.008481 | 0.021091 | 0.659 |
| wf3 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 355 | 0.027607 | 0.037594 | 0.696 |
| wf3 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 355 | 0.038099 | 0.049533 | 0.693 |
| wf3 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 355 | 0.009296 | 0.000000 | 0.296 |
| wf3 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 355 | 0.009296 | 0.000000 | 0.296 |
| wf3 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 355 | 0.009296 | 0.000000 | 0.296 |
| wf3 | 60 | C | ridge | contribution_of__cross_security | average_precision | 355 | -0.030953 | -0.014233 | 0.400 |
| wf3 | 60 | C | ridge | contribution_of__cross_security | log_loss | 355 | -0.004699 | -0.003559 | 0.363 |
| wf3 | 60 | C | ridge | contribution_of__cross_security | roc_auc | 355 | -0.032783 | -0.033033 | 0.279 |
| wf3 | 60 | C | ridge | contribution_of__cross_security | spearman | 355 | -0.045262 | -0.045273 | 0.276 |
| wf3 | 60 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 355 | -0.016338 | 0.000000 | 0.214 |
| wf3 | 60 | C | ridge | contribution_of__cross_security | top10_mean_target | 355 | -0.016338 | 0.000000 | 0.214 |
| wf3 | 60 | C | ridge | contribution_of__cross_security | top10_precision | 355 | -0.016338 | 0.000000 | 0.214 |
| wf3 | 60 | C | ridge | contribution_of__past_returns | average_precision | 355 | -0.020907 | -0.016616 | 0.313 |
| wf3 | 60 | C | ridge | contribution_of__past_returns | log_loss | 355 | -0.003286 | -0.003249 | 0.293 |
| wf3 | 60 | C | ridge | contribution_of__past_returns | roc_auc | 355 | -0.019580 | -0.018018 | 0.237 |
| wf3 | 60 | C | ridge | contribution_of__past_returns | spearman | 355 | -0.027199 | -0.024766 | 0.234 |
| wf3 | 60 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 355 | -0.006479 | 0.000000 | 0.121 |
| wf3 | 60 | C | ridge | contribution_of__past_returns | top10_mean_target | 355 | -0.006479 | 0.000000 | 0.121 |
| wf3 | 60 | C | ridge | contribution_of__past_returns | top10_precision | 355 | -0.006479 | 0.000000 | 0.121 |
| wf3 | 60 | C | ridge | contribution_of__pit_liquidity | average_precision | 355 | -0.003603 | -0.000485 | 0.403 |
| wf3 | 60 | C | ridge | contribution_of__pit_liquidity | log_loss | 355 | -0.000065 | -0.000098 | 0.470 |
| wf3 | 60 | C | ridge | contribution_of__pit_liquidity | roc_auc | 355 | -0.000044 | 0.000000 | 0.442 |
| wf3 | 60 | C | ridge | contribution_of__pit_liquidity | spearman | 355 | 0.000032 | 0.000000 | 0.408 |
| wf3 | 60 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 355 | -0.000845 | 0.000000 | 0.048 |
| wf3 | 60 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 355 | -0.000845 | 0.000000 | 0.048 |
| wf3 | 60 | C | ridge | contribution_of__pit_liquidity | top10_precision | 355 | -0.000845 | 0.000000 | 0.048 |
| wf3 | 60 | C | ridge | contribution_of__risk_control | average_precision | 355 | -0.005333 | -0.004628 | 0.428 |
| wf3 | 60 | C | ridge | contribution_of__risk_control | log_loss | 355 | 0.002765 | 0.002007 | 0.637 |
| wf3 | 60 | C | ridge | contribution_of__risk_control | roc_auc | 355 | 0.021157 | 0.018797 | 0.690 |
| wf3 | 60 | C | ridge | contribution_of__risk_control | spearman | 355 | 0.028860 | 0.023918 | 0.687 |
| wf3 | 60 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 355 | 0.000000 | 0.000000 | 0.206 |
| wf3 | 60 | C | ridge | contribution_of__risk_control | top10_mean_target | 355 | 0.000000 | 0.000000 | 0.206 |
| wf3 | 60 | C | ridge | contribution_of__risk_control | top10_precision | 355 | 0.000000 | 0.000000 | 0.206 |
| wf4 | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.023744 | 0.016832 | 0.541 |
| wf4 | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | -0.000291 | 0.001021 | 0.534 |
| wf4 | 5 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | -0.000291 | 0.001021 | 0.534 |
| wf4 | 5 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 410 | 0.018581 | 0.019154 | 0.578 |
| wf4 | 5 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 410 | 0.001146 | 0.001149 | 0.546 |
| wf4 | 5 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 410 | 0.001146 | 0.001149 | 0.546 |
| wf4 | 5 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 410 | 0.002423 | 0.007227 | 0.517 |
| wf4 | 5 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 410 | -0.000177 | 0.000000 | 0.493 |
| wf4 | 5 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 410 | -0.000177 | 0.000000 | 0.493 |
| wf4 | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 410 | 0.000478 | 0.004619 | 0.515 |
| wf4 | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | -0.000284 | 0.000000 | 0.493 |
| wf4 | 5 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 410 | -0.000284 | 0.000000 | 0.493 |
| wf4 | 5 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 410 | 0.006050 | 0.013951 | 0.559 |
| wf4 | 5 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.000687 | 0.001037 | 0.537 |
| wf4 | 5 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 410 | 0.000687 | 0.001037 | 0.541 |
| wf4 | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 410 | -0.105011 | -0.087094 | 0.220 |
| wf4 | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.007802 | -0.005516 | 0.307 |
| wf4 | 5 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 410 | -0.007802 | -0.005516 | 0.307 |
| wf4 | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 410 | -0.072675 | -0.062120 | 0.298 |
| wf4 | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 410 | -0.006641 | -0.005268 | 0.285 |
| wf4 | 5 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 410 | -0.006641 | -0.005268 | 0.285 |
| wf4 | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 410 | -0.066129 | -0.061563 | 0.280 |
| wf4 | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 410 | -0.006735 | -0.004347 | 0.285 |
| wf4 | 5 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 410 | -0.006735 | -0.004347 | 0.285 |
| wf4 | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 410 | -0.096246 | -0.082844 | 0.251 |
| wf4 | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.007772 | -0.005985 | 0.324 |
| wf4 | 5 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 410 | -0.007772 | -0.005985 | 0.324 |
| wf4 | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 410 | -0.066396 | -0.054971 | 0.322 |
| wf4 | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 410 | -0.005747 | -0.004319 | 0.295 |
| wf4 | 5 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 410 | -0.005747 | -0.004319 | 0.295 |
| wf4 | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 410 | -0.102384 | -0.099981 | 0.266 |
| wf4 | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.007943 | -0.004956 | 0.312 |
| wf4 | 5 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 410 | -0.007943 | -0.004956 | 0.312 |
| wf4 | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.021788 | 0.014599 | 0.544 |
| wf4 | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.000641 | 0.001509 | 0.541 |
| wf4 | 5 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.000641 | 0.001509 | 0.541 |
| wf4 | 5 | A | ridge | contribution_of__cross_security | spearman | 410 | 0.002312 | -0.003979 | 0.471 |
| wf4 | 5 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.000043 | -0.000269 | 0.451 |
| wf4 | 5 | A | ridge | contribution_of__cross_security | top10_mean_target | 410 | -0.000043 | -0.000269 | 0.454 |
| wf4 | 5 | A | ridge | contribution_of__past_returns | spearman | 410 | 0.000314 | 0.001654 | 0.512 |
| wf4 | 5 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 410 | 0.000221 | -0.000000 | 0.449 |
| wf4 | 5 | A | ridge | contribution_of__past_returns | top10_mean_target | 410 | 0.000221 | -0.000000 | 0.454 |
| wf4 | 5 | A | ridge | contribution_of__pit_liquidity | spearman | 410 | 0.005232 | -0.000840 | 0.493 |
| wf4 | 5 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.000366 | 0.000000 | 0.483 |
| wf4 | 5 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.000366 | 0.000000 | 0.485 |
| wf4 | 5 | A | ridge | contribution_of__risk_control | spearman | 410 | 0.002827 | 0.002796 | 0.573 |
| wf4 | 5 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.000547 | 0.000000 | 0.271 |
| wf4 | 5 | A | ridge | contribution_of__risk_control | top10_mean_target | 410 | 0.000547 | 0.000000 | 0.276 |
| wf4 | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.028075 | 0.031064 | 0.568 |
| wf4 | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.010896 | 0.017163 | 0.546 |
| wf4 | 5 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.010896 | 0.017163 | 0.546 |
| wf4 | 5 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 410 | 0.009615 | 0.008948 | 0.529 |
| wf4 | 5 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.002044 | -0.002000 | 0.478 |
| wf4 | 5 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 410 | -0.002044 | -0.002000 | 0.478 |
| wf4 | 5 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 410 | -0.005989 | -0.011477 | 0.451 |
| wf4 | 5 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 410 | -0.008590 | -0.004082 | 0.437 |
| wf4 | 5 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 410 | -0.008590 | -0.004082 | 0.437 |
| wf4 | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 410 | -0.016122 | -0.005690 | 0.466 |
| wf4 | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | -0.011107 | -0.004041 | 0.473 |
| wf4 | 5 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 410 | -0.011107 | -0.004041 | 0.473 |
| wf4 | 5 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 410 | -0.000952 | -0.008616 | 0.456 |
| wf4 | 5 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 410 | -0.002228 | 0.000000 | 0.476 |
| wf4 | 5 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 410 | -0.002228 | 0.000000 | 0.476 |
| wf4 | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 410 | -0.078348 | -0.075101 | 0.278 |
| wf4 | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.042436 | -0.041833 | 0.332 |
| wf4 | 5 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 410 | -0.042436 | -0.041833 | 0.332 |
| wf4 | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 410 | -0.070243 | -0.062777 | 0.305 |
| wf4 | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 410 | -0.033296 | -0.026000 | 0.344 |
| wf4 | 5 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 410 | -0.033296 | -0.026000 | 0.344 |
| wf4 | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 410 | -0.060033 | -0.058817 | 0.283 |
| wf4 | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 410 | -0.035055 | -0.030612 | 0.332 |
| wf4 | 5 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 410 | -0.035055 | -0.030612 | 0.332 |
| wf4 | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 410 | -0.097423 | -0.089016 | 0.256 |
| wf4 | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.053183 | -0.047428 | 0.251 |
| wf4 | 5 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 410 | -0.053183 | -0.047428 | 0.251 |
| wf4 | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 410 | -0.086836 | -0.071245 | 0.256 |
| wf4 | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 410 | -0.038416 | -0.036000 | 0.339 |
| wf4 | 5 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 410 | -0.038416 | -0.036000 | 0.339 |
| wf4 | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 410 | -0.083796 | -0.081797 | 0.266 |
| wf4 | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.040200 | -0.036000 | 0.300 |
| wf4 | 5 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 410 | -0.040200 | -0.036000 | 0.300 |
| wf4 | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.028430 | 0.043288 | 0.561 |
| wf4 | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.027875 | 0.036000 | 0.615 |
| wf4 | 5 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.027875 | 0.036000 | 0.615 |
| wf4 | 5 | B | ridge | contribution_of__cross_security | spearman | 410 | 0.006399 | 0.010262 | 0.571 |
| wf4 | 5 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 410 | 0.001568 | 0.000000 | 0.459 |
| wf4 | 5 | B | ridge | contribution_of__cross_security | top10_mean_target | 410 | 0.001568 | 0.000000 | 0.459 |
| wf4 | 5 | B | ridge | contribution_of__past_returns | spearman | 410 | -0.005233 | -0.001518 | 0.483 |
| wf4 | 5 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 410 | -0.001501 | 0.000000 | 0.473 |
| wf4 | 5 | B | ridge | contribution_of__past_returns | top10_mean_target | 410 | -0.001501 | 0.000000 | 0.473 |
| wf4 | 5 | B | ridge | contribution_of__pit_liquidity | spearman | 410 | 0.007805 | 0.001940 | 0.512 |
| wf4 | 5 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.007942 | 0.008163 | 0.554 |
| wf4 | 5 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.007942 | 0.008163 | 0.554 |
| wf4 | 5 | B | ridge | contribution_of__risk_control | spearman | 410 | 0.013408 | 0.012187 | 0.602 |
| wf4 | 5 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.016677 | 0.010204 | 0.590 |
| wf4 | 5 | B | ridge | contribution_of__risk_control | top10_mean_target | 410 | 0.016677 | 0.010204 | 0.590 |
| wf4 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 410 | 0.024768 | 0.019545 | 0.593 |
| wf4 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 410 | 0.045523 | 0.028175 | 0.585 |
| wf4 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.060636 | 0.039217 | 0.580 |
| wf4 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.019268 | 0.000000 | 0.395 |
| wf4 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.019268 | 0.000000 | 0.395 |
| wf4 | 5 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 410 | 0.019268 | 0.000000 | 0.395 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 410 | -0.006077 | -0.002239 | 0.478 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 410 | -0.000250 | -0.000788 | 0.468 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 410 | -0.000661 | -0.002968 | 0.463 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 410 | -0.000963 | -0.004124 | 0.459 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.010976 | 0.000000 | 0.239 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 410 | -0.010976 | 0.000000 | 0.239 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 410 | -0.010976 | 0.000000 | 0.239 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 410 | 0.003015 | 0.002860 | 0.527 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 410 | 0.000043 | -0.000145 | 0.495 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 410 | 0.000112 | 0.000000 | 0.476 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 410 | 0.000452 | 0.000000 | 0.471 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 410 | -0.000488 | 0.000000 | 0.276 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 410 | -0.000488 | 0.000000 | 0.276 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 410 | -0.000488 | 0.000000 | 0.276 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 410 | -0.005280 | -0.001853 | 0.468 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 410 | -0.000624 | -0.000676 | 0.456 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 410 | -0.003053 | -0.002564 | 0.446 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 410 | -0.004177 | -0.003581 | 0.441 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | -0.004878 | 0.000000 | 0.239 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 410 | -0.004878 | 0.000000 | 0.239 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 410 | -0.004878 | 0.000000 | 0.239 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 410 | 0.011394 | 0.009437 | 0.583 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 410 | 0.002441 | 0.001392 | 0.556 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 410 | 0.016075 | 0.013889 | 0.580 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 410 | 0.021628 | 0.019557 | 0.578 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.002195 | 0.000000 | 0.298 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 410 | 0.002195 | 0.000000 | 0.298 |
| wf4 | 5 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 410 | 0.002195 | 0.000000 | 0.298 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 410 | -0.039638 | -0.032396 | 0.310 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 410 | -0.006758 | -0.005683 | 0.285 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 410 | -0.050063 | -0.033986 | 0.293 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 410 | -0.068506 | -0.046391 | 0.290 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.057073 | -0.100000 | 0.141 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 410 | -0.057073 | -0.100000 | 0.141 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 410 | -0.057073 | -0.100000 | 0.141 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 410 | -0.034830 | -0.027364 | 0.310 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 410 | -0.004618 | -0.004456 | 0.305 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 410 | -0.037899 | -0.039965 | 0.263 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 410 | -0.051808 | -0.055545 | 0.259 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 410 | -0.049512 | -0.050000 | 0.146 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 410 | -0.049512 | -0.050000 | 0.146 |
| wf4 | 5 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 410 | -0.049512 | -0.050000 | 0.146 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 410 | -0.032006 | -0.023498 | 0.290 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 410 | -0.004526 | -0.004229 | 0.280 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 410 | -0.032907 | -0.031504 | 0.276 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 410 | -0.044832 | -0.044099 | 0.276 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 410 | -0.036098 | 0.000000 | 0.129 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 410 | -0.036098 | 0.000000 | 0.129 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 410 | -0.036098 | 0.000000 | 0.129 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 410 | -0.038088 | -0.034112 | 0.300 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 410 | -0.006931 | -0.005570 | 0.241 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 410 | -0.057904 | -0.040270 | 0.249 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 410 | -0.079786 | -0.054573 | 0.246 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.064634 | -0.100000 | 0.124 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 410 | -0.064634 | -0.100000 | 0.124 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 410 | -0.064634 | -0.100000 | 0.124 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 410 | -0.031820 | -0.023136 | 0.317 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 410 | -0.004857 | -0.004546 | 0.302 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 410 | -0.038800 | -0.033183 | 0.237 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 410 | -0.052383 | -0.045991 | 0.234 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 410 | -0.045854 | 0.000000 | 0.124 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 410 | -0.045854 | 0.000000 | 0.124 |
| wf4 | 5 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 410 | -0.045854 | 0.000000 | 0.124 |
| wf4 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 410 | -0.053378 | -0.049072 | 0.268 |
| wf4 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 410 | -0.007684 | -0.006282 | 0.239 |
| wf4 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 410 | -0.063502 | -0.047604 | 0.239 |
| wf4 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 410 | -0.087278 | -0.066784 | 0.239 |
| wf4 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.068537 | -0.100000 | 0.134 |
| wf4 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 410 | -0.068537 | -0.100000 | 0.134 |
| wf4 | 5 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 410 | -0.068537 | -0.100000 | 0.134 |
| wf4 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 410 | 0.027185 | 0.019708 | 0.615 |
| wf4 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 410 | 0.049521 | 0.036110 | 0.612 |
| wf4 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.066141 | 0.049019 | 0.610 |
| wf4 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.035854 | 0.000000 | 0.429 |
| wf4 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.035854 | 0.000000 | 0.429 |
| wf4 | 5 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 410 | 0.035854 | 0.000000 | 0.429 |
| wf4 | 5 | C | ridge | contribution_of__cross_security | average_precision | 410 | 0.000576 | 0.000516 | 0.515 |
| wf4 | 5 | C | ridge | contribution_of__cross_security | log_loss | 410 | -0.000014 | -0.000044 | 0.495 |
| wf4 | 5 | C | ridge | contribution_of__cross_security | roc_auc | 410 | -0.000746 | 0.000000 | 0.476 |
| wf4 | 5 | C | ridge | contribution_of__cross_security | spearman | 410 | -0.000535 | 0.000000 | 0.466 |
| wf4 | 5 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.004390 | 0.000000 | 0.139 |
| wf4 | 5 | C | ridge | contribution_of__cross_security | top10_mean_target | 410 | -0.004390 | 0.000000 | 0.139 |
| wf4 | 5 | C | ridge | contribution_of__cross_security | top10_precision | 410 | -0.004390 | 0.000000 | 0.139 |
| wf4 | 5 | C | ridge | contribution_of__past_returns | average_precision | 410 | -0.002481 | -0.001388 | 0.471 |
| wf4 | 5 | C | ridge | contribution_of__past_returns | log_loss | 410 | -0.000227 | -0.000266 | 0.468 |
| wf4 | 5 | C | ridge | contribution_of__past_returns | roc_auc | 410 | -0.001711 | 0.000000 | 0.468 |
| wf4 | 5 | C | ridge | contribution_of__past_returns | spearman | 410 | -0.002276 | 0.000000 | 0.454 |
| wf4 | 5 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 410 | -0.002927 | 0.000000 | 0.161 |
| wf4 | 5 | C | ridge | contribution_of__past_returns | top10_mean_target | 410 | -0.002927 | 0.000000 | 0.161 |
| wf4 | 5 | C | ridge | contribution_of__past_returns | top10_precision | 410 | -0.002927 | 0.000000 | 0.161 |
| wf4 | 5 | C | ridge | contribution_of__pit_liquidity | average_precision | 410 | -0.002275 | -0.001156 | 0.473 |
| wf4 | 5 | C | ridge | contribution_of__pit_liquidity | log_loss | 410 | -0.000324 | -0.000323 | 0.461 |
| wf4 | 5 | C | ridge | contribution_of__pit_liquidity | roc_auc | 410 | -0.001337 | -0.002941 | 0.437 |
| wf4 | 5 | C | ridge | contribution_of__pit_liquidity | spearman | 410 | -0.001941 | -0.004199 | 0.429 |
| wf4 | 5 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.003171 | 0.000000 | 0.132 |
| wf4 | 5 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.003171 | 0.000000 | 0.132 |
| wf4 | 5 | C | ridge | contribution_of__pit_liquidity | top10_precision | 410 | 0.003171 | 0.000000 | 0.132 |
| wf4 | 5 | C | ridge | contribution_of__risk_control | average_precision | 410 | 0.006562 | 0.007044 | 0.544 |
| wf4 | 5 | C | ridge | contribution_of__risk_control | log_loss | 410 | 0.001626 | 0.002391 | 0.559 |
| wf4 | 5 | C | ridge | contribution_of__risk_control | roc_auc | 410 | 0.012022 | 0.011704 | 0.532 |
| wf4 | 5 | C | ridge | contribution_of__risk_control | spearman | 410 | 0.014458 | 0.015961 | 0.532 |
| wf4 | 5 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.004146 | 0.000000 | 0.310 |
| wf4 | 5 | C | ridge | contribution_of__risk_control | top10_mean_target | 410 | 0.004146 | 0.000000 | 0.310 |
| wf4 | 5 | C | ridge | contribution_of__risk_control | top10_precision | 410 | 0.004146 | 0.000000 | 0.310 |
| wf4 | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.022219 | 0.040896 | 0.573 |
| wf4 | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.004834 | 0.007828 | 0.620 |
| wf4 | 20 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.004834 | 0.007828 | 0.620 |
| wf4 | 20 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 410 | -0.017437 | -0.015206 | 0.461 |
| wf4 | 20 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.002222 | -0.003084 | 0.434 |
| wf4 | 20 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 410 | -0.002222 | -0.003084 | 0.434 |
| wf4 | 20 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 410 | -0.001508 | -0.000664 | 0.495 |
| wf4 | 20 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 410 | 0.003651 | 0.004095 | 0.595 |
| wf4 | 20 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 410 | 0.003651 | 0.004095 | 0.595 |
| wf4 | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 410 | -0.015784 | -0.018316 | 0.439 |
| wf4 | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | -0.002507 | -0.000211 | 0.485 |
| wf4 | 20 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 410 | -0.002507 | -0.000211 | 0.485 |
| wf4 | 20 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 410 | 0.026012 | 0.020457 | 0.607 |
| wf4 | 20 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.003418 | 0.003634 | 0.580 |
| wf4 | 20 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 410 | 0.003418 | 0.003634 | 0.580 |
| wf4 | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 410 | -0.089628 | -0.069173 | 0.280 |
| wf4 | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.013633 | -0.008478 | 0.339 |
| wf4 | 20 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 410 | -0.013633 | -0.008478 | 0.339 |
| wf4 | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 410 | -0.057601 | -0.058347 | 0.339 |
| wf4 | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 410 | -0.014159 | -0.011639 | 0.254 |
| wf4 | 20 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 410 | -0.014159 | -0.011639 | 0.254 |
| wf4 | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 410 | -0.062079 | -0.060125 | 0.273 |
| wf4 | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 410 | -0.011811 | -0.011032 | 0.293 |
| wf4 | 20 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 410 | -0.011811 | -0.011032 | 0.293 |
| wf4 | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 410 | -0.071999 | -0.055511 | 0.300 |
| wf4 | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.011103 | -0.009207 | 0.354 |
| wf4 | 20 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 410 | -0.011103 | -0.009207 | 0.354 |
| wf4 | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 410 | -0.068267 | -0.051823 | 0.271 |
| wf4 | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 410 | -0.016869 | -0.014816 | 0.246 |
| wf4 | 20 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 410 | -0.016869 | -0.014816 | 0.246 |
| wf4 | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 410 | -0.074405 | -0.075963 | 0.302 |
| wf4 | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.015786 | -0.015682 | 0.259 |
| wf4 | 20 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 410 | -0.015786 | -0.015682 | 0.259 |
| wf4 | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.042576 | 0.046712 | 0.661 |
| wf4 | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.006547 | 0.009509 | 0.639 |
| wf4 | 20 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.006547 | 0.009509 | 0.639 |
| wf4 | 20 | A | ridge | contribution_of__cross_security | spearman | 410 | -0.002921 | -0.001768 | 0.485 |
| wf4 | 20 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 410 | 0.001094 | 0.000000 | 0.510 |
| wf4 | 20 | A | ridge | contribution_of__cross_security | top10_mean_target | 410 | 0.001094 | 0.000000 | 0.510 |
| wf4 | 20 | A | ridge | contribution_of__past_returns | spearman | 410 | 0.007040 | -0.003023 | 0.480 |
| wf4 | 20 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 410 | 0.005647 | 0.002848 | 0.576 |
| wf4 | 20 | A | ridge | contribution_of__past_returns | top10_mean_target | 410 | 0.005647 | 0.002848 | 0.580 |
| wf4 | 20 | A | ridge | contribution_of__pit_liquidity | spearman | 410 | 0.002427 | -0.000474 | 0.493 |
| wf4 | 20 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.001186 | 0.000188 | 0.517 |
| wf4 | 20 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.001186 | 0.000188 | 0.522 |
| wf4 | 20 | A | ridge | contribution_of__risk_control | spearman | 410 | 0.001663 | 0.001445 | 0.573 |
| wf4 | 20 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.000579 | 0.000000 | 0.215 |
| wf4 | 20 | A | ridge | contribution_of__risk_control | top10_mean_target | 410 | 0.000579 | 0.000000 | 0.220 |
| wf4 | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.008573 | 0.043040 | 0.554 |
| wf4 | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.017069 | 0.032327 | 0.610 |
| wf4 | 20 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.017069 | 0.032327 | 0.610 |
| wf4 | 20 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 410 | -0.008496 | 0.007038 | 0.520 |
| wf4 | 20 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.016295 | -0.008082 | 0.456 |
| wf4 | 20 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 410 | -0.016295 | -0.008082 | 0.456 |
| wf4 | 20 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 410 | -0.002306 | 0.002723 | 0.505 |
| wf4 | 20 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 410 | 0.002751 | 0.000000 | 0.493 |
| wf4 | 20 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 410 | 0.002751 | 0.000000 | 0.493 |
| wf4 | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 410 | 0.006459 | 0.008972 | 0.532 |
| wf4 | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.000116 | 0.008000 | 0.544 |
| wf4 | 20 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.000116 | 0.008000 | 0.544 |
| wf4 | 20 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 410 | -0.010870 | -0.011209 | 0.434 |
| wf4 | 20 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 410 | -0.007979 | -0.000000 | 0.424 |
| wf4 | 20 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 410 | -0.007979 | -0.000000 | 0.424 |
| wf4 | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 410 | -0.088814 | -0.092196 | 0.261 |
| wf4 | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.042952 | -0.034000 | 0.283 |
| wf4 | 20 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 410 | -0.042952 | -0.034000 | 0.283 |
| wf4 | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 410 | -0.074316 | -0.058052 | 0.322 |
| wf4 | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 410 | -0.036518 | -0.028000 | 0.368 |
| wf4 | 20 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 410 | -0.036518 | -0.028000 | 0.368 |
| wf4 | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 410 | -0.067649 | -0.057713 | 0.276 |
| wf4 | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 410 | -0.040863 | -0.039179 | 0.293 |
| wf4 | 20 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 410 | -0.040863 | -0.039179 | 0.293 |
| wf4 | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 410 | -0.101990 | -0.089664 | 0.234 |
| wf4 | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.044616 | -0.036367 | 0.315 |
| wf4 | 20 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 410 | -0.044616 | -0.036367 | 0.315 |
| wf4 | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 410 | -0.098431 | -0.084740 | 0.210 |
| wf4 | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 410 | -0.041522 | -0.033327 | 0.300 |
| wf4 | 20 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 410 | -0.041522 | -0.033327 | 0.300 |
| wf4 | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 410 | -0.057734 | -0.061211 | 0.368 |
| wf4 | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.033331 | -0.028000 | 0.344 |
| wf4 | 20 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 410 | -0.033331 | -0.028000 | 0.344 |
| wf4 | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.033532 | 0.038682 | 0.595 |
| wf4 | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.035718 | 0.042429 | 0.673 |
| wf4 | 20 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.035718 | 0.042429 | 0.673 |
| wf4 | 20 | B | ridge | contribution_of__cross_security | spearman | 410 | -0.000489 | 0.002220 | 0.520 |
| wf4 | 20 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 410 | 0.005875 | 0.001000 | 0.510 |
| wf4 | 20 | B | ridge | contribution_of__cross_security | top10_mean_target | 410 | 0.005875 | 0.001000 | 0.510 |
| wf4 | 20 | B | ridge | contribution_of__past_returns | spearman | 410 | 0.009298 | 0.001559 | 0.512 |
| wf4 | 20 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 410 | 0.012041 | 0.012245 | 0.602 |
| wf4 | 20 | B | ridge | contribution_of__past_returns | top10_mean_target | 410 | 0.012041 | 0.012245 | 0.602 |
| wf4 | 20 | B | ridge | contribution_of__pit_liquidity | spearman | 410 | 0.004388 | 0.001018 | 0.502 |
| wf4 | 20 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.004266 | 0.008333 | 0.539 |
| wf4 | 20 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.004266 | 0.008333 | 0.539 |
| wf4 | 20 | B | ridge | contribution_of__risk_control | spearman | 410 | 0.007298 | 0.008329 | 0.644 |
| wf4 | 20 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.007310 | 0.000000 | 0.368 |
| wf4 | 20 | B | ridge | contribution_of__risk_control | top10_mean_target | 410 | 0.007310 | 0.000000 | 0.368 |
| wf4 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 410 | 0.011303 | 0.010305 | 0.573 |
| wf4 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 410 | 0.034976 | 0.034662 | 0.610 |
| wf4 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.049710 | 0.048002 | 0.610 |
| wf4 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.030976 | 0.000000 | 0.420 |
| wf4 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.030976 | 0.000000 | 0.420 |
| wf4 | 20 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 410 | 0.030976 | 0.000000 | 0.420 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 410 | -0.001353 | -0.002161 | 0.478 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 410 | 0.000330 | -0.000465 | 0.478 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 410 | 0.012034 | 0.014496 | 0.605 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 410 | 0.016043 | 0.019797 | 0.602 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 410 | 0.002439 | 0.000000 | 0.315 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 410 | 0.002439 | 0.000000 | 0.315 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 410 | 0.002439 | 0.000000 | 0.315 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 410 | 0.000779 | -0.000301 | 0.493 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 410 | -0.000262 | -0.001349 | 0.437 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 410 | 0.003735 | 0.000000 | 0.498 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 410 | 0.005357 | 0.000000 | 0.498 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 410 | 0.000732 | 0.000000 | 0.305 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 410 | 0.000732 | 0.000000 | 0.305 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 410 | 0.000732 | 0.000000 | 0.305 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 410 | 0.000686 | 0.003475 | 0.546 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 410 | 0.000513 | 0.000883 | 0.539 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 410 | 0.007335 | 0.012054 | 0.624 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 410 | 0.010747 | 0.016719 | 0.622 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.002683 | 0.000000 | 0.268 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.002683 | 0.000000 | 0.268 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 410 | 0.002683 | 0.000000 | 0.268 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 410 | 0.010527 | 0.008027 | 0.578 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 410 | 0.002278 | 0.002298 | 0.615 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 410 | 0.016378 | 0.015152 | 0.595 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 410 | 0.022351 | 0.020837 | 0.595 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.001951 | 0.000000 | 0.263 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 410 | 0.001951 | 0.000000 | 0.263 |
| wf4 | 20 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 410 | 0.001951 | 0.000000 | 0.263 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 410 | -0.032171 | -0.027980 | 0.329 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 410 | -0.005885 | -0.004873 | 0.324 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 410 | -0.030038 | -0.025126 | 0.371 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 410 | -0.041151 | -0.035729 | 0.371 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.044390 | 0.000000 | 0.193 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 410 | -0.044390 | 0.000000 | 0.193 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 410 | -0.044390 | 0.000000 | 0.193 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 410 | -0.032137 | -0.019547 | 0.327 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 410 | -0.005283 | -0.004754 | 0.305 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 410 | -0.037773 | -0.032734 | 0.288 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 410 | -0.052431 | -0.045093 | 0.288 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 410 | -0.045366 | 0.000000 | 0.137 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 410 | -0.045366 | 0.000000 | 0.137 |
| wf4 | 20 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 410 | -0.045366 | 0.000000 | 0.137 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 410 | -0.032865 | -0.031478 | 0.302 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 410 | -0.007128 | -0.007413 | 0.251 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 410 | -0.038853 | -0.038586 | 0.229 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 410 | -0.053809 | -0.055301 | 0.224 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 410 | -0.057317 | -0.100000 | 0.134 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 410 | -0.057317 | -0.100000 | 0.134 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 410 | -0.057317 | -0.100000 | 0.134 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 410 | -0.042879 | -0.041036 | 0.300 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 410 | -0.008810 | -0.008464 | 0.212 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 410 | -0.058246 | -0.042083 | 0.244 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 410 | -0.079063 | -0.058532 | 0.241 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.051707 | 0.000000 | 0.139 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 410 | -0.051707 | 0.000000 | 0.139 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 410 | -0.051707 | 0.000000 | 0.139 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 410 | -0.038400 | -0.027330 | 0.290 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 410 | -0.007187 | -0.006810 | 0.246 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 410 | -0.047612 | -0.042303 | 0.239 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 410 | -0.066255 | -0.059555 | 0.239 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 410 | -0.040244 | 0.000000 | 0.120 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 410 | -0.040244 | 0.000000 | 0.120 |
| wf4 | 20 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 410 | -0.040244 | 0.000000 | 0.120 |
| wf4 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 410 | -0.040500 | -0.038067 | 0.263 |
| wf4 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 410 | -0.006284 | -0.006094 | 0.302 |
| wf4 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 410 | -0.046223 | -0.038328 | 0.302 |
| wf4 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 410 | -0.063035 | -0.053699 | 0.305 |
| wf4 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.035854 | 0.000000 | 0.244 |
| wf4 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 410 | -0.035854 | 0.000000 | 0.244 |
| wf4 | 20 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 410 | -0.035854 | 0.000000 | 0.244 |
| wf4 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 410 | 0.025266 | 0.016261 | 0.624 |
| wf4 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 410 | 0.035432 | 0.034248 | 0.634 |
| wf4 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.049735 | 0.047639 | 0.634 |
| wf4 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.028293 | 0.000000 | 0.334 |
| wf4 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.028293 | 0.000000 | 0.334 |
| wf4 | 20 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 410 | 0.028293 | 0.000000 | 0.334 |
| wf4 | 20 | C | ridge | contribution_of__cross_security | average_precision | 410 | -0.004554 | 0.000433 | 0.507 |
| wf4 | 20 | C | ridge | contribution_of__cross_security | log_loss | 410 | -0.000432 | -0.000449 | 0.463 |
| wf4 | 20 | C | ridge | contribution_of__cross_security | roc_auc | 410 | -0.001958 | 0.000000 | 0.507 |
| wf4 | 20 | C | ridge | contribution_of__cross_security | spearman | 410 | -0.002568 | 0.000000 | 0.495 |
| wf4 | 20 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.005854 | 0.000000 | 0.173 |
| wf4 | 20 | C | ridge | contribution_of__cross_security | top10_mean_target | 410 | -0.005854 | 0.000000 | 0.173 |
| wf4 | 20 | C | ridge | contribution_of__cross_security | top10_precision | 410 | -0.005854 | 0.000000 | 0.173 |
| wf4 | 20 | C | ridge | contribution_of__past_returns | average_precision | 410 | 0.003584 | -0.001324 | 0.480 |
| wf4 | 20 | C | ridge | contribution_of__past_returns | log_loss | 410 | -0.000305 | -0.000995 | 0.410 |
| wf4 | 20 | C | ridge | contribution_of__past_returns | roc_auc | 410 | -0.006914 | -0.010051 | 0.385 |
| wf4 | 20 | C | ridge | contribution_of__past_returns | spearman | 410 | -0.009856 | -0.014342 | 0.385 |
| wf4 | 20 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 410 | -0.007073 | 0.000000 | 0.166 |
| wf4 | 20 | C | ridge | contribution_of__past_returns | top10_mean_target | 410 | -0.007073 | 0.000000 | 0.166 |
| wf4 | 20 | C | ridge | contribution_of__past_returns | top10_precision | 410 | -0.007073 | 0.000000 | 0.166 |
| wf4 | 20 | C | ridge | contribution_of__pit_liquidity | average_precision | 410 | -0.001540 | -0.000605 | 0.483 |
| wf4 | 20 | C | ridge | contribution_of__pit_liquidity | log_loss | 410 | -0.000178 | -0.000308 | 0.432 |
| wf4 | 20 | C | ridge | contribution_of__pit_liquidity | roc_auc | 410 | -0.000008 | 0.000000 | 0.461 |
| wf4 | 20 | C | ridge | contribution_of__pit_liquidity | spearman | 410 | -0.000025 | 0.000000 | 0.444 |
| wf4 | 20 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | -0.003415 | 0.000000 | 0.061 |
| wf4 | 20 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 410 | -0.003415 | 0.000000 | 0.061 |
| wf4 | 20 | C | ridge | contribution_of__pit_liquidity | top10_precision | 410 | -0.003415 | 0.000000 | 0.061 |
| wf4 | 20 | C | ridge | contribution_of__risk_control | average_precision | 410 | 0.006710 | 0.001171 | 0.517 |
| wf4 | 20 | C | ridge | contribution_of__risk_control | log_loss | 410 | 0.000780 | 0.000578 | 0.520 |
| wf4 | 20 | C | ridge | contribution_of__risk_control | roc_auc | 410 | 0.007176 | 0.008890 | 0.563 |
| wf4 | 20 | C | ridge | contribution_of__risk_control | spearman | 410 | 0.010097 | 0.012171 | 0.561 |
| wf4 | 20 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.001951 | 0.000000 | 0.261 |
| wf4 | 20 | C | ridge | contribution_of__risk_control | top10_mean_target | 410 | 0.001951 | 0.000000 | 0.261 |
| wf4 | 20 | C | ridge | contribution_of__risk_control | top10_precision | 410 | 0.001951 | 0.000000 | 0.261 |
| wf4 | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 410 | -0.031557 | -0.052314 | 0.415 |
| wf4 | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | -0.003144 | -0.008464 | 0.439 |
| wf4 | 60 | A | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | -0.003144 | -0.008464 | 0.439 |
| wf4 | 60 | A | hist_gradient_boosting | contribution_of__cross_security | spearman | 410 | -0.044603 | -0.051244 | 0.341 |
| wf4 | 60 | A | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.016952 | -0.015322 | 0.368 |
| wf4 | 60 | A | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 410 | -0.016952 | -0.015322 | 0.368 |
| wf4 | 60 | A | hist_gradient_boosting | contribution_of__past_returns | spearman | 410 | 0.028866 | 0.027514 | 0.617 |
| wf4 | 60 | A | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 410 | 0.004082 | 0.004660 | 0.551 |
| wf4 | 60 | A | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 410 | 0.004082 | 0.004660 | 0.551 |
| wf4 | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 410 | -0.022796 | -0.025200 | 0.429 |
| wf4 | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | -0.002282 | -0.001283 | 0.476 |
| wf4 | 60 | A | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 410 | -0.002282 | -0.001283 | 0.476 |
| wf4 | 60 | A | hist_gradient_boosting | contribution_of__risk_control | spearman | 410 | -0.012988 | -0.011968 | 0.451 |
| wf4 | 60 | A | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 410 | -0.006535 | -0.002630 | 0.412 |
| wf4 | 60 | A | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 410 | -0.006535 | -0.002630 | 0.412 |
| wf4 | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 410 | -0.094537 | -0.102199 | 0.256 |
| wf4 | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.039062 | -0.031665 | 0.268 |
| wf4 | 60 | A | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 410 | -0.039062 | -0.031665 | 0.268 |
| wf4 | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 410 | -0.063515 | -0.041247 | 0.363 |
| wf4 | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 410 | -0.017208 | -0.010177 | 0.344 |
| wf4 | 60 | A | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 410 | -0.017208 | -0.010177 | 0.344 |
| wf4 | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 410 | -0.090011 | -0.084642 | 0.198 |
| wf4 | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 410 | -0.028166 | -0.025291 | 0.224 |
| wf4 | 60 | A | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 410 | -0.028166 | -0.025291 | 0.224 |
| wf4 | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 410 | -0.091087 | -0.085274 | 0.188 |
| wf4 | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.026175 | -0.022100 | 0.261 |
| wf4 | 60 | A | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 410 | -0.026175 | -0.022100 | 0.261 |
| wf4 | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 410 | -0.061331 | -0.052949 | 0.300 |
| wf4 | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 410 | -0.014357 | -0.010929 | 0.354 |
| wf4 | 60 | A | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 410 | -0.014357 | -0.010929 | 0.354 |
| wf4 | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 410 | -0.064134 | -0.065381 | 0.341 |
| wf4 | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.022881 | -0.021283 | 0.300 |
| wf4 | 60 | A | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 410 | -0.022881 | -0.021283 | 0.300 |
| wf4 | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.037170 | 0.057336 | 0.634 |
| wf4 | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.006037 | 0.006054 | 0.551 |
| wf4 | 60 | A | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.006037 | 0.006054 | 0.551 |
| wf4 | 60 | A | ridge | contribution_of__cross_security | spearman | 410 | -0.005327 | -0.004507 | 0.480 |
| wf4 | 60 | A | ridge | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.010710 | -0.010889 | 0.354 |
| wf4 | 60 | A | ridge | contribution_of__cross_security | top10_mean_target | 410 | -0.010710 | -0.010889 | 0.354 |
| wf4 | 60 | A | ridge | contribution_of__past_returns | spearman | 410 | -0.000982 | -0.001899 | 0.476 |
| wf4 | 60 | A | ridge | contribution_of__past_returns | top10_lift_over_cohort | 410 | 0.001964 | 0.000000 | 0.490 |
| wf4 | 60 | A | ridge | contribution_of__past_returns | top10_mean_target | 410 | 0.001964 | 0.000000 | 0.495 |
| wf4 | 60 | A | ridge | contribution_of__pit_liquidity | spearman | 410 | 0.011859 | 0.010278 | 0.561 |
| wf4 | 60 | A | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.007674 | 0.003081 | 0.559 |
| wf4 | 60 | A | ridge | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.007674 | 0.003081 | 0.563 |
| wf4 | 60 | A | ridge | contribution_of__risk_control | spearman | 410 | 0.006805 | 0.007250 | 0.629 |
| wf4 | 60 | A | ridge | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.001062 | 0.000000 | 0.371 |
| wf4 | 60 | A | ridge | contribution_of__risk_control | top10_mean_target | 410 | 0.001062 | 0.000000 | 0.380 |
| wf4 | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 410 | -0.028627 | -0.015846 | 0.483 |
| wf4 | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.013799 | 0.015942 | 0.566 |
| wf4 | 60 | B | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.013799 | 0.015942 | 0.566 |
| wf4 | 60 | B | hist_gradient_boosting | contribution_of__cross_security | spearman | 410 | -0.052437 | -0.064077 | 0.271 |
| wf4 | 60 | B | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.018247 | -0.016497 | 0.427 |
| wf4 | 60 | B | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 410 | -0.018247 | -0.016497 | 0.427 |
| wf4 | 60 | B | hist_gradient_boosting | contribution_of__past_returns | spearman | 410 | 0.015233 | 0.014559 | 0.544 |
| wf4 | 60 | B | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 410 | 0.008151 | 0.012245 | 0.588 |
| wf4 | 60 | B | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 410 | 0.008151 | 0.012245 | 0.588 |
| wf4 | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 410 | -0.006391 | -0.019510 | 0.459 |
| wf4 | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.013451 | 0.014583 | 0.566 |
| wf4 | 60 | B | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.013451 | 0.014583 | 0.566 |
| wf4 | 60 | B | hist_gradient_boosting | contribution_of__risk_control | spearman | 410 | -0.007833 | -0.010372 | 0.456 |
| wf4 | 60 | B | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.008736 | 0.004124 | 0.556 |
| wf4 | 60 | B | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 410 | 0.008736 | 0.004124 | 0.556 |
| wf4 | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 410 | -0.100074 | -0.103786 | 0.205 |
| wf4 | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.065660 | -0.060208 | 0.229 |
| wf4 | 60 | B | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 410 | -0.065660 | -0.060208 | 0.229 |
| wf4 | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 410 | -0.091579 | -0.059421 | 0.280 |
| wf4 | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 410 | -0.044430 | -0.039792 | 0.312 |
| wf4 | 60 | B | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 410 | -0.044430 | -0.039792 | 0.312 |
| wf4 | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 410 | -0.095634 | -0.101712 | 0.202 |
| wf4 | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 410 | -0.055629 | -0.055102 | 0.202 |
| wf4 | 60 | B | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 410 | -0.055629 | -0.055102 | 0.202 |
| wf4 | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 410 | -0.103020 | -0.099529 | 0.139 |
| wf4 | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.037937 | -0.035708 | 0.327 |
| wf4 | 60 | B | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 410 | -0.037937 | -0.035708 | 0.327 |
| wf4 | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 410 | -0.085144 | -0.073148 | 0.259 |
| wf4 | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 410 | -0.045365 | -0.033333 | 0.317 |
| wf4 | 60 | B | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 410 | -0.045365 | -0.033333 | 0.317 |
| wf4 | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 410 | -0.073493 | -0.067906 | 0.295 |
| wf4 | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.036367 | -0.029787 | 0.339 |
| wf4 | 60 | B | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 410 | -0.036367 | -0.029787 | 0.339 |
| wf4 | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.034152 | 0.059825 | 0.593 |
| wf4 | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | 0.023165 | 0.038953 | 0.590 |
| wf4 | 60 | B | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | 0.023165 | 0.038953 | 0.590 |
| wf4 | 60 | B | ridge | contribution_of__cross_security | spearman | 410 | -0.009176 | -0.013840 | 0.417 |
| wf4 | 60 | B | ridge | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.010992 | -0.012772 | 0.398 |
| wf4 | 60 | B | ridge | contribution_of__cross_security | top10_mean_target | 410 | -0.010992 | -0.012772 | 0.398 |
| wf4 | 60 | B | ridge | contribution_of__past_returns | spearman | 410 | -0.007728 | -0.007363 | 0.434 |
| wf4 | 60 | B | ridge | contribution_of__past_returns | top10_lift_over_cohort | 410 | 0.001521 | 0.000000 | 0.439 |
| wf4 | 60 | B | ridge | contribution_of__past_returns | top10_mean_target | 410 | 0.001521 | 0.000000 | 0.439 |
| wf4 | 60 | B | ridge | contribution_of__pit_liquidity | spearman | 410 | 0.011959 | 0.014674 | 0.561 |
| wf4 | 60 | B | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.022782 | 0.017333 | 0.588 |
| wf4 | 60 | B | ridge | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.022782 | 0.017333 | 0.588 |
| wf4 | 60 | B | ridge | contribution_of__risk_control | spearman | 410 | 0.011053 | 0.011480 | 0.666 |
| wf4 | 60 | B | ridge | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.009417 | 0.000000 | 0.490 |
| wf4 | 60 | B | ridge | contribution_of__risk_control | top10_mean_target | 410 | 0.009417 | 0.000000 | 0.490 |
| wf4 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | average_precision | 410 | -0.012940 | -0.013551 | 0.429 |
| wf4 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | roc_auc | 410 | -0.023710 | -0.038314 | 0.380 |
| wf4 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | spearman | 410 | -0.033011 | -0.054711 | 0.376 |
| wf4 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | -0.014146 | 0.000000 | 0.298 |
| wf4 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | -0.014146 | 0.000000 | 0.298 |
| wf4 | 60 | C | hist_gradient_boosting | combined_all__minus__frozen_rs_240_60 | top10_precision | 410 | -0.014146 | 0.000000 | 0.298 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | average_precision | 410 | -0.024415 | -0.020914 | 0.361 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | log_loss | 410 | -0.010916 | -0.010816 | 0.273 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | roc_auc | 410 | -0.032160 | -0.025000 | 0.349 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | spearman | 410 | -0.045625 | -0.035524 | 0.349 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.009268 | 0.000000 | 0.266 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_mean_target | 410 | -0.009268 | 0.000000 | 0.266 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__cross_security | top10_precision | 410 | -0.009268 | 0.000000 | 0.266 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | average_precision | 410 | 0.005423 | 0.003260 | 0.541 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | log_loss | 410 | 0.001363 | 0.000797 | 0.524 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | roc_auc | 410 | 0.004256 | 0.007198 | 0.524 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | spearman | 410 | 0.005904 | 0.010646 | 0.524 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_lift_over_cohort | 410 | 0.015122 | 0.000000 | 0.280 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_mean_target | 410 | 0.015122 | 0.000000 | 0.280 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__past_returns | top10_precision | 410 | 0.015122 | 0.000000 | 0.280 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | average_precision | 410 | 0.012081 | 0.003013 | 0.534 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | log_loss | 410 | -0.002016 | -0.002896 | 0.412 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | roc_auc | 410 | -0.002011 | -0.002500 | 0.488 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | spearman | 410 | -0.002573 | -0.003465 | 0.488 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | -0.002195 | 0.000000 | 0.268 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_mean_target | 410 | -0.002195 | 0.000000 | 0.268 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__pit_liquidity | top10_precision | 410 | -0.002195 | 0.000000 | 0.268 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | average_precision | 410 | 0.010823 | 0.002391 | 0.534 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | log_loss | 410 | -0.001274 | -0.001758 | 0.446 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | roc_auc | 410 | -0.001826 | -0.006902 | 0.434 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | spearman | 410 | -0.003019 | -0.009803 | 0.432 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.002927 | 0.000000 | 0.215 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_mean_target | 410 | 0.002927 | 0.000000 | 0.215 |
| wf4 | 60 | C | hist_gradient_boosting | contribution_of__risk_control | top10_precision | 410 | 0.002927 | 0.000000 | 0.215 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | average_precision | 410 | -0.029394 | -0.028749 | 0.329 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | log_loss | 410 | -0.014325 | -0.015143 | 0.285 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | roc_auc | 410 | -0.043386 | -0.036074 | 0.298 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | spearman | 410 | -0.061632 | -0.051206 | 0.305 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.044878 | 0.000000 | 0.188 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_mean_target | 410 | -0.044878 | 0.000000 | 0.188 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__pit_liquidity | top10_precision | 410 | -0.044878 | 0.000000 | 0.188 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | average_precision | 410 | -0.041344 | -0.032436 | 0.190 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | log_loss | 410 | -0.015101 | -0.012406 | 0.176 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | roc_auc | 410 | -0.057677 | -0.046905 | 0.207 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | spearman | 410 | -0.081803 | -0.067489 | 0.207 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_lift_over_cohort | 410 | -0.061951 | -0.100000 | 0.095 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_mean_target | 410 | -0.061951 | -0.100000 | 0.095 |
| wf4 | 60 | C | hist_gradient_boosting | cross_security__plus__risk_control | top10_precision | 410 | -0.061951 | -0.100000 | 0.095 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | average_precision | 410 | -0.051353 | -0.047328 | 0.163 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | log_loss | 410 | -0.012443 | -0.012901 | 0.137 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | roc_auc | 410 | -0.050890 | -0.050000 | 0.178 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | spearman | 410 | -0.071881 | -0.071913 | 0.176 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_lift_over_cohort | 410 | -0.038780 | 0.000000 | 0.139 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_mean_target | 410 | -0.038780 | 0.000000 | 0.139 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__cross_security | top10_precision | 410 | -0.038780 | 0.000000 | 0.139 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | average_precision | 410 | -0.016811 | -0.028073 | 0.359 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | log_loss | 410 | -0.009243 | -0.008652 | 0.293 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | roc_auc | 410 | -0.041052 | -0.038747 | 0.310 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | spearman | 410 | -0.058621 | -0.054740 | 0.310 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.031220 | 0.000000 | 0.207 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_mean_target | 410 | -0.031220 | 0.000000 | 0.207 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__pit_liquidity | top10_precision | 410 | -0.031220 | 0.000000 | 0.207 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | average_precision | 410 | -0.032826 | -0.033910 | 0.237 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | log_loss | 410 | -0.008592 | -0.007755 | 0.293 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | roc_auc | 410 | -0.042747 | -0.035135 | 0.273 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | spearman | 410 | -0.060980 | -0.050802 | 0.271 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_lift_over_cohort | 410 | -0.042927 | 0.000000 | 0.141 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_mean_target | 410 | -0.042927 | 0.000000 | 0.141 |
| wf4 | 60 | C | hist_gradient_boosting | past_returns__plus__risk_control | top10_precision | 410 | -0.042927 | 0.000000 | 0.141 |
| wf4 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | average_precision | 410 | -0.030151 | -0.028404 | 0.351 |
| wf4 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | log_loss | 410 | -0.008827 | -0.008839 | 0.261 |
| wf4 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | roc_auc | 410 | -0.038130 | -0.037500 | 0.320 |
| wf4 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | spearman | 410 | -0.053768 | -0.052960 | 0.320 |
| wf4 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_lift_over_cohort | 410 | -0.035854 | 0.000000 | 0.227 |
| wf4 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_mean_target | 410 | -0.035854 | 0.000000 | 0.227 |
| wf4 | 60 | C | hist_gradient_boosting | risk_control__plus__pit_liquidity | top10_precision | 410 | -0.035854 | 0.000000 | 0.227 |
| wf4 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | average_precision | 410 | 0.007174 | 0.009554 | 0.559 |
| wf4 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | roc_auc | 410 | 0.019065 | 0.019355 | 0.622 |
| wf4 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | spearman | 410 | 0.027382 | 0.028801 | 0.622 |
| wf4 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_lift_over_cohort | 410 | -0.006098 | 0.000000 | 0.307 |
| wf4 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_mean_target | 410 | -0.006098 | 0.000000 | 0.307 |
| wf4 | 60 | C | ridge | combined_all__minus__frozen_rs_240_60 | top10_precision | 410 | -0.006098 | 0.000000 | 0.307 |
| wf4 | 60 | C | ridge | contribution_of__cross_security | average_precision | 410 | -0.005901 | 0.000768 | 0.529 |
| wf4 | 60 | C | ridge | contribution_of__cross_security | log_loss | 410 | -0.000520 | -0.000348 | 0.468 |
| wf4 | 60 | C | ridge | contribution_of__cross_security | roc_auc | 410 | 0.010278 | 0.008333 | 0.576 |
| wf4 | 60 | C | ridge | contribution_of__cross_security | spearman | 410 | 0.014649 | 0.011910 | 0.571 |
| wf4 | 60 | C | ridge | contribution_of__cross_security | top10_lift_over_cohort | 410 | -0.017805 | 0.000000 | 0.168 |
| wf4 | 60 | C | ridge | contribution_of__cross_security | top10_mean_target | 410 | -0.017805 | 0.000000 | 0.168 |
| wf4 | 60 | C | ridge | contribution_of__cross_security | top10_precision | 410 | -0.017805 | 0.000000 | 0.168 |
| wf4 | 60 | C | ridge | contribution_of__past_returns | average_precision | 410 | -0.007565 | -0.004827 | 0.415 |
| wf4 | 60 | C | ridge | contribution_of__past_returns | log_loss | 410 | -0.000584 | -0.000460 | 0.446 |
| wf4 | 60 | C | ridge | contribution_of__past_returns | roc_auc | 410 | -0.003201 | -0.003810 | 0.412 |
| wf4 | 60 | C | ridge | contribution_of__past_returns | spearman | 410 | -0.004621 | -0.005316 | 0.407 |
| wf4 | 60 | C | ridge | contribution_of__past_returns | top10_lift_over_cohort | 410 | -0.006098 | 0.000000 | 0.134 |
| wf4 | 60 | C | ridge | contribution_of__past_returns | top10_mean_target | 410 | -0.006098 | 0.000000 | 0.134 |
| wf4 | 60 | C | ridge | contribution_of__past_returns | top10_precision | 410 | -0.006098 | 0.000000 | 0.134 |
| wf4 | 60 | C | ridge | contribution_of__pit_liquidity | average_precision | 410 | -0.000360 | 0.000000 | 0.280 |
| wf4 | 60 | C | ridge | contribution_of__pit_liquidity | log_loss | 410 | 0.000011 | 0.000008 | 0.532 |
| wf4 | 60 | C | ridge | contribution_of__pit_liquidity | roc_auc | 410 | 0.000003 | 0.000000 | 0.266 |
| wf4 | 60 | C | ridge | contribution_of__pit_liquidity | spearman | 410 | 0.000008 | 0.000000 | 0.256 |
| wf4 | 60 | C | ridge | contribution_of__pit_liquidity | top10_lift_over_cohort | 410 | 0.000244 | 0.000000 | 0.005 |
| wf4 | 60 | C | ridge | contribution_of__pit_liquidity | top10_mean_target | 410 | 0.000244 | 0.000000 | 0.005 |
| wf4 | 60 | C | ridge | contribution_of__pit_liquidity | top10_precision | 410 | 0.000244 | 0.000000 | 0.005 |
| wf4 | 60 | C | ridge | contribution_of__risk_control | average_precision | 410 | 0.004796 | 0.000502 | 0.507 |
| wf4 | 60 | C | ridge | contribution_of__risk_control | log_loss | 410 | -0.000536 | -0.000524 | 0.471 |
| wf4 | 60 | C | ridge | contribution_of__risk_control | roc_auc | 410 | -0.002865 | 0.000000 | 0.505 |
| wf4 | 60 | C | ridge | contribution_of__risk_control | spearman | 410 | -0.004057 | 0.000000 | 0.498 |
| wf4 | 60 | C | ridge | contribution_of__risk_control | top10_lift_over_cohort | 410 | 0.001951 | 0.000000 | 0.180 |
| wf4 | 60 | C | ridge | contribution_of__risk_control | top10_mean_target | 410 | 0.001951 | 0.000000 | 0.180 |
| wf4 | 60 | C | ridge | contribution_of__risk_control | top10_precision | 410 | 0.001951 | 0.000000 | 0.180 |

## Interpretation rules
- Compare specifications only within the same fold, horizon, target, algorithm and evaluation cohort.
- Family-only results show standalone family information; they do not establish conditional incremental value.
- Combined-vs-frozen-RS deltas compare ML output with the external rank reference on matched dates; RS is not a required hurdle for every feature family.
- Full-vs-ablation paired deltas estimate conditional family contribution in the combined model.
- Pair-vs-best-single comparisons test joint family utility. They do not isolate a pure interaction effect because both family main effects remain in the pair model.
- A positive average delta in one fold is not sufficient. Look for repeatability across chronological folds and compare both model classes.
- The 250 Stage 3 random draws are not 250 independent market histories and are not a model-validation sample.
- Dependence-aware inference, multiplicity correction and economic TOP10 portfolio evaluation are separate follow-on work.
