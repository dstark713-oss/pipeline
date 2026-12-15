# Stage 2 / Batch 2 — frozen scope

Status: APPROVED / FROZEN — 2026-12-15.

Batch 2 tests two independent hypotheses:
- P2.1: Copper confirmation of large Brent moves → conditional forward returns of IMOEX and CNYRUB_TOM.
- P2.2: Brent × CNYRUB_TOM interaction → IMOEX forward returns.

Frozen design documents:
- [P2.1](../designs/stage2_p2_1_frozen_design.md)
- [P2.2](../designs/stage2_p2_2_frozen_design.md)

## Confirmatory family
Three H5 tests: P2.1→IMOEX, P2.1→CNYRUB_TOM, P2.2→IMOEX. Holm FWER 5%. H20 is secondary and cannot rescue H5.

## Shared protocol
- Decision timestamp 00:05 UTC; strictly-prior features.
- OLS baseline versus extended models; monthly expanding walk-forward.
- Minimum 756 complete training observations; purge full forward target intervals.
- Matched OOS dates; MDE 1% relative OOS MSE reduction.
- Paired circular moving-block bootstrap: 9,999 reps, block 40, seed 29.
- Predictor max age 3 calendar days.
- No forward-fill, row-shift, synthetic zeros, feature/window/lag search, or portfolio sizing.

## Data gate
Stage 0 broad audit is reused. Batch 2 gate is narrow: lineage, required instrument availability, common-calendar coverage, feature freshness, target coverage, and vendor-roll discontinuity review for Brent/Copper. Unresolved vendor-roll ambiguity blocks the affected hypothesis before modeling. Inputs are read-only; no SQLite mutation.

## Outputs
Machine-readable data and results under data/gm_dataset/stage2_batch2/, stage2_p2_1/, and stage2_p2_2/. Human-readable reports under docs/research/global_macro_trading/reports/.
