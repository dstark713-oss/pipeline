# H1 pooled ML — H20 challenger design and implementation checkpoint

**Status:** Logistic Regression specification approved and implementation committed; local unit tests and SQLite experiment remain pending.  
**Scope:** pooled inter-class branch only. Intra-class/sector RS is a separate branch and begins after the pooled contour is completed.  
**Active horizon:** H20. The original simple-RS experiment's H5-primary/H20-secondary hierarchy remains unchanged in its historical design and report.

## 1. Agreed sequence

The user approved the following order:

1. Complete the **pooled inter-class contour** on H20.
2. Run the pooled Logistic Regression challenger.
3. Run the pooled Ridge challenger.
4. Compare the three candidates on common OOS dates and common ranking metrics:
   - frozen simple RS20;
   - pooled Logistic Regression;
   - pooled Ridge.
5. Close and document the pooled branch.
6. Only then begin the separate **intra-class/sector RS** branch, initially as a simple RS test. Its results must not be mixed into or used to rescue the pooled branch.

This is a research ordering decision, not a claim that the statistical result depends on the order. The order is chosen to keep the hypotheses and evidence streams isolated.

## 2. Research question

Does a parsimonious pooled model improve H20 cross-sectional identification of instruments with stronger subsequent relative performance, beyond the frozen simple RS20 ranking?

This is a fixed-universe cross-sectional selection hypothesis. It does not assert that equities, crypto, commodities, bonds and FX share one economic mechanism.

The ML layer is a challenger to an already tested deterministic ranking rule. A model fitting the target or improving an incompatible standalone metric is not sufficient. The relevant question is **incremental OOS ranking value over simple RS20**.

## 3. Evidence boundary and baseline status

The frozen simple inter-class RS20 study evaluated H5 and H20 under its original hierarchy:
- H5 was the original primary horizon and failed its predeclared gate.
- H20 was secondary and passed all three registered statistical metrics after Holm correction.
- The original hierarchy is not rewritten retrospectively. The user has made a forward-looking scope decision to continue the next research layer on H20.

The H20 result is a working continuation signal, not an untouched holdout, production-ready edge, portfolio backtest or executable P&L.

Reference:
- Simple-RS design: `stage1_h1_relative_strength_design.md`
- Simple-RS report: `stage1_h1_pooled_rs_report.md`

The simple RS20 result is the frozen benchmark. Do not alter its feature calculation, labels, date eligibility, metrics or inference to improve the ML comparison. The ML comparison must instead use a clearly reported common-date intersection.

## 4. Universe and point-in-time inputs

Fixed inter-class pool of ten instruments:
- Equities: IMOEX, Nasdaq 100, S&P 500.
- Crypto: BTC, ETH.
- Commodities: Brent, Copper, Gold.
- Singleton instruments: RGBI and CNY/RUB.

Retain the existing canonical decision panel, strict-prior feature cutoff, source-age rule, continuity checks and commodity `VENDOR_CONTINUOUS_ASSUMPTION`. No instrument removal, class reassignment, forward-fill, synthetic bars or zero-return imputation.

An ML decision date requires a complete ten-instrument feature cross-section and valid H20 forward targets for all ten instruments, consistent with the simple-RS benchmark. The binary LogReg training label additionally requires an unambiguous realized top-five cutoff; tied dates are excluded from LogReg fitting and proper-scoring evaluation, but may still be used for ranking evaluation if the continuous targets are valid.

## 5. Frozen initial feature pack

Exactly two predictors, calculated separately within each decision date over the eligible ten-name pool:

1. **RS20_rank:** cross-sectional percentile rank of trailing RS20, where RS20 is cumulative log return over the previous 20 usable observations.
2. **RS60_rank:** cross-sectional percentile rank of trailing RS60, where RS60 is cumulative log return over the previous 60 usable observations.

Use ascending average ranks for exact ties and the frozen percentile formula (average_rank - 1) / 9, mapping the ten-instrument cross-section to [0, 1]. Apply the same convention to RS20_rank, RS60_rank and Ridge's continuous H20 target. No ticker identity, class one-hot variables, interactions, REV-1, RS-5, volatility, lagged raw returns, macro markers or additional features.

