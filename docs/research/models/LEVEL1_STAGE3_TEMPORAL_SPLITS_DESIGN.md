# Level 1 Stage 3 — Temporal Splits & Baselines
Status: approved and implemented, 2026-12-04.

## Chronological protocol
Calendar is sorted unique session dates from the existing PIT panel; securities are never split across folds. First 50% is initial history; four contiguous 10% OOS blocks cover 50–90%; final 10% is locked. Expanding train spans from beginning through matured past observations. For horizon H, training formation index i is eligible only when i+H < test_start_index, ensuring the label endpoint is strictly before the first test formation session. Purging is horizon-specific (5/20/60). No extra blanket embargo is stacked on top. Prior OOS data may enter later folds once labels mature. Lockbox is never used for tuning.

## Baselines
- Frozen RS 240/60 TOP10: rank the existing Stage2 reference score (formation log return t-240 to t-60), descending, SECID tie-break. Candidate cohort is signal-valid members of the PIT formation-date cohort.
- Matched random TOP10: 250 deterministic date-wise without-replacement draws from the exact same signal-valid candidate cohort, seed 20261204. Sampling does not condition on future outcome availability.
- Equal-weight PIT TOP50: all formation-date cohort members, descriptive broad cohort comparator.

Per-date/horizon output reports selected SECIDs, coverage and mean future relative/raw log return. Random draw outputs are conditional controls, not independent market histories. No CAGR, Sharpe, MDD, costs or significance inference: no execution/rebalance protocol has been specified and overlapping outcomes are not independent.

## Modules and outputs
Modular scripts: splits.py, baselines.py, CLI splits/baselines; synthetic tests cover fold boundaries, horizon purge, deterministic sampling and matching. Local ignored artifacts under data/interim/stock_picking/splits and baselines. Inputs are existing panel plus Stage1 target and Stage2 feature Parquets. No source rebuild or SQLite access.
