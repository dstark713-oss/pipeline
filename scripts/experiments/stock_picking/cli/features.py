from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone

from ..config import ADJUSTED_DB_PATH, FEATURE_OUTPUT_DIR, PANEL_PATH
from ..data import load_panel, validate_adjusted_database
from ..feature_data import load_feature_inputs
from ..features import build_features


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Level 1 Price & Market Baseline features.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--validate", action="store_true", help="Validate existing inputs/schema only.")
    group.add_argument("--build", action="store_true", help="Build the approved feature matrix.")
    args = parser.parse_args()
    if args.validate:
        panel = load_panel(PANEL_PATH)
        columns = validate_adjusted_database(ADJUSTED_DB_PATH)
        print(json.dumps({
            "status": "inputs_valid", "panel_rows": len(panel),
            "formation_dates": int(panel["tradedate"].nunique()),
            "securities": int(panel["secid"].nunique()),
            "panel_path": str(PANEL_PATH), "adjusted_db_path": str(ADJUSTED_DB_PATH),
            "adjusted_db_columns": sorted(columns), "database_mode": "read_only",
            "note": "Schema validation only; no price history loaded and no source modified."
        }, ensure_ascii=False, indent=2))
        return
    panel, close, calendar = load_feature_inputs()
    features = build_features(panel, close, calendar)
    FEATURE_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = FEATURE_OUTPUT_DIR / "level1_features.parquet"
    metadata_path = FEATURE_OUTPUT_DIR / "run_metadata.json"
    features.to_parquet(output_path, index=False, compression="zstd")
    metadata = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "stage": "Level 1 Stage 2 Feature Engineering v1",
        "feature_contract": "Price & Market Baseline; per-formation-date PIT ranks",
        "source_panel": str(PANEL_PATH), "source_adjusted_database": str(ADJUSTED_DB_PATH),
        "source_database_mode": "read_only", "rows": len(features),
        "formation_dates": int(features["formation_date"].nunique()),
        "securities": int(features["secid"].nunique()),
        "feature_columns": [c for c in features.columns if c.startswith("feature_")],
        "reference_columns": [c for c in features.columns if c.startswith("reference_")],
        "outputs": [str(output_path), str(metadata_path)],
        "notes": ["No targets used.", "No imputation or partial rolling windows.",
                  "LOO benchmark membership is lagged one source-calendar session.",
                  "Generated data under data/interim is not committed."]
    }
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