No feature expansion, feature selection or hyperparameter search is included. The two predictors are fixed from the existing H1 hypothesis and simple-RS design, not selected from the ML OOS results.

## 6. Targets and model definitions

### 6.1 Primary model: pooled Logistic Regression

- Binary target: instrument belongs to the top 50% of realized H20 cumulative returns within the ten-name cross-section.
- With ten names and a unique cutoff, the five highest-return instruments receive label 1 and the other five label 0.
- If the realized fifth/sixth cutoff is tied, exclude the entire date from LogReg training and proper-scoring evaluation. Never resolve a tie by ticker order.
- Pooled L2 Logistic Regression with common coefficients across all instruments.
- Primary fixed regularization: L2 with C=10; no OOS tuning. C=10 is a deliberately frozen, relatively less restrictive starting point for the two-feature model, not an empirically optimized value.
- Run C=1 on the identical folds as a descriptive regularization-sensitivity control. It is not a second candidate, is not selected by OOS performance, is not passed to the Selector and does not add tests to the confirmatory family.
- StandardScaler is fitted on training rows only, then applied to the OOS month.
- Fixed implementation parameters: solver=lbfgs, fit_intercept=True, class_weight=None, max_iter=1000, tol=1e-8. L2 is the penalty type. A convergence warning invalidates that model's predictions for the affected monthly fold.
- Output: per-instrument H20 probability of belonging to the realized future top half.

LogLoss and Brier score are reported as model diagnostics against a fold-specific training-prevalence probability baseline. They are not directly compared with Ridge or simple RS20 and are not, by themselves, the pooled-branch advancement gate.

### 6.2 Challenger: pooled Ridge

- Continuous target: within-date percentile rank of realized H20 cumulative return across the ten instruments, using average ranks for ties and the same fixed [0, 1] percentile convention.
- Pooled Ridge regression with common coefficients across instruments.
- Fixed (alpha=1); no OOS tuning.
- Standardize predictors and target using training data only. Convert OOS predictions back to the target's percentile-rank scale.
- Output: per-instrument predicted H20 relative-performance percentile.

Ridge is a continuous-rank formulation, not a binary classifier. Its standalone loss is not directly comparable with LogReg's LogLoss/Brier. The common comparison is performed using the ranking metrics in Section 9.

## 7. Walk-forward protocol and leakage controls

- Strict chronological expanding walk-forward; no random split or shuffled rows.
- Initial training history: at least five calendar years of eligible historical decision dates and at least 800 usable training dates after target-cutoff-tie exclusions. The count is 800 decision dates/cross-sections, not 800 asset rows; each eligible date contributes ten rows. If either minimum is not reached, do not emit an OOS prediction.
- Refit model parameters at each calendar-month boundary. Parameters remain fixed within that OOS month.
- At each calendar-month refit, use only training dates whose maximum H20 target-end close across all ten instruments is strictly earlier than the first calendar day of the OOS month (the 00:05 UTC decision timestamp approximation). This is the purge rule; no label whose future interval overlaps the OOS month may enter training.
- Keep all ten instruments from a decision date in the same fold. Never split one cross-section across train and OOS.
- All scaling, target standardization and model fitting are train-only. No full-sample transformation or OOS tuning.
- LogReg training excludes ambiguous top-five label dates. Ridge training uses continuous percentile targets and retains dates with tied returns using average ranks.
- For model-to-model evaluation, retain only dates with valid predictions from all three candidates and valid canonical H20 targets. Publish the exact common prediction-date count and date range. Do not silently substitute each model's own larger sample.
- Rank IC uses the common prediction-date set. For Top5-All and Top5-Bottom5, form a second common set: a date is retained only if **all three candidates** have a unique fifth/sixth score cutoff. If any candidate has a cutoff tie, exclude that date from the Top-5 comparison for every candidate. This prevents candidate-specific tie coverage from changing the paired sample.
- Freeze each metric's common date set before inference. If an intersection is unexpectedly small, report the limitation; do not relax eligibility rules after seeing performance.

## 8. Date-level evaluation metrics

All three candidates produce a score that orders the ten instruments on each OOS date:
- simple RS20: frozen trailing RS20 score/rank;
- Logistic Regression: predicted probability of future top-half membership;
- Ridge: predicted future-return percentile.

