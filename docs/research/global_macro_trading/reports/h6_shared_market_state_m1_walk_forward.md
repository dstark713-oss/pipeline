# H6 M1 — monthly expanding walk-forward artifacts

- Generated UTC: 2026-12-21T15:01:47.272736+00:00
- Decision dates: 13,484
- Monthly test folds: 443
- This runner performs real-data monthly train/OOS PCA-GMM fits. It does not calculate confirmatory p-values, Holm-adjusted inference or survival verdicts.
- Train posterior/target rows are saved separately for profile construction; target purge and source-close deduplication are applied by the profile builder, not by this WF artifact writer.

## Fold diagnostics

| Branch | K | Folds | Median train rows | Median OOS rows | Median low-confidence share | Median OOD share |
|---|---:|---:|---:|---:|---:|---:|
| M1-A | 2 | 107 | 1292 | 28 | 0.000% | 3.571% |
| M1-A | 3 | 107 | 1292 | 28 | 0.000% | 3.571% |
| M1-B | 2 | 107 | 1319 | 28 | 0.000% | 96.154% |
| M1-B | 3 | 107 | 1319 | 28 | 0.000% | 96.154% |

## Artifact boundaries

- Posterior state columns use fold-aligned canonical state identities, aligned independently within each branch and K.
- Alignment diagnostics retain the full cost matrix and previous-to-current assignment for every adjacent fold.
- Future target values are included only as outcome columns; they are never passed to scaler, PCA, GMM, state alignment or OOD calculations.
- No M1-A versus M1-B alignment-cost comparison is made.
- The separate train artifact contains posterior weights and target values; profile construction must purge target end dates at the first OOS date and deduplicate by instrument source-close anchor.
- No profile aggregation, period ESS gate, confirmatory inference, Holm correction or SURVIVED/KILLED verdict is performed in this stage.
