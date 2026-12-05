# Panel Direction — Stage 4 Model Training Report

## Scope
Trained the pre-registered Logistic Regression and Gradient Boosting candidates on the exact Stage 3 expanding walk-forward folds.
This report records implementation and artifact integrity only. It does not select a model, claim predictive skill, test significance, or evaluate economics.

## Frozen experiment family
- Algorithms: Logistic Regression and HistGradientBoostingClassifier.
- Six frozen feature specifications from config.py; horizons H=5/20/60.
- Five chronological OOS folds per horizon; 180 independent fits in total.
- No tuning, feature search, calibration, probability post-processing, or economic simulation.

## Fit and prediction integrity
- Completed fits: 180 (expected 180).
- OOS prediction rows: 98,124.
- Unique model/spec/horizon/fold combinations: 180.
- Probability range: [0.04238087, 0.97328523].
- All model probabilities finite and within [0,1]: True.
- Every candidate uses the exact Stage 3 OOS keys and unchanged Stage 3 baseline values.
- Stage 3 fold manifest, date-level role assignments and baseline predictions were reconstructed and compared before fitting.

## Fold-level fit counts
 horizon  fold  fits  n_train  n_oos
       5     1    12     2434    550
       5     2    12     2984    550
       5     3    12     3534    542
       5     4    12     4076    550
       5     5    12     4626    545
      20     1    12     2366    548
      20     2    12     2914    548
      20     3    12     3462    540
      20     4    12     4002    548
      20     5    12     4550    546
      60     1    12     2202    544
      60     2    12     2746    544
      60     3    12     3290    536
      60     4    12     3829    544
      60     5    12     4370    542

## Frozen model parameters
{
  "logistic_regression": {
    "class": "LogisticRegression",
    "penalty": "l2",
    "C": 1.0,
    "solver": "lbfgs",
    "max_iter": 2000,
    "tol": 0.0001,
    "class_weight": null,
    "preprocessing": "median_imputation+standard_scaling"
  },
  "gradient_boosting": {
    "class": "HistGradientBoostingClassifier",
    "loss": "log_loss",
    "learning_rate": 0.05,
    "max_iter": 100,
    "max_leaf_nodes": 7,
    "min_samples_leaf": 50,
    "l2_regularization": 1.0,
    "early_stopping": false,
    "random_state": 20261206,
    "preprocessing": "median_imputation"
  }
}

## Preprocessing and missingness
- Logistic Regression: median imputation and standard scaling fit on each training fold only.
- Gradient Boosting: median imputation fit on each training fold only; no scaling.
- A feature entirely missing in a training fold causes a hard failure.
- Per-fit training feature missingness is recorded in the local fit manifest.

## Warnings
- Fits with non-empty warnings: 90.
- Logistic Regression convergence warnings cause a hard failure; no failed fit is silently replaced.

## Local artifacts
- Predictions: C:\Users\Danil\Desktop\pipeline\data\interim\panel_direction\model_predictions.parquet
- Fit manifest: C:\Users\Danil\Desktop\pipeline\data\interim\panel_direction\model_fit_manifest.csv
- Run metadata: C:\Users\Danil\Desktop\pipeline\data\interim\panel_direction\stage4_run_metadata.json
- Raw machine artifacts remain local and ignored by Git. Push this Markdown report for review.

## Boundary
Stage 4 is a training and OOS probability-generation stage only. Stage 5 owns Brier Skill, log loss, calibration, dependence-aware inference and multiplicity correction. No model winner or economic value is asserted.
