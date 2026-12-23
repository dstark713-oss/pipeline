# C9.4 — Confirmatory Walk-Forward Protocol

**Status:** implementation committed; owner synthetic validation pending. Real-data WF/OOS remains gated until synthetic PASS and explicit owner authorization.

## 1. Frozen scope

- Eight registered cells: two targets × FACTOR/RESIDUAL × H5/H20.
- Component feature vectors remain exactly \`C9_FEATURE_FREEZE_2026-12-23_V1\`.
- Labels remain the C9.3 sign of the next H eligible common component returns.
- No feature search, ablation, retuning, window search, model search or OOS-driven changes.
- Primary metric: paired OOS Log Loss. Secondary: Brier score and ROC-AUC.

## 2. Matched baseline feature pool

The matched baseline uses the original target's own raw log-return history, not C9 factor/residual estimates. Its feature families come from completed Stage-4 work:

- H4-A \`momentum_20\`: sum of the latest 20 usable close-to-close log returns.
- H4-A \`linreg_slope_60\`: OLS slope of the cumulative log-return path over 60 usable closes (59 close-to-close returns), in log-return-per-observation units.
- H3-B HAR-RV coordinates \`RV1\`, \`RV5\`, \`RV22\`: log of mean squared returns over the latest 1, 5 and 22 usable observations. These are scale descriptors, not intraday realized volatility.

The selection is frozen by semantic proximity and feature-count matching. Every cell has exactly the same number of input coordinates in the C9 model and the matched model:

| Target | Stream | Horizon | Frozen C9 count | Matched Stage-4 baseline vector |
|---|---|---:|---:|---|
| NASDAQ100_INDEX | FACTOR | H5 | 3 | MOMENTUM_20; SLOPE_60; LOG_RV22 |
| NASDAQ100_INDEX | FACTOR | H20 | 3 | MOMENTUM_20; SLOPE_60; LOG_RV22 |
| NASDAQ100_INDEX | RESIDUAL | H5 | 2 | MOMENTUM_20; LOG_RV22 |
| NASDAQ100_INDEX | RESIDUAL | H20 | 2 | MOMENTUM_20; LOG_RV22 |
| BTCUSDT_SPOT | FACTOR | H5 | 2 | MOMENTUM_20; LOG_RV22 |
| BTCUSDT_SPOT | FACTOR | H20 | 2 | SLOPE_60; LOG_RV22 |
| BTCUSDT_SPOT | RESIDUAL | H5 | 3 | SLOPE_60; LOG_RV5; LOG_RV22 |
| BTCUSDT_SPOT | RESIDUAL | H20 | 3 | SLOPE_60; LOG_RV5; LOG_RV22 |

The BTC FACTOR H20 baseline uses H4-A's 60-close slope as the closest available long-horizon directional descriptor to C9 MOM60. BTC RESIDUAL uses a slope and two HAR-RV scales as the closest Stage-4 pool analogue to robust trend and scale. Stage 4 contains no direct downside-asymmetry feature; no C9-derived downside coordinate is added to the baseline. This limitation is explicit.

All baseline coordinates are computed strictly from raw target returns completed before the forecast origin. The C9 and matched models use identical target/stream/horizon labels, exact origin keys, OOS dates, monthly folds, purge rule, fixed Logistic Regression parameters and train-only RobustScaler. The matched baseline therefore tests whether the component representation adds information beyond an own-series Stage-4 feature set, not whether one model receives more coordinates.

## 3. Model and walk-forward

- Logistic Regression, L2, \`C=1.0\`, \`solver=lbfgs\`, \`max_iter=2000\`, \`tol=1e-6\`, \`class_weight=None\`, \`random_state=29\`.
- RobustScaler with median/IQR, fit separately on training data only for each model and fold.
- Chronological expanding training; one OOS block per calendar month.
- Minimum 756 training observations after purge.
- Training row must satisfy both \`decision_date < test_month_start\` and \`future_end_date < test_month_start\`. Equality is purged.
- No random split, rolling training window, nested CV or hyperparameter search.
- Non-convergence is recorded and fails the technical gate; it is never silently accepted.

## 4. Inference and gates

For each prediction, paired improvement is \`baseline_log_loss - C9_log_loss\`; positive values favour C9.

- Newey-West/HAC mean test with Bartlett kernel and lag H−1 (4 for H5, 19 for H20).
- Holm FWER 5% across the fixed eight-cell family. Missing/invalid cells remain in the family with raw p=1.
- Four chronological OOS blocks, ordered by decision date and split into four contiguous near-equal observation groups.
- Per-cell gates: at least 500 OOS predictions; at least 100 predictions and 25 observations of each class in every block; at least 2% relative Log Loss improvement; Holm-adjusted p<0.05; improvement in at least 3/4 blocks; no block deterioration greater than 10%, including the latest block.
- Only \`SURVIVED\` or \`KILLED\` verdicts. Technical failures are \`KILLED\` with a technical reason and are not interpreted as statistical evidence of no effect.

Buy & Hold is reported separately for each original target over its OOS decision-date span using the full PIT-eligible target interval series from the canonical decision panel, not the factor-common matched component panel. Only target returns ending strictly after the first OOS decision date and no later than the final OOS decision date are compounded. Report cumulative return, CAGR and maximum drawdown. It is an economic reference, not a classifier or Log Loss comparator.

## 5. Checkpoint, resume and outputs

- Atomic checkpoint after every completed monthly fold; each checkpoint contains predictions from all cells for that month.
- Manifest binds component and feature-database fingerprints, feature version/vectors, baseline vectors, model parameters, minimum train support, purge rule and implementation fingerprint.
- Resume accepts only a contiguous chronological checkpoint prefix with an exact manifest match. Corrupt or incompatible checkpoints hard-fail.
- Local outputs: \`oos_predictions.csv\`, \`cell_inference.csv\`, \`stability_blocks.csv\`, \`buy_hold.csv\`, monthly checkpoints and manifest under \`data/gm_dataset/c9/confirmatory/\`.
- Committed output: \`docs/research/global_macro_trading/reports/c9/confirmatory_report.md\`.
- Runtime databases, predictions and checkpoints remain local and ignored by Git.

## 6. Validation boundary

Synthetic tests cover baseline semantics/count matching, exact origin alignment, target-return history, strict label-end purge, train-only scaling, monthly checkpoint/resume and manifest mismatch, HAC, Holm and all eight decision gates.

A synthetic PASS authorizes the owner to review the implementation and then separately authorize the real-data confirmatory WF/OOS. This design file and its implementation do not themselves authorize that run.
