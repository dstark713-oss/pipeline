# Level 1 Stage 4 — Model Training & Incremental Feature Value

**Status:** approved implementation design, 2026-12-04  
**Parent specification:** THREE_LEVEL_MODEL_RESEARCH_DESIGN_01.md  
**Scope:** Level 1 Stock Picking only. This stage trains and compares predictive models; it does not build Level 2 market regime or Level 3 sizing orchestration.

## 1. Research question

Do the existing candidate information families contain information that a model can use to improve out-of-sample cross-sectional ranking / future-leader identification?

The unit of value is the feature family's contribution to a model's OOS predictions. Standalone feature IC is diagnostic only and is never a feature admission gate. A feature can be useful through nonlinear conditions, interactions, or conditional information even when its unconditional standalone association is weak.

## 2. Tasks and labels

Run all nine approved Level 1 tasks separately:
- A: target_relative_return
- B: target_future_percentile
- C: target_future_top20
- Horizons: 5, 20 and 60 sessions.

Do not pool horizons or collapse A/B/C into a single target. Keep the existing Stage 1 target construction and Stage 3 temporal split windows unchanged.

## 3. Feature families available in the Stage 2 artifact

Stage 4 begins with the ten already-built Stage 2 features, grouped before model fitting:

| Family | Features | Role |
|---|---|---|
| Past returns | Five non-overlapping trailing-return blocks | Historical own-return structure |
| Cross-security | Beta 120 and residual returns 0–20 / 20–240 | Behavior relative to the PIT panel |
| Risk control | Sigma 60 | Risk context; not a standalone selection score |
| PIT liquidity | Current PIT liquidity rank | Liquidity / universe-position control |

The frozen reference_rs_240_60_rank is excluded from the ML input pool and remains an external benchmark.

This is a test of the current Stage 2 feature contract, not a claim that every family in the parent architecture has already been implemented. Activity surprise remains excluded under the DM-002 primary null result. The following candidate families are deferred because their feature construction is not in the current Stage 2 artifact: richer PIT membership/rank history, explicit panel-level cross-sectional context, and movement-magnitude × directional-composition features. They require a separate justified feature-design step, not opportunistic additions during this run.

## 4. Model ladder

A compact two-family ladder is fixed:
1. Linear / shrinkage: Ridge for A/B; regularized logistic regression for C.
2. Nonlinear: shallow histogram gradient boosting for A/B/C.

No broad algorithm tournament, hyperparameter sweep, feature window search or threshold optimization. Parameters are fixed in code. Any later tuning must be nested inside training data and separately approved.

## 5. Baselines and family value protocol

A constant no-skill baseline is evaluated on each test date. The frozen RS 240/60 rank is also scored as an external reference on the same complete-case cohort; it is never fed into the ML models and is not a pass/fail hurdle for individual feature families. Stage 3 random and equal-weight baselines remain portfolio-level comparators for the later economic evaluation.

All comparisons use the same complete-case feature cohort, date, target, horizon and fold. Paired date-level deltas are calculated for combined ML versus frozen RS, full versus family-ablation, and pairwise family models versus the better single-family model. No imputation is used. This sacrifices some coverage to prevent apparent model improvements from being caused by changing the evaluation sample.

Tests run in this order:
1. **Family-only:** fit one model per family. This establishes whether each information family can support useful predictions on its own. It is not the final conditional-value test.
2. **Combined pool:** fit on all ten Stage 2 features.
3. **Family ablation:** fit the combined model after removing one family at a time. Compare with the full model on identical OOS rows. This estimates the conditional contribution of a family given the others.
4. **Two-family interaction checks:** fit nonlinear tree models on each of the six possible pairs of families. These are exploratory checks for complementarity that a standalone test could miss.

The model can learn nonlinear interactions within the combined tree model. Pairwise models provide a bounded, predeclared check of whether a pair contains useful joint information. Because each pair model also contains both families' main effects, this is not an isolated interaction-effect estimate and does not prove a causal interaction.

No feature is rejected because its individual IC is weak. No family is accepted merely because its family-only model performs well. Conditional contribution, repeatability across folds and model class matter.

## 6. Validation and leakage controls

- Use the existing chronological expanding-window fold manifest.
- For each horizon, train only on dates whose labels mature strictly before the first test formation date, as encoded in Stage 3 train_end_index_exclusive.
- Test on the exact fold dates. The code asserts the training boundary does not cross the test start.
- All feature columns must be present. No forward fill, imputation, or partial feature rows.
- Feature ranks are already calculated cross-sectionally within formation-date PIT cohorts in Stage 2; no cross-date scaling is fitted on test data. Standardization for linear models is fitted within each training fold only.
- Fit every model independently within each fold/target/horizon/specification.
- The four OOS blocks are reported separately. The final Stage 3 block is evaluated only after the protocol is frozen and is never used for tuning.
- The Stage 3 final block was already inspected for baseline outcomes; it is therefore a frozen evaluation block, not an untouched independent confirmation sample. Independent confirmation requires genuinely later data or a new predeclared procedure.

## 7. Metrics

Metrics are calculated within each formation date, then averaged across dates. The date is the evaluation unit; securities inside a cross-section are not treated as independent temporal observations.

- A/B: daily Spearman correlation between predictions and target; mean target among the ten highest model scores; top-10 lift over the same date's cohort mean.
- C: daily average precision, ROC-AUC, log loss and top-10 precision.
- Report sample size and number of valid dates for every fold/specification.
- Compare models only within the same target, horizon, fold, algorithm and evaluation cohort.
- Higher is better for Spearman, top-10 lift, AP, ROC-AUC and precision; lower is better for log loss.

This stage produces descriptive predictive evidence. Dependence-aware uncertainty, multiplicity correction, and the final statistical gate are a separate inference stage. Economic portfolio evaluation (TOP10 vs frozen RS/random, turnover, liquidity, costs and capacity) is also separate and must not be inferred from these model metrics.

## 8. Persisted outputs

Local, ignored artifacts under data/interim/stock_picking/models/:
- daily_model_metrics.parquet: date-level metrics for all feature specifications.
- model_summary.parquet: fold-level means/medians, including constant and external RS baselines.
- incremental_comparisons.parquet: paired date-level combined-ML-vs-frozen-RS, full-vs-ablation, and pair-vs-best-single deltas; positive values always favor the richer specification.
- combined_model_predictions.parquet: security-level predictions from the full combined model only, for downstream model review and economic evaluation.
- run_metadata.json: source revisions/shape/counts and protocol notes.

Human-readable review generated at docs/research/models/results/stock_picking/LEVEL1_STAGE4_MODEL_REVIEW.md. Commit the report only after local execution and review; never commit machine Parquets.

## 9. Stop conditions and interpretation

- A family-only result is not sufficient for acceptance.
- A family that improves one fold but damages the others is not robust evidence.
- A family may be valuable conditionally even when its family-only model is weak; interpret the full-vs-ablation and pairwise interaction results together.
- If the nonlinear model does not add stable OOS value over the linear model, retain the simpler model.
- If no specification shows repeatable predictive value, do not force a winner. Preserve the negative result and revisit the information hypothesis.
- Do not use the final block to revise feature definitions, model parameters or thresholds.
