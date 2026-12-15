# Stage 2 / Batch 2 — joint H5 primary inference

Three-test confirmatory family; Holm FWER 5%. A statistically and practically passing result remains pending temporal-stability review before SURVIVED is assigned.

## P2.1 → IMOEX
- Relative OOS MSE reduction: -1.113%
- Raw one-sided p: 0.8858
- Holm-adjusted p: 1
- Five-year positive periods: 1 / 4
- Preliminary status: KILLED

## P2.1 → CNYRUB_TOM
- Relative OOS MSE reduction: -0.106%
- Raw one-sided p: 0.9395
- Holm-adjusted p: 1
- Five-year positive periods: 1 / 3
- Preliminary status: KILLED

## P2.2 → IMOEX
- Relative OOS MSE reduction: -0.096%
- Raw one-sided p: 0.9252
- Holm-adjusted p: 1
- Five-year positive periods: 0 / 3
- Preliminary status: KILLED

## Decision rule
- KILLED if Holm-adjusted p >= 0.05, relative OOS MSE reduction < 1%, or a primary result is unavailable.
- If both statistical and MDE criteria pass, temporal stability must be reviewed using annual and five-year diagnostics before assigning SURVIVED.
- H20 is secondary and cannot rescue H5.
