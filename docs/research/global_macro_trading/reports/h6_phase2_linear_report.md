# H6 Phase 2 — Elastic Net linear layer

**Execution report:** generated locally by the H6 Phase 2 runner. This report is descriptive and does not assign a survival verdict.

## Run summary

- Processing version: 2026-12-14-mox-working-saturday-v5
- Panel rows: 134,840
- Prediction rows: 29,432
- Fold records: 5,669
- Registered features: 1,033

## OOS metrics versus train-fold climatology

```text
 instrument_id  horizon target_type  n_oos  model_log_loss  climatology_log_loss  log_loss_improvement  model_brier  climatology_brier  model_accuracy  climatology_accuracy  mean_feature_count  mean_train_n  mean_oos_feature_coverage  final_fit_convergence_warnings  inner_fit_convergence_warnings  convergence_warnings_total  support_class_0  support_class_1  support_class_2  support_class_3  support_class_4
  BTCUSDT_SPOT        5      binary   4198        0.721057              0.692308             -0.028749     0.260193           0.249572        0.515484              0.534064           44.726536   2076.257027                   1.000000                               0                               0                           0             1907             2291              NaN              NaN              NaN
  BTCUSDT_SPOT        5    quintile   4198        1.633621              1.609463             -0.024158     0.806180           0.800010        0.231301              0.180086           44.726536   2076.257027                   1.000000                               0                               0                           0              760              904            892.0            863.0            779.0
  BTCUSDT_SPOT       20      binary   4153        0.865301              0.694292             -0.171009     0.296387           0.250504        0.488803              0.542499           44.842283   2067.534794                   1.000000                               0                               0                           0             1831             2322              NaN              NaN              NaN
  BTCUSDT_SPOT       20    quintile   4153        2.004913              1.609326             -0.395587     0.891443           0.799955        0.222971              0.193595           44.842283   2067.534794                   1.000000                               0                               0                           0              773              886            885.0            776.0            833.0
  ETHUSDT_SPOT        5      binary   3041        0.718380              0.694265             -0.024115     0.261272           0.250557        0.483394              0.509701           55.616902   1525.419270                   1.000000                               0                               0                           0             1473             1568              NaN              NaN              NaN
  ETHUSDT_SPOT        5    quintile   3041        1.652157              1.609611             -0.042546     0.815453           0.800069        0.235778              0.158829           55.616902   1525.419270                   1.000000                               0                               0                           0              497              647            775.0            648.0            474.0
  ETHUSDT_SPOT       20      binary   2995        0.816804              0.702778             -0.114026     0.295829           0.254773        0.449750              0.449416           55.653088   1518.086477                   1.000000                               0                               0                           0             1473             1522              NaN              NaN              NaN
  ETHUSDT_SPOT       20    quintile   2995        1.967967              1.609714             -0.358253     0.900033           0.800111        0.182972              0.127880           55.653088   1518.086477                   1.000000                               0                               0                           0              407              669            722.0            759.0            438.0
GOLD_FUT_YAHOO        5      binary    208        0.795230              0.694047             -0.101183     0.291889           0.250449        0.485577              0.442308           73.187500    524.019231                   0.982692                               0                               0                           0              102              106              NaN              NaN              NaN
GOLD_FUT_YAHOO        5    quintile    208        1.775656              1.609942             -0.165714     0.865337           0.800202        0.216346              0.182692           73.187500    524.019231                   0.982692                               0                               0                           0               41               37             41.0             59.0             30.0
GOLD_FUT_YAHOO       20      binary    121        0.719540              0.680000             -0.039540     0.260865           0.243428        0.545455              0.586777           72.818182    524.933884                   0.978588                               0                               0                           0               71               50              NaN              NaN              NaN
GOLD_FUT_YAHOO       20    quintile    121        1.897144              1.609053             -0.288091     0.892545           0.799846        0.214876              0.157025           72.818182    524.933884                   0.978588                               0                               0                           0                9               23             45.0             30.0             14.0
```

## Binary comparison with Phase 1 Matching on exact shared dates

```text
 instrument_id  horizon  n_matched_dates  linear_log_loss  matching_log_loss  climatology_log_loss  linear_brier  matching_brier  climatology_brier
  BTCUSDT_SPOT        5             3041         0.702984           0.708421              0.694464      0.254346        0.257284           0.250647
  BTCUSDT_SPOT       20             2995         0.808243           0.734826              0.695431      0.284948        0.267941           0.251096
  ETHUSDT_SPOT        5             2980         0.717847           0.720198              0.694236      0.261082        0.262986           0.250542
  ETHUSDT_SPOT       20             2934         0.812640           0.773090              0.703185      0.295188        0.283002           0.254976
GOLD_FUT_YAHOO        5              173         0.806750           0.744262              0.694216      0.297855        0.274504           0.250535
GOLD_FUT_YAHOO       20              117         0.712658           0.734329              0.682159      0.258092        0.265350           0.244494
```

## Fold status

```text
fold_status
COMPLETE_CASE_COVERAGE_BELOW_80_PERCENT    4396
INSUFFICIENT_TRAIN_HISTORY                  280
NO_COMPLETE_OOS_ROWS                          7
OK                                          986
```

## Hyperparameter selection

```text
target_type  selected_config
binary       A                   208
             B                   285
quintile     A                   232
             B                   261
NaN          NaN                4683
```

## Feature coverage

- Feature audit rows: 528,777.
- Retained feature audit rows: 323,624.
```text
                           count      mean       min
instrument_id    retained                           
BRENT_FUT_YAHOO  False     17552  0.416746  0.000000
                 True      23944  0.935762  0.800000
BTCUSDT_SPOT     False     13806  0.372718  0.000000
                 True      12319  0.965363  0.800380
CNYRUB_TOM       False      2594  0.561789  0.000000
                 True      18635  0.950480  0.800197
COPPER_FUT_YAHOO False     27708  0.391167  0.000000
                 True      29907  0.919986  0.800000
ETHUSDT_SPOT     False      7831  0.367810  0.000000
                 True      11074  0.967408  0.800499
GOLD_FUT_YAHOO   False      4418  0.540225  0.000000
                 True      26179  0.973478  0.800000
IMOEX            False     42927  0.411848  0.000000
                 True      32628  0.933881  0.800000
NASDAQ100_INDEX  False     31350  0.149927  0.000000
                 True      58090  0.975819  0.800127
RGBI             False     25163  0.437978  0.000000
                 True      34292  0.929193  0.800000
SP500_INDEX      False     31804  0.158780  0.000000
                 True      76556  0.973368  0.800127
```

## Interpretation boundary

Train-fold climatology is a feature-free class-frequency reference, not a trained model. Matching comparisons use binary direction only because Phase 1 and Phase 2 quintile cutoffs are estimated on different feature-eligible training samples. Metrics are descriptive; no inference, multiplicity correction, portfolio metrics or Selector promotion are produced here.