Calculate the same date-level metrics for all three on the exact common OOS dates:

1. **Spearman Rank IC:** cross-sectional Spearman correlation between candidate score and realized H20 cumulative returns. Calculate per date, then analyze the date-level series. Do not stack all instrument-date rows into one pooled correlation.
2. **Top5-All spread:** mean realized H20 cumulative return of the candidate-selected five instruments minus the equal-weight mean realized return of all ten.
3. **Top5-Bottom5 spread:** mean realized H20 cumulative return of the candidate-selected five minus the mean of the remaining five.

For Top-5 spread metrics, exclude a date if the candidate score has an exact tie at the fifth/sixth selection cutoff. Never use ticker-order tie-breaking. Keep the date in Rank IC where average ranks make the statistic defined.

Additional diagnostics:
- top-five future top-half hit rate;
- LogReg LogLoss and Brier score on unambiguous binary-label dates, versus fold-specific training prevalence;
- per-instrument selection frequency and class-level diagnostics;
- annual and rolling metric series, coverage, tie frequency and prediction availability.

Class-level diagnostics identify heterogeneity; they do not authorize post-hoc class-specific models or rescue a failed pooled model.

## 9. Paired comparison and inference

The main comparison is paired and date-matched: each ML candidate is compared with simple RS20 on the same OOS dates and using the same metric.

- Preserve the complete canonical decision timeline, including missing metric dates.
- Use circular moving-block bootstrap over the full canonical decision calendar.
- Block length: 40 calendar days, matching the frozen simple-RS inference convention and respecting the overlapping H20 labels.
- Repetitions: 9,999.
- Fixed seed base: 20261215; record the exact seed and run metadata.
- Estimate paired date-level differences on the metric-specific common date set: ML metric minus simple-RS20 metric. Each candidate's paired comparison uses exactly the same dates for that metric.
- Report mean paired difference and two-sided percentile 95% confidence interval.
- Confirmatory family: two ML challengers (LogReg, Ridge) × two primary incremental metrics (Rank IC, Top5-All) = four one-sided positive-increment tests; Holm FWER correction, fixed family size four.
- Top5-Bottom5 is corroborating, not a substitute for either primary incremental metric.
- Minimum inferential coverage: 800 common valid date-level observations for each primary metric. Below this, the relevant comparison is inconclusive, not a pass.

The incremental statistical gate for a candidate requires, on the same common dates:
- positive mean paired improvement in Rank IC;
- positive mean paired improvement in Top5-All;
- lower bound of each two-sided 95% paired confidence interval above zero;
- Holm-adjusted one-sided p < .05 for both registered primary comparisons;
- no material temporal concentration or severe class/instrument instability that invalidates pooled interpretation.

No arbitrary absolute improvement threshold is invented here. The effect sizes and confidence intervals must be shown in their natural metric units so practical relevance can be judged transparently. If the user later requires a numeric minimum practical effect, it must be agreed before the run, not chosen after results.

## 10. Three-way comparison and decision rules

The final comparison table must contain all three candidates, evaluated on identical dates:

| Candidate | Score | Rank IC | Top5-All | Top5-Bottom5 | Coverage |
|---|---|---:|---:|---:|---:|
| Frozen simple RS20 | trailing RS20 | report | report | report | common dates |
| Pooled Logistic Regression | predicted top-half probability | report | report | report | common dates |
| Pooled Ridge | predicted H20 return percentile | report | report | report | common dates |

Interpretation:
- Compare LogReg and Ridge to simple RS20 through the registered paired tests, not by comparing unrelated standalone losses.
- Do not claim one ML model beats the other solely because their model-specific losses differ.
- If a model passes both primary incremental gates and remains temporally credible, it is an incremental pooled challenger.
- If neither passes, retain simple RS20 as the stronger/simpler current candidate; ML does not advance.
- If one passes, retain it alongside simple RS20 for the later Selector research, without treating it as production-ready.
- If both pass, preserve both until a separate, predeclared redundancy/joint-incremental test; do not select a winner from in-sample fit or headline metrics.
- If results are inconclusive, record inconclusive. Do not expand features, tune parameters or move the goalposts to force a winner.

