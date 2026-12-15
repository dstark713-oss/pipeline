# Stage 2 / Batch 5 — P5 Data Gate

**Gate status: PASS**

Read-only structural and lineage checks for the seven frozen P5 pairs.

## Lineage

- processing_version_match: PASS
- sample_upper_bound_match: PASS
- source_inventory_fingerprint_match: PASS

## Automatic checks

- processed_panel_lineage: PASS
- all_required_instruments_present: PASS
- all_required_instruments_have_usable_observations: PASS
- decision_calendar_nonempty: PASS
- at_least_one_pair_has_fresh_common_intervals: PASS

## Instrument coverage

- **NASDAQ100_INDEX:** usable=9297, intervals=9296, range=1990-01-02 to 2026-12-01
- **SP500_INDEX:** usable=9297, intervals=9296, range=1990-01-02 to 2026-12-01
- **BTCUSDT_SPOT:** usable=4459, intervals=4458, range=2014-09-17 to 2026-12-01
- **ETHUSDT_SPOT:** usable=3310, intervals=3309, range=2017-11-09 to 2026-12-01
- **BRENT_FUT_YAHOO:** usable=4746, intervals=4652, range=2007-07-30 to 2026-12-01
- **COPPER_FUT_YAHOO:** usable=6293, intervals=6009, range=2000-08-30 to 2026-12-01
- **IMOEX:** usable=7262, intervals=7209, range=1997-09-22 to 2026-12-01
- **CNYRUB_TOM:** usable=3429, intervals=3428, range=2013-04-15 to 2026-12-01
- **RGBI:** usable=5916, intervals=5826, range=2002-12-30 to 2026-12-01

## Pair coverage

- **NASDAQ100_SP500 (READY):** exact common=9296, fresh common=9296, segments=1, shift-eligible valid blocks=116, blocks rejected by feature/target availability order=0, short segments excluded=0, stale intervals excluded=0, intervals without a later decision=0.
- **BTC_ETH (READY):** exact common=3309, fresh common=3309, segments=1, shift-eligible valid blocks=41, blocks rejected by feature/target availability order=0, short segments excluded=0, stale intervals excluded=0, intervals without a later decision=0.
- **BRENT_COPPER (READY):** exact common=4496, fresh common=4496, segments=137, shift-eligible valid blocks=38, blocks rejected by feature/target availability order=0, short segments excluded=131, stale intervals excluded=0, intervals without a later decision=0.
- **IMOEX_BRENT (INSUFFICIENT):** exact common=4173, fresh common=4173, segments=358, shift-eligible valid blocks=0, blocks rejected by feature/target availability order=0, short segments excluded=358, stale intervals excluded=0, intervals without a later decision=0.
- **IMOEX_CNYRUB (READY):** exact common=3385, fresh common=3385, segments=24, shift-eligible valid blocks=37, blocks rejected by feature/target availability order=0, short segments excluded=21, stale intervals excluded=0, intervals without a later decision=0.
- **IMOEX_RGBI (READY):** exact common=5788, fresh common=5788, segments=105, shift-eligible valid blocks=50, blocks rejected by feature/target availability order=0, short segments excluded=100, stale intervals excluded=0, intervals without a later decision=0.
- **CNYRUB_RGBI (READY):** exact common=3369, fresh common=3369, segments=42, shift-eligible valid blocks=36, blocks rejected by feature/target availability order=0, short segments excluded=39, stale intervals excluded=0, intervals without a later decision=0.

## Decision

- PASS means the experiment may proceed to the P5 runner after lineage validation.
- Pair-level INSUFFICIENT is retained as a result state; it is not silently dropped.
- The experiment performs the mandatory circular-shift falsification and Holm correction.
- No model, trading rule, portfolio metric, or Selector integration is included.
