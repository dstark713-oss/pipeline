# H4-A2 — Conditional sign-randomization sensitivity design

**Status:** implementation committed; local execution pending.

## Why this check

The first H4-A2 report found strong full-sample segmented Ljung–Box statistics using a summed chi-square approximation across continuity segments. Before opening an OOS predictor study, run a separate null-randomization sensitivity check that retains the observed absolute-return path.

A conventional moving-block bootstrap of the observed signed returns is not used as the null generator: it would preserve much of the serial dependence under examination and therefore would not impose the null.

## Frozen scope

- Instrument: CNYRUB_TOM only.
- Input: existing processed SQLite, read-only; no EDA rerun, rebuild, or raw CSV transfer.
- Reuse the same signed log-return construction and continuity labels as the original H4-A2 diagnostic.
- Statistics: sum of within-segment Ljung–Box Q statistics at Q(5), Q(10), Q(20).
- Fixed family: the same three full-sample tests; Holm correction across three randomization p-values.
- 9,999 Monte Carlo repetitions per lag; base seed 29; deterministic lag seed = 29 + lag.
- For each repetition, within each continuity segment, permute the observed signs across the fixed absolute-return path. Keep each segment's positive/negative/zero sign counts, every absolute return, date position, missing position, and continuity segment unchanged.
- One-sided upper-tail Monte Carlo p-value: (1 + number of randomized Q statistics >= observed Q) / (B + 1).

## Null and assumptions

This is a conditional sign-permutation test. Its null is stronger and different from the generic null of zero autocorrelation: sign assignments are exchangeable across dates within each continuity segment, conditional on the observed magnitude path and that segment's sign counts. It preserves the exact absolute-return sequence, including volatility clustering, and preserves segment-level sign imbalance while destroying chronological sign ordering.

The test is not assumption-free. Chronological sign-magnitude dependence or other sign non-exchangeability can invalidate the conditional permutation interpretation. Therefore, report it as a sensitivity check alongside the original segmented chi-square Ljung–Box result, not as a replacement or a universal robust p-value.

## Decision boundary

- If the fixed Holm family survives this check, the evidence for signed serial structure is strengthened under the conditional within-segment sign-exchangeability null.
- If it does not, the original asymptotic result is not robust to this alternative null construction; do not proceed automatically.
- Neither outcome proves predictive usefulness. Any rolling-ACF OOS predictor requires a separate frozen design and approval.
- No predictive model, parameter tuning, trading rule, strategy, or portfolio test is included.

## Runtime

```powershell
python -m unittest scripts.global_macro_research.tests.test_h4_a2_sign_randomization -v
python -m scripts.global_macro_research.h4_a2_sign_randomization
```

The script writes a compact Markdown report and one JSON summary under `data/gm_dataset/h4_a2_ljung_box/`. No raw daily rows are required for review.
