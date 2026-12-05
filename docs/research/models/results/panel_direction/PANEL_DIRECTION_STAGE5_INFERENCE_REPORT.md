# Panel Direction — Stage 5 Statistical Inference Report

## Executive result

- Frozen comparisons: 36 (2 algorithms × 6 feature specifications × 3 horizons).
- OOS prediction rows checked: 98,124.
- Candidates clearing the predeclared statistical gate: 0.
- Predictive-skill inference only. No economic evaluation, portfolio simulation or trading rule was tested.

## Frozen inference protocol

- Primary metric: Brier Skill against the fold-specific matured-training prevalence baseline.
- Paired loss improvement: prevalence Brier loss minus model Brier loss; positive favors the model.
- Primary HAC lag: 59; sensitivity lags: 59, 119, 239.
- Moving-block bootstrap: 1,000 replicates; block lengths 60, 120, 240; resampling within fold.
- Holm family-wise correction across all 36 primary one-sided HAC tests.
- Gate also requires positive bootstrap lower bounds at every block length, at least 4/5 positive folds and positive leave-one-fold-out effects.

## Primary comparison results

| Model | Feature spec | H | N | Brier Skill | Δ Brier loss | HAC 95% low | Raw p | Holm p | + folds | Gate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_regression | core_plus_b20 | 5 | 2737 | 0.00075 | 0.00018 | -0.00397 | 0.46535 | 1.00000 | 2 | False |
| logistic_regression | core_plus_down_share60 | 5 | 2737 | -0.00176 | -0.00044 | -0.00420 | 0.58990 | 1.00000 | 2 | False |
| logistic_regression | core | 5 | 2737 | -0.00437 | -0.00108 | -0.00449 | 0.73253 | 1.00000 | 2 | False |
| logistic_regression | core_plus_dd240 | 60 | 2710 | -0.00518 | -0.00128 | -0.01581 | 0.56861 | 1.00000 | 3 | False |
| logistic_regression | core_plus_dd240 | 5 | 2737 | -0.00598 | -0.00148 | -0.00503 | 0.79294 | 1.00000 | 1 | False |
| logistic_regression | core_plus_qs20 | 5 | 2737 | -0.00612 | -0.00151 | -0.00487 | 0.81184 | 1.00000 | 2 | False |
| logistic_regression | core_plus_rho60 | 5 | 2737 | -0.00623 | -0.00154 | -0.00497 | 0.81080 | 1.00000 | 2 | False |
| gradient_boosting | core_plus_down_share60 | 5 | 2737 | -0.00657 | -0.00163 | -0.00877 | 0.67204 | 1.00000 | 2 | False |
| gradient_boosting | core_plus_b20 | 5 | 2737 | -0.00806 | -0.00199 | -0.00841 | 0.72846 | 1.00000 | 2 | False |
| logistic_regression | core | 60 | 2710 | -0.00993 | -0.00245 | -0.01736 | 0.62657 | 1.00000 | 3 | False |
| gradient_boosting | core | 5 | 2737 | -0.01047 | -0.00259 | -0.00924 | 0.77711 | 1.00000 | 2 | False |
| logistic_regression | core_plus_qs20 | 60 | 2710 | -0.01313 | -0.00325 | -0.01956 | 0.65180 | 1.00000 | 3 | False |
| logistic_regression | core_plus_b20 | 20 | 2730 | -0.01447 | -0.00359 | -0.01114 | 0.82415 | 1.00000 | 2 | False |
| gradient_boosting | core_plus_qs20 | 5 | 2737 | -0.01495 | -0.00370 | -0.01074 | 0.84820 | 1.00000 | 1 | False |
| logistic_regression | core | 20 | 2730 | -0.01585 | -0.00393 | -0.01133 | 0.85116 | 1.00000 | 2 | False |
| logistic_regression | core_plus_b20 | 60 | 2710 | -0.01615 | -0.00399 | -0.01881 | 0.70136 | 1.00000 | 3 | False |
| logistic_regression | core_plus_qs20 | 20 | 2730 | -0.01662 | -0.00412 | -0.01155 | 0.86140 | 1.00000 | 2 | False |
| logistic_regression | core_plus_down_share60 | 20 | 2730 | -0.01773 | -0.00440 | -0.01203 | 0.87067 | 1.00000 | 1 | False |
| gradient_boosting | core_plus_dd240 | 5 | 2737 | -0.01937 | -0.00479 | -0.01201 | 0.90319 | 1.00000 | 0 | False |
| logistic_regression | core_plus_rho60 | 20 | 2730 | -0.02005 | -0.00497 | -0.01242 | 0.90477 | 1.00000 | 1 | False |
| logistic_regression | core_plus_dd240 | 20 | 2730 | -0.02175 | -0.00539 | -0.01350 | 0.90385 | 1.00000 | 2 | False |
| gradient_boosting | core_plus_rho60 | 5 | 2737 | -0.02376 | -0.00587 | -0.01341 | 0.93668 | 1.00000 | 1 | False |
| logistic_regression | core_plus_rho60 | 60 | 2710 | -0.02874 | -0.00711 | -0.02514 | 0.78013 | 1.00000 | 3 | False |
| logistic_regression | core_plus_down_share60 | 60 | 2710 | -0.03180 | -0.00786 | -0.02531 | 0.81158 | 1.00000 | 3 | False |
| gradient_boosting | core_plus_qs20 | 20 | 2730 | -0.04027 | -0.00999 | -0.02857 | 0.85392 | 1.00000 | 3 | False |
| gradient_boosting | core_plus_rho60 | 60 | 2710 | -0.04758 | -0.01177 | -0.04050 | 0.78893 | 1.00000 | 2 | False |
| gradient_boosting | core | 20 | 2730 | -0.05118 | -0.01269 | -0.03070 | 0.91649 | 1.00000 | 1 | False |
| gradient_boosting | core_plus_b20 | 20 | 2730 | -0.05141 | -0.01275 | -0.03119 | 0.91235 | 1.00000 | 2 | False |
| gradient_boosting | core_plus_down_share60 | 20 | 2730 | -0.05375 | -0.01333 | -0.03170 | 0.92259 | 1.00000 | 1 | False |
| gradient_boosting | core_plus_qs20 | 60 | 2710 | -0.05725 | -0.01416 | -0.04424 | 0.82178 | 1.00000 | 2 | False |
| gradient_boosting | core_plus_b20 | 60 | 2710 | -0.06701 | -0.01657 | -0.04925 | 0.83984 | 1.00000 | 2 | False |
| gradient_boosting | core_plus_rho60 | 20 | 2730 | -0.07045 | -0.01747 | -0.03560 | 0.97061 | 1.00000 | 1 | False |
| gradient_boosting | core_plus_dd240 | 60 | 2710 | -0.07467 | -0.01847 | -0.04994 | 0.87487 | 1.00000 | 1 | False |
| gradient_boosting | core_plus_dd240 | 20 | 2730 | -0.07546 | -0.01872 | -0.03605 | 0.98282 | 1.00000 | 1 | False |
| gradient_boosting | core | 60 | 2710 | -0.07642 | -0.01890 | -0.05258 | 0.86426 | 1.00000 | 2 | False |
| gradient_boosting | core_plus_down_share60 | 60 | 2710 | -0.11881 | -0.02938 | -0.06852 | 0.92939 | 1.00000 | 1 | False |

