# Historical Ridge OOS prediction audit — 2026-12-08

- Audit timestamp UTC: 2026-12-08T18:03:41.729596+00:00
- Prediction artifact: data\interim\stock_picking\models\combined_model_predictions.parquet
- Scope: Target B, H20, Ridge, walk-forward folds wf1–wf4.
- final_lockbox is excluded. No training or model modification is performed.
- This is an artifact audit, not the 1A hypothesis test.

## Artifact inventory

- File size: 19,885,931 bytes
- Total rows: 2,007,966
- Columns: formation_date, secid, horizon, target, fold_id, fold_type, algorithm, target_value, prediction

### Stage 4 metadata

- Created at UTC: 2026-12-04T14:22:38.078093+00:00
- Recorded prediction rows: 2007966
- Recorded folds: ['final_lockbox', 'wf1', 'wf2', 'wf3', 'wf4']

## Scoped Ridge H20 OOS rows

- Rows: 88,880
- Unique formation dates: 1,904
- Unique securities: 116
- Date range: 2016-01-13 00:00:00 to 2024-10-10 00:00:00
- Folds present: ['wf1', 'wf2', 'wf3', 'wf4']
- Duplicate prediction keys: 0

| Fold | Rows | Dates | Securities | First date | Last date | Valid predictions | Valid targets |
|---|---:|---:|---:|---|---|---:|---:|
| wf1 | 25,309 | 549 | 70 | 2016-01-13 | 2018-03-16 | 25,309 | 25,309 |
| wf2 | 26,944 | 550 | 70 | 2018-03-19 | 2020-05-20 | 26,944 | 26,944 |
| wf3 | 18,424 | 395 | 74 | 2020-05-21 | 2021-12-08 | 18,424 | 18,424 |
| wf4 | 18,203 | 410 | 79 | 2023-03-03 | 2024-10-10 | 18,203 | 18,203 |

## Frozen temporal-window validation

- H20 fold-window records: 4
- Prediction rows outside declared test windows / absent from manifest: 0

## Historical RS join compatibility

- Feature rows: 203,703
- Duplicate feature date/SECID keys: 0
- Ridge rows missing an exact-date RS rank: 0 / 88,880

## Excluded lockbox

- Ridge / Target B / H20 lockbox rows present in the artifact: 23,611.
- Lockbox rows are not included in the audited walk-forward sample.

## Warnings

- None.

## Errors

- None.

## Verdict

**PASS**

This verdict covers artifact integrity, walk-forward fold coverage, temporal-window alignment and RS join availability only. It does not establish incremental predictive value for the 1A hypothesis.

## Reproduction

Run from the repository root:

    python scripts/portfolio/audit_ridge_oos.py

Commit this Markdown report only. Keep machine Parquet/JSON artifacts local and ignored.
