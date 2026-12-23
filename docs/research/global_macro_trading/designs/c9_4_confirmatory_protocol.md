# C9.4 — Confirmatory Walk-Forward Protocol

**Status:** implementation committed; owner synthetic validation pending. Real-data WF/OOS remains gated until synthetic PASS and explicit owner authorization.

## 1. Frozen scope

- Eight registered cells: two targets × FACTOR/RESIDUAL × H5/H20.
- Component feature vectors remain exactly \`C9_FEATURE_FREEZE_2026-12-23_V1\`.
- Labels remain the C9.3 sign of the next H eligible common component returns.
- No feature search, ablation, retuning, window search, model search or OOS-driven changes.
- Primary metric: paired OOS Log Loss. Secondary: Brier score and ROC-AUC.

## 2. Matched baseline feature pool

Stage 4 in the Level 1 research track begins from the ten already-built Stage 2 features: five non-overlapping past-return blocks; beta 120 and residual-return blocks 0–20 / 20–240 against a lagged-PIT leave-one-out constituent benchmark; sigma 60; and current PIT liquidity rank. See `docs/research/models/LEVEL1_STAGE4_MODEL_TRAINING_DESIGN_01.md` and `LEVEL1_STAGE2_FEATURES_DESIGN.md`.

For the two standalone C9 targets (NASDAQ100_INDEX and BTCUSDT_SPOT), the closest directly applicable Stage-4 coordinates are the own-return blocks and sigma 60. The Stage-4 cross-security beta/residual features require a PIT leave-one-out constituent benchmark, which is not defined for these standalone target series. The Stage-4 PIT liquidity rank is also not defined for these targets. Neither family is replaced with an invented proxy.

Stage 2 cross-sectionally rank-transforms its ten features among the PIT TOP50 stock universe on each formation date. C9 has no comparable PIT TOP50 cohort for either standalone target. Ranking across the two targets or the five macro instruments would change the Stage-2 universe and create an arbitrary transformation. The C9 matched baseline therefore retains the raw Stage-2 feature operators and uses the same train-only RobustScaler as the C9 model; this is an explicit domain adaptation, not a claim to reproduce Stage-2 cross-sectional rank values.

The selected baseline features are computed from the original target's raw log-return history, not C9 FACTOR/RESIDUAL estimates:
- `RET_BLOCK_0_5`: sum of the latest 5 usable target log returns.
- `RET_BLOCK_20_60`: sum of returns 20–59 observations before the origin.
- `RET_BLOCK_60_120`: sum of returns 60–119 observations before the origin.
- `RET_BLOCK_0_20`: sum of Stage-2 blocks 0–5 and 5–20, equivalently the latest 20 returns.
- `RET_BLOCK_0_60`: sum of Stage-2 blocks 0–5, 5–20 and 20–60, equivalently the latest 60 returns.
- `SIGMA_60`: `sqrt(sum(r²))` over the latest 60 adjacent target log returns, matching the Stage-2 risk-control definition.

The selection is frozen by semantic proximity and feature-count matching. Every cell has exactly the same number of input coordinates in the C9 model and the matched model:

| Target | Stream | Horizon | Frozen C9 count | Matched Stage-4 baseline vector |
|---|---|---:|---:|---|
| NASDAQ100_INDEX | FACTOR | H5 | 3 | RET_BLOCK_0_5; RET_BLOCK_20_60; SIGMA_60 |
| NASDAQ100_INDEX | FACTOR | H20 | 3 | RET_BLOCK_0_5; RET_BLOCK_20_60; SIGMA_60 |
| NASDAQ100_INDEX | RESIDUAL | H5 | 2 | RET_BLOCK_0_20; SIGMA_60 |
| NASDAQ100_INDEX | RESIDUAL | H20 | 2 | RET_BLOCK_0_20; SIGMA_60 |
| BTCUSDT_SPOT | FACTOR | H5 | 2 | RET_BLOCK_0_20; SIGMA_60 |
| BTCUSDT_SPOT | FACTOR | H20 | 2 | RET_BLOCK_0_60; SIGMA_60 |
| BTCUSDT_SPOT | RESIDUAL | H5 | 3 | RET_BLOCK_0_60; RET_BLOCK_60_120; SIGMA_60 |
| BTCUSDT_SPOT | RESIDUAL | H20 | 3 | RET_BLOCK_0_60; RET_BLOCK_60_120; SIGMA_60 |

The BTC FACTOR H20 vector uses the 0–60 own-return block as the closest Stage-4 directional analogue to C9 MOM60. BTC RESIDUAL has no direct downside-asymmetry feature in the Stage-4 pool; its fixed baseline uses the nearest available short/long own-return context and sigma 60. This limitation is disclosed rather than patched with a C9-derived feature.

All baseline coordinates are computed from the full PIT-eligible raw target return series in the canonical decision panel, not only the factor-common component rows. This preserves target-only intervals such as BTC weekends. At each C9 origin, an interval is usable only when its interval end is strictly before the origin decision date and its canonical availability decision date is no later than that origin. Histories reset at a genuine interval-adjacency break; no missing interval is bridged. The C9 and matched models use identical target/stream/horizon labels, exact origin keys, OOS dates, monthly folds, purge rule, fixed Logistic Regression parameters and train-only RobustScaler. The matched baseline therefore tests whether the component representation adds information beyond the applicable Stage-4 own-return/risk-control feature pool, not whether one model receives more coordinates.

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

- Newey-West/HAC mean test with Bartlett kernel and lag H−1 (4 for H5, 19 for H20). HAC lags use the canonical common-interval sequence index from the component panel; missing/invalid forecast origins remain gaps and are never compressed into adjacent observations.
- Holm FWER 5% across the fixed eight-cell family. Missing/invalid cells remain in the family with raw p=1.
- Four chronological OOS blocks, ordered by the canonical component-panel interval sequence index (decision date as tie-breaker) and split into four contiguous near-equal observation groups. Each block reports its sequence start/end and the number of missing canonical positions.
- Per-cell gates: at least 500 OOS predictions; at least 100 predictions and 25 observations of each class in every block; at least 2% relative Log Loss improvement; Holm-adjusted p<0.05; improvement in at least 3/4 blocks; no block deterioration greater than 10%, including the latest block.
- Only \`SURVIVED\` or \`KILLED\` verdicts. Technical failures are \`KILLED\` with a technical reason and are not interpreted as statistical evidence of no effect.

Buy & Hold is reported separately for each original target over its OOS decision-date span using the full PIT-eligible target interval series from the canonical decision panel, not the factor-common matched component panel. Only target returns ending strictly after the first OOS decision date and no later than the final OOS decision date are compounded. Report interval count and continuity breaks; cumulative return, CAGR and maximum drawdown are withheld if the selected interval sequence is incomplete. It is an economic reference, not a classifier or Log Loss comparator.

## 5. Checkpoint, resume and outputs

- Atomic checkpoint after every completed monthly fold; each checkpoint contains predictions from all cells for that month.
- Manifest binds component and feature-database fingerprints, feature version/vectors, baseline vectors, model parameters, minimum train support, purge rule and implementation fingerprint.
- Resume accepts only a contiguous chronological checkpoint prefix with an exact manifest match. Corrupt or incompatible checkpoints hard-fail.
- Local outputs: \`oos_predictions.csv\`, \`cell_inference.csv\`, \`stability_blocks.csv\`, \`buy_hold.csv\`, monthly checkpoints and manifest under \`data/gm_dataset/c9/confirmatory/\`.
- Committed output: \`docs/research/global_macro_trading/reports/c9/confirmatory_report.md\`.
- Runtime databases, predictions and checkpoints remain local and ignored by Git.

## 6. Validation boundary

Synthetic tests cover baseline semantics/count matching, exact origin alignment, target-return history, strict label-end purge, train-only scaling, monthly checkpoint/resume and manifest mismatch, HAC, Holm and all eight decision gates.

A synthetic PASS is a prerequisite, not an automatic execution trigger. The owner must explicitly invoke the real-data runner with `--confirm-oos`; direct programmatic execution also requires `authorized=True`. This prevents accidental real-data WF/OOS before the synthetic suite passes.
