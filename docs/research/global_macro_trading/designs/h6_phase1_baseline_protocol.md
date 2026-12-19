# H6 Phase 1 — Baseline protocol

**Status:** IMPLEMENTED / USER-RUN / UNIT TESTS PASS (10/10). Descriptive results are recorded in the research journal; the Random TOP-5 realized-outcome summary remains unreviewed because its local aggregate was not included in the pasted report.  
**Scope:** owner-authored H6 design only. No ChatGPT shared-state model or Qwen model is included in this phase.

## 1. Baseline inventory

There is one conditional historical-analogue model, called **Matching**. It is not split into separate nearest-neighbour, conditional-distribution, and median baselines: those are parts of the same procedure.

The required **Random TOP-5** is a separate descriptive chance benchmark. It is not a trained model, inferential test, portfolio simulation, or source of a survival verdict.

## 2. Matching input

Per target ticker, one fixed four-coordinate vector is used:

1. Own cumulative log return over the prior five usable observations.
2. Own cumulative log return over the prior twenty usable observations.
3. Own sample standard deviation over the prior 63 usable returns.
4. The selected EDA-approved external source's return over the exact same latest one-observation close-to-close interval as the target's latest return.

The external source map is fixed in code from the accepted Layer 1 matching register. The fourth coordinate is missing unless the source interval's start and end close dates exactly match the target interval. No forward-fill, nearest-date substitution, or synthetic interval is allowed.

All return windows must be complete and remain inside one processed continuity segment. Commodity series retain the existing VENDOR_CONTINUOUS_ASSUMPTION.

## 3. Historical analogue search

- Per-ticker, separate H5 and H20 target histories.
- Monthly expanding walk-forward folds.
- A training row is eligible only when its decision date is before the test fold and its target end close date is strictly before the first decision date of the test fold.
- Scaling is median/IQR, fitted on the training fold only. If IQR is numerically zero, use training standard deviation; if that is also zero, use 1.
- Euclidean distance on the four scaled coordinates.
- Fixed k=50 nearest historical analogues; folds require at least 252 eligible training rows. No adaptive k.
- The model emits the empirical conditional distribution of neighbor returns: median return, probability of positive/non-positive return, and quintile probabilities.
- Quintile cutoffs are the 20/40/60/80% quantiles of training-fold target returns. Ties are assigned deterministically with searchsorted(..., side="right").

The fixed k and minimum history are design choices, not empirically optimized hyperparameters. They must not be tuned against OOS outcomes.

## 4. Targets and outputs

H5 and H20 cumulative future log returns are retained as the underlying conditional distribution. Derived outputs:
- Binary direction: positive versus non-positive return. Exact zero is classified as non-up for the descriptive binary metric.
- Return quintile: five training-fold-relative bins.

OOS metrics are descriptive only:
- Median-return MAE and RMSE.
- Direction Brier score and 0.5-threshold accuracy.
- Quintile log loss and accuracy.
- Neighbor distance and training sample size.

No statistical test, multiplicity adjustment, portfolio metric, PnL, or model-survival verdict is produced in Phase 1.

## 5. Random TOP-5 benchmark

For every decision date and horizon, one seeded random sample of five tickers is selected from the target universe with a usable close already observed by that decision date; this benchmark is independent of matching-feature availability. Future-label availability is not used to select names. If a selected ticker has no realized H5/H20 label, it remains in the selected list and is counted as missing; realized mean/median are calculated only over observed selected outcomes. The selected tickers and both eligibility/realization counts are retained for auditability.

This is a single reproducible random draw per date/horizon, not a Monte Carlo distribution and not a formal test. It is a chance reference only.

## 6. Data integrity

- Source databases are opened read-only.
- Canonical decision-panel metadata must match the processed database.
- Decision-time features use only closes strictly before the decision date.
- Future labels are used only after their target intervals end.
- Training labels must end strictly before the OOS fold begins.
- Duplicate decision dates mapping to the same target source close are deduplicated to avoid stale-repeat weighting.
- Exact interval matching is required for the external coordinate.
- No missing feature is imputed.

## 7. Execution and interpretation

Run unit tests:

~~~powershell
python -m unittest scripts.global_macro_research.h6.tests.test_baselines -v
~~~

Run the baseline experiment:

~~~powershell
python -m scripts.global_macro_research.h6.run_baselines
~~~

Default local outputs are written to data/gm_dataset/h6_baselines/. The experiment report and CSV outputs are generated locally and are not committed automatically. Empirical conclusions are added to the research journal only after inspecting the actual run outputs.

## 8. Explicit limitations

The one-observation exact external interval may reduce usable matching coverage, especially across different market calendars. The feature-availability diagnostic is therefore mandatory. If coverage is poor, the rule is not silently relaxed; any change requires owner approval and a revised registered protocol.

The random TOP-5 benchmark is not statistically meaningful from a single draw and must not be presented as inferential evidence. It is retained because the owner explicitly requested a random-purchase baseline.

This document freezes the Phase 1 method. User-run descriptive results and limitations are recorded in `docs/research/global_macro_trading/JOURNAL.md`. The Random TOP-5 benchmark was executed (11,520 date/horizon draws), but its realized mean/median aggregate was not present in the pasted report and is not interpreted here. No inferential or survival claim is made.