The pooled branch is then documented and closed at this layer. Only after that closure does the separate intra-class/sector simple-RS study begin.

## 11. Complexity and explicit exclusions

This first pooled ML experiment contains:
- one fixed two-feature input pack;
- one pooled Logistic Regression;
- one fixed Ridge challenger;
- one H20 horizon;
- one expanding monthly walk-forward protocol;
- one paired, date-level comparison against frozen simple RS20.

Explicitly excluded:
- Elastic Net as an additional model in this first run;
- Boosting, Random Forest, deep learning, PPO/RL or transformers;
- feature selection, hyperparameter tuning, feature expansion or class-specific models;
- H5 re-testing or switching horizons after seeing results;
- portfolio Sharpe, Sortino, CAGR, MDD, equity curve, turnover, sizing, execution costs, strategy P&L or portfolio weights;
- post-hoc sign inversion, label redesign or tie-breaking;
- implementation or local execution claims based only on a documentation commit.

## 12. Implementation sequence and authorization boundary

The research sequence and complete Logistic Regression specification are approved. The Logistic Regression implementation and synthetic unit tests are committed; local test execution and the SQLite experiment have not yet been observed.

Implementation order:
1. Implement and test the pooled Logistic Regression module. Implementation is now committed at scripts/global_macro_research/h1_pooled_logreg.py, with tests at scripts/global_macro_research/tests/test_h1_pooled_logreg.py.
2. User runs the local tests and H20 experiment; review the resulting artifacts and freeze the LogReg evidence.
3. Implement and test the pooled Ridge module using the same panel, H20 target, folds and common-date contract.
4. User runs the local tests and H20 experiment; review the resulting artifacts.
5. Produce the three-way matched-date comparison and paired inference; review the result and close the pooled contour.
6. Begin the separate intra-class/sector simple-RS design and experiment.

The Logistic Regression implementation is committed under the user's explicit authorization. Commit presence does not imply that local tests or the SQLite experiment have run. Ridge implementation remains deferred until the LogReg artifacts are reviewed.


## 13. Approved Logistic Regression implementation checkpoint

The user approved the full specification on 2026-12-15. The implementation uses:
- Features: RS20_rank and RS60_rank; percentile formula (average_rank - 1) / 9, average ties.
- Target: binary realized H20 top-five membership; tied fifth/sixth target cutoff excludes the whole date from training and proper-scoring diagnostics, but not from ranking evaluation.
- Primary model: pooled L2 Logistic Regression, C=10, lbfgs, fit_intercept=True, class_weight=None, max_iter=1000, tol=1e-8.
- Train-only StandardScaler; monthly expanding WF; five calendar years and at least 800 eligible decision dates; H20 labels must mature strictly before the OOS month.
- C=1 runs on identical folds only as a descriptive sensitivity control. It is not a candidate, not an OOS winner-selection exercise and not an additional Selector input.
- Paired inference versus frozen simple RS20 uses the full canonical decision calendar, 40-calendar-day circular blocks, 9,999 repetitions and seed base 20261215. Holm adjustment remains pending until Ridge completes the four-test family.
- Local outputs: data/gm_dataset/h1_pooled_logreg/; report: stage1_h1_pooled_logreg_report.md.

Implementation and tests are committed. Neither local unit tests nor the user's SQLite experiment have been run or runtime-verified by the assistant.


## 14. Approved pooled Ridge implementation checkpoint

Ridge implementation and synthetic tests are committed:
- `scripts/global_macro_research/h1_pooled_ridge.py`
- `scripts/global_macro_research/tests/test_h1_pooled_ridge.py`

Frozen implementation: pooled Ridge alpha=1 on RS20_rank and RS60_rank, continuous within-date realized H20 percentile-rank target, average ties retained. Monthly expanding WF, minimum five calendar years and 800 training decision dates, strict H20 maturity purge. Predictor and target StandardScaler are train-only; OOS target predictions are inverse-transformed. Paired date-level Rank IC and Top5-All improvements versus simple RS20; full-calendar circular MBB block 40, 9,999 repetitions. Holm family four combines LogReg/Ridge × two primary incremental metrics and is finalized in the later three-way review.

Local tests and SQLite run are pending user execution. No runtime verification is claimed.

