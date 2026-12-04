from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone

from ..config import ADJUSTED_DB_PATH, HORIZONS, OUTPUT_DIR, PANEL_PATH
from ..data import load_panel, load_price_history, validate_adjusted_database
from ..targets import build_targets
import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Level 1 stock-picking targets from existing PIT TOP50 data.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--validate", action="store_true", help="Validate existing input files and schemas only.")
    group.add_argument("--build", action="store_true", help="Build A/B/C targets for horizons 5/20/60.")
    args = parser.parse_args()

    if args.validate:
        panel = load_panel(PANEL_PATH)
        db_columns = validate_adjusted_database(ADJUSTED_DB_PATH)
        print(json.dumps({
            "status": "inputs_valid",
            "panel_rows": len(panel),
            "panel_dates": int(panel["tradedate"].nunique()),
            "panel_securities": int(panel["secid"].nunique()),
            "panel_path": str(PANEL_PATH),
            "adjusted_db_path": str(ADJUSTED_DB_PATH),
            "adjusted_db_columns": sorted(db_columns),
            "database_mode": "read_only",
            "note": "No price history was loaded and no source data was modified.",
        }, ensure_ascii=False, indent=2))
        return

    panel = load_panel(PANEL_PATH)
    tickers = sorted(panel["secid"].unique().tolist())
    # 180 calendar days comfortably covers the 60-session target horizon;
    # if the source itself ends earlier, those labels remain explicitly unavailable.
    close, calendar = load_price_history(
        ADJUSTED_DB_PATH,
        tickers,
        panel["tradedate"].min(),
        panel["tradedate"].max() + pd.Timedelta(days=180),
    )
    targets = build_targets(panel, close, calendar, HORIZONS)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / "level1_targets.parquet"
    metadata_path = OUTPUT_DIR / "run_metadata.json"
    targets.to_parquet(output_path, index=False, compression="zstd")
    metadata = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_panel": str(PANEL_PATH),
        "source_adjusted_database": str(ADJUSTED_DB_PATH),
        "source_database_mode": "read_only",
        "horizons": list(HORIZONS),
        "target_rows": len(targets),
        "formation_dates": int(targets["formation_date"].nunique()),
        "securities": int(targets["secid"].nunique()),
        "outcome_status_counts": {
            str(key): int(value)
            for key, value in targets["outcome_status"].value_counts(dropna=False).items()
        },
        "outputs": [str(output_path), str(metadata_path)],
    }
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
