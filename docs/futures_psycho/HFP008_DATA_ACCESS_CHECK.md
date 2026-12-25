# H-FP-008 local-data access smoke test

- Generated UTC: 2026-12-25T18:18:47+00:00
- Status: PASS (local source access, schema and sample coverage only)
- Full-history download: NOT RUN
- Research calculations / outcome analysis: NOT RUN
- Current signal: NOT CALCULATED
- Databases: opened read-only; no database writes or refreshes

## Global Macro processed database

- Path: `data\gm_dataset\global_macro_processed.sqlite`
- Processing version: `2026-12-14-mox-working-saturday-v5`
- Exact-date IMOEX/RGBI overlap: 5898

| Series | Usable rows | First date | Last date | Continuity segments |
|---|---:|---|---|---:|
| IMOEX | 7262 | 1997-09-22 | 2026-12-01 | 53 |
| RGBI | 5916 | 2002-12-30 | 2026-12-01 | 90 |

## Adjusted MOEX stock database

- Path: `data\processed\moex_daily_adjusted.sqlite`
- Table: `adjusted_daily_bars`
- Approved boards: TQBR, EQBR

| Ticker | Rows before board/date deduplication | First date | Last date | Boards observed |
|---|---:|---|---|---:|
| SBER | 3920 | 2011-11-21 | 2026-12-25 | 2 |
| GAZP | 3167 | 2014-06-09 | 2026-12-25 | 1 |
| LKOH | 5874 | 2004-01-05 | 2026-12-25 | 2 |
| ROSN | 3167 | 2014-06-09 | 2026-12-25 | 1 |
| NVTK | 3920 | 2011-11-21 | 2026-12-25 | 2 |

## Interpretation and gate

PASS proves only that the expected local files, tables, columns, exact series/tickers and a minimum sample of historical rows are accessible. It does not establish point-in-time index membership, validate every row, prove sufficient OOS event count, calculate the hypothesis, or support a signal.

Owner review is required before the full frozen TEST + SIGNAL runner is implemented. If the coverage or mapping is not acceptable, revise the data design or mark the hypothesis INSUFFICIENT/BLOCKED; do not loosen the trigger after inspecting outcomes.
