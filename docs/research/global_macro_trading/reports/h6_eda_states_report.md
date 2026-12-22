# H6 EDA-States — walk-forward report

- Canonical decision rows: 13484
- Monthly expanding folds: 443
- EDA hypotheses emitted: 40 / 40
- Joint tests with status TESTED: 40
- Source-state support rows: 4000
- Target-cell stability rows: 40
- The prospective 140-test Holm family is not complete; no Holm verdict is reported.
- Memberships are deterministic fuzzy weights from train-only ECDF ranks, not posterior probabilities.
- H5/H20 outcomes are future targets and are not used in descriptor or membership construction.
- This report describes conditional association only, not causality or a trading signal.

| K | Target cells | Statistical tests | Stability passes |
|---:|---:|---:|---:|
| 2 | 20 | 20 | 6 |
| 3 | 20 | 20 | 2 |

## Artifacts

- raw_descriptors.parquet
- fold_memberships.parquet
- fold_train_profiles.parquet
- source_state_support.parquet
- target_cell_inference.csv
- target_cell_stability.csv
- run_metadata.json