## Secondary diagnostics

Log loss, ROC-AUC, accuracy, balanced accuracy and calibration-in-the-large are descriptive only. Sign-last-block is a Brier/directional reference, not a second inferential family. Its log loss is omitted because it can issue exact 0/1 probabilities.

| Model | Feature spec | H | Log loss | Prev. log loss | ROC-AUC | Accuracy | Balanced acc. | Calibration | BSS vs sign |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_regression | core_plus_b20 | 5 | 0.68716 | 0.68759 | 0.52934 | 0.54110 | 0.50673 | 0.01085 | 0.42803 |
| logistic_regression | core_plus_down_share60 | 5 | 0.68845 | 0.68759 | 0.52040 | 0.54330 | 0.50231 | 0.00803 | 0.42660 |
| logistic_regression | core | 5 | 0.68976 | 0.68759 | 0.50776 | 0.53818 | 0.49431 | 0.00812 | 0.42510 |
| logistic_regression | core_plus_dd240 | 60 | 0.68998 | 0.68789 | 0.52346 | 0.52362 | 0.48074 | -0.00124 | 0.46550 |
| logistic_regression | core_plus_dd240 | 5 | 0.69056 | 0.68759 | 0.50470 | 0.52905 | 0.48629 | 0.00974 | 0.42418 |
| logistic_regression | core_plus_qs20 | 5 | 0.69063 | 0.68759 | 0.50123 | 0.53526 | 0.49186 | 0.00943 | 0.42410 |
| logistic_regression | core_plus_rho60 | 5 | 0.69069 | 0.68759 | 0.50326 | 0.53233 | 0.49035 | 0.00967 | 0.42404 |
| gradient_boosting | core_plus_down_share60 | 5 | 0.69118 | 0.68759 | 0.53914 | 0.53489 | 0.50585 | -0.00990 | 0.42384 |
| gradient_boosting | core_plus_b20 | 5 | 0.69231 | 0.68759 | 0.53548 | 0.55462 | 0.52474 | -0.00761 | 0.42299 |
| logistic_regression | core | 60 | 0.69319 | 0.68789 | 0.52189 | 0.53247 | 0.49229 | 0.01040 | 0.46297 |
| gradient_boosting | core | 5 | 0.69360 | 0.68759 | 0.53369 | 0.55316 | 0.52266 | -0.01009 | 0.42161 |
| logistic_regression | core_plus_qs20 | 60 | 0.69608 | 0.68789 | 0.52917 | 0.53173 | 0.49542 | 0.00359 | 0.46127 |

