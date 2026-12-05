# Panel Direction — Stage 3 Validation Infrastructure

## Scope
Chronological expanding walk-forward folds and OOS baseline predictions only.
No predictive model is trained. No statistical-skill gate or economic evaluation is performed.

## Frozen split rules
- Initial history fraction: 50.0%
- Sequential OOS block fraction: 10.0% of formation dates
- Expanding training window; contiguous, non-overlapping OOS blocks; no shuffling.
- Separate fold construction for H=5, H=20 and H=60.
- A training label is eligible only when its target_date is strictly earlier than the first OOS formation date.
- This maturity rule purges at least H formation sessions immediately before each OOS block.
- Invalid target labels are excluded from both training and OOS scoring.
- The same OOS observations are used for both baseline predictions.

## Frozen model comparison family
Both Logistic Regression and Gradient Boosting are pre-specified for each feature specification:
- Core
- Core + DD240
- Core + B20
- Core + DownShare60
- Core + QS20
- Core + rho60

The model comparison family is fixed at 2 algorithms × 6 feature specifications × 3 horizons.
No feature/model search or tuning is performed in Stage 3.

## Baselines
- Prevalence: constant probability equal to the matured training-fold positive-label share.
- Sign-last-block: predict positive when R(0,5) > 0, otherwise non-positive; if R(0,5) is missing, fall back to training prevalence.

## Fold manifest
 horizon  fold train_start  train_end purge_start  purge_end test_start   test_end  train_n  purged_n  test_n
       5     1  2005-04-06 2015-12-28  2015-12-29 2016-01-06 2016-01-11 2018-03-15     2434         5     550
       5     2  2005-04-06 2018-03-07  2018-03-09 2018-03-15 2018-03-16 2020-05-19     2984         5     550
       5     3  2005-04-06 2020-05-12  2020-05-13 2020-05-19 2020-05-20 2022-08-15     3534         5     542
       5     4  2005-04-06 2022-08-08  2022-08-09 2022-08-15 2022-08-16 2024-10-10     4076         5     550
       5     5  2005-04-06 2024-10-03  2024-10-04 2024-10-10 2024-10-11 2026-11-26     4626         5     545
      20     1  2005-04-06 2015-11-25  2015-11-26 2015-12-23 2015-12-24 2018-02-28     2366        20     548
      20     2  2005-04-06 2018-01-30  2018-01-31 2018-02-28 2018-03-01 2020-04-29     2914        20     548
      20     3  2005-04-06 2020-04-01  2020-04-02 2020-04-29 2020-04-30 2022-07-26     3462        20     540
      20     4  2005-04-06 2022-06-28  2022-06-29 2022-07-26 2022-07-27 2024-09-18     4002        20     548
      20     5  2005-04-06 2024-08-21  2024-08-22 2024-09-18 2024-09-19 2026-11-11     4550        20     546
      60     1  2005-04-06 2015-09-01  2015-09-02 2015-11-25 2015-11-26 2018-01-24     2202        60     544
      60     2  2005-04-06 2017-10-26  2017-10-27 2018-01-24 2018-01-25 2020-03-20     2746        60     544
      60     3  2005-04-06 2019-12-19  2019-12-20 2020-03-20 2020-03-23 2022-06-09     3290        60     536
      60     4  2005-04-06 2022-02-15  2022-02-16 2022-06-09 2022-06-10 2024-07-30     3829        57     544
      60     5  2005-04-06 2024-05-03  2024-05-06 2024-07-30 2024-07-31 2026-09-15     4370        60     542

## OOS baseline summary
 horizon  fold  n_oos  positive_share  prevalence_probability  sign_baseline_coverage
       5     1    550        0.621818                0.546015                1.000000
       5     2    550        0.550909                0.559651                1.000000
       5     3    542        0.557196                0.557159                0.992620
       5     4    550        0.596364                0.557164                1.000000
       5     5    545        0.460550                0.562473                1.000000
      20     1    548        0.695255                0.573119                1.000000
      20     2    548        0.485401                0.593342                1.000000
      20     3    540        0.587037                0.574812                0.992593
      20     4    548        0.600365                0.577711                1.000000
      20     5    546        0.421245                0.579780                1.000000
      60     1    544        0.738971                0.568120                1.000000
      60     2    544        0.545956                0.603059                1.000000
      60     3    536        0.643657                0.604559                0.992537
      60     4    544        0.582721                0.608253                1.000000
      60     5    542        0.378229                0.608924                1.000000

## Outputs
- Local fold manifest: C:\Users\Danil\Desktop\pipeline\data\interim\panel_direction\validation\walk_forward_folds.csv
- Exact train/purge/OOS row assignments: C:\Users\Danil\Desktop\pipeline\data\interim\panel_direction\validation\fold_assignments.csv
- Local OOS baseline predictions: C:\Users\Danil\Desktop\pipeline\data\interim\panel_direction\validation\baseline_oos_predictions.parquet
- Machine outputs remain local and should not be committed.

## Research-wide multiplicity note
Stage 3 freezes the comparison family and split schedule. Stage 4/5 inference must correct across the complete pre-specified model/feature/horizon comparison family and separately account for already viewed EDA2 and Level 2 evidence in the research-wide interpretation. The latter must not be silently treated as fresh independent discovery.
