# H6 M1 — confirmatory inference

- Fixed family size: 140
- Holm FWER alpha: 0.05
- M1 joint tests available: 80 / 80
- M1 Holm rejections: 0 / 80
- Regression outcome is the realized OOS cumulative target minus its fold-specific unconditional train mean, computed after target-end purge and source-close deduplication.
- Regressors are an intercept and the first K-1 fold-aligned OOS posterior coordinates; the omitted Kth coordinate is redundant because posterior probabilities sum to one.
- Newey-West HAC uses a Bartlett kernel and lag H-1. The time grid retains original OOS decision-date positions when target observations are missing; gaps are not compressed.
- All 140 registered hypotheses remain in the Holm family. M2/M3 are unavailable at this M1 stage and retain p=1; unavailable M1 tests also retain p=1.
- This report does not apply the local period-stability gates or assign M1-A/M1-B SURVIVED/KILLED verdicts.

## M1 results by branch

| Branch | Tests | Tested | Holm p<0.05 |
|---|---:|---:|---:|
| M1-A | 40 | 40 | 0 |
| M1-B | 40 | 40 | 0 |

## Status counts

- TESTED: 80
- NOT_IMPLEMENTED_IN_M1_STAGE: 60

The CSV is the authoritative machine-readable result; no hypothesis was removed from the fixed family.