## Dependence sensitivity

HAC sensitivity confidence bounds for lags 119 and 239 are in the local comparison CSV. Moving-block bootstrap intervals for every candidate and all three block lengths are in the local bootstrap CSV. No lag or block length is selected after observing results.

## Interpretation and limitations

- Passing this gate establishes only statistical predictive skill against the frozen prevalence baseline. It does not establish tradability, net returns, causality or standalone portfolio value.
- The target is adjusted-price-only and does not guarantee complete dividend/total-return treatment.
- Fixed formation-date PIT TOP50 membership and endpoint-coverage rules retain the documented observed-subset limitations.
- Previously inspected EDA2 findings and the earlier Level 2 Breadth × Dispersion null result are separate research context, not independent replications or part of these p-values.
- If no candidate clears, close the panel-direction branch and evaluate the supported Level 1 RS Ridge selector. Do not invent a replacement regime proxy.
- If a candidate clears, the next step is design of the full RS Ridge TOP10 × panel-direction × exposure-orchestrator economic test only; do not test classifier economics in isolation.

## Run provenance

- Input: C:\Users\Danil\Desktop\pipeline\data\interim\panel_direction\model_predictions.parquet
- Input SHA-256: d7e1f6cb7fc8cc41d5bcddcc2514022f37164e057de7ac542c4cd54861d19829
- Created UTC: 2026-12-05T20:43:56.871468+00:00
- Local comparison results: C:\Users\Danil\Desktop\pipeline\data\interim\panel_direction\inference\stage5_comparison_results.csv
- Local fold results: C:\Users\Danil\Desktop\pipeline\data\interim\panel_direction\inference\stage5_fold_results.csv
- Local bootstrap sensitivity: C:\Users\Danil\Desktop\pipeline\data\interim\panel_direction\inference\stage5_bootstrap_sensitivity.csv
- Local metadata: C:\Users\Danil\Desktop\pipeline\data\interim\panel_direction\inference\stage5_run_metadata.json
