# scripts/experiments/stock_picking/cli/baselines.py
from __future__ import annotations

import json
from datetime import datetime, timezone

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from ..config import PANEL_PATH, OUTPUT_DIR, FEATURE_OUTPUT_DIR
from ..data import load_panel
from ..baselines import iter_baseline_batches


def main():
    panel = load_panel(PANEL_PATH)
    target_path = OUTPUT_DIR / "level1_targets.parquet"
    feature_path = FEATURE_OUTPUT_DIR / "level1_features.parquet"
    for path in (target_path, feature_path):
        if not path.exists():
            raise FileNotFoundError(
                f"Required Stage1/2 artifact missing: {path}. Run target/features build first."
            )

    features = pd.read_parquet(feature_path)
    targets = pd.read_parquet(target_path)
    out = OUTPUT_DIR.parent / "baselines"
    out.mkdir(parents=True, exist_ok=True)
    selector_path = out / "selector_baselines.parquet"
    random_path = out / "matched_random_draws.parquet"
    metadata_path = out / "run_metadata.json"

    selector_writer = random_writer = None
    selector_count = random_count = 0
    try:
        for selectors, randoms, processed, total in iter_baseline_batches(
            panel, features, targets, draws=250, seed=20261204, date_batch_size=100
        ):
            if not selectors.empty:
                table = pa.Table.from_pandas(selectors, preserve_index=False)
                if selector_writer is None:
                    selector_writer = pq.ParquetWriter(selector_path, table.schema, compression="zstd")
                selector_writer.write_table(table)
                selector_count += len(selectors)
            if not randoms.empty:
                table = pa.Table.from_pandas(randoms, preserve_index=False)
                if random_writer is None:
                    random_writer = pq.ParquetWriter(random_path, table.schema, compression="zstd")
                random_writer.write_table(table)
                random_count += len(randoms)
            print(
                f"Dates: {processed:,}/{total:,} | selector rows: {selector_count:,} "
                f"| random rows: {random_count:,}",
                flush=True,
            )
    finally:
        if selector_writer is not None:
            selector_writer.close()
        if random_writer is not None:
            random_writer.close()

    metadata = dict(
        created_at_utc=datetime.now(timezone.utc).isoformat(),
        seed=20261204,
        random_draws_per_date=250,
        selector_rows=selector_count,
        random_draw_rows=random_count,
        notes=[
            "Random draws matched to exact signal-valid PIT candidate cohort.",
            "Date-wise random selections are reused across all three horizons.",
            "Draws are conditional controls, not independent market histories.",
            "No portfolio path metrics or overlapping-return inference.",
        ],
        outputs=[str(selector_path), str(random_path)],
    )
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
