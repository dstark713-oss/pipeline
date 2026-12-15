# Stage 2 / Batch 3 — focused data gate

**Status: PASS**

This gate reuses Stage 0 and checks only lineage, fixed instruments, fresh feature rows and forward-target coverage. It does not modify SQLite or fit models.

## Lineage

- processing_version_match: PASS
- sample_upper_bound_match: PASS
- source_inventory_fingerprint_match: PASS

## Instrument coverage

- BTCUSDT_SPOT: usable observations=4459
- ETHUSDT_SPOT: usable observations=3310
- NASDAQ100_INDEX: usable observations=9297
- SP500_INDEX: usable observations=9297

## Relation coverage

- P3-A: {'fresh_feature_rows': 13239, 'valid_h5_targets': 13231, 'valid_h20_targets': 13210, 'source_usable_n': 9297, 'target_usable_n': 9297}
- P3-B: {'fresh_feature_rows': 4376, 'valid_h5_targets': 4368, 'valid_h20_targets': 4347, 'source_usable_n': 4459, 'target_usable_n': 9297}
- P3-C: {'fresh_feature_rows': 3310, 'valid_h5_targets': 3305, 'valid_h20_targets': 3290, 'source_usable_n': 3310, 'target_usable_n': 4459}

## Decision

- Decision calendar rows: 13484
- PASS is a technical data readiness gate only, not a model result or hypothesis verdict.
