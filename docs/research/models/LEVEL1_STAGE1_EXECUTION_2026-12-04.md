# Level 1 Stage 1 — execution record

**Execution date:** 2026-12-04  
**Stage:** target construction (A/B/C; horizons 5, 20, 60 sessions)  
**Status:** completed locally

## Input validation

The existing inputs were accepted without rebuilding or modifying them.

- PIT TOP50 panel: 203,703 rows
- Formation dates: 5,496
- Securities: 214
- Adjusted-price database: required table and columns present
- Database access: read-only
- No price history was loaded during `--validate`

## Target build

The build completed and wrote:

- `data/interim/stock_picking/targets/level1_targets.parquet`
- `data/interim/stock_picking/targets/run_metadata.json`

Build metadata:

- Target rows: 611,109
- Formation dates: 5,496
- Securities: 214
- Horizons: 5, 20, 60
- Source panel and adjusted database were read from their existing paths.
- Adjusted database access was read-only.

Outcome status counts across all horizons:

| Status | Rows |
|---|---:|
| `ok` | 569,481 |
| `missing_or_invalid_close_in_path` | 37,378 |
| `horizon_out_of_range` | 4,250 |
| **Total** | **611,109** |

These are execution facts, not a separate assessment or acceptance test of the research sample. No additional dataset audit is implied by this record.

## Storage convention

- Human-readable decisions, research conclusions, execution records, and instructions belong in `docs/`.
- Machine-readable outputs used by code (Parquet, JSON metadata, model inputs/outputs) belong in the appropriate `data/` subdirectory.
- Do not ask the user to upload locally generated pipeline artifacts into chat when the pipeline can consume them from `data/`.
- Do not add ignored/generated machine artifacts to Git merely to make them visible in chat.

## Process checkpoint

Stage 1 target construction is complete. Continue with the already approved Level 1 research plan. Do not insert a generic data-quality audit or repeat EDA/inventory as a new stage. Inspect a particular data property only when it is required to implement or interpret the next approved research step, and do so in that step rather than creating a standalone audit phase.
