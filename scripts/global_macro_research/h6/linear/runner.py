from __future__ import annotations

import json
from pathlib import Path

from .data import (
    DEFAULT_DB, DEFAULT_DECISION_DB, DEFAULT_OUTPUT, DEFAULT_REPORT,
    HORIZONS, TARGET_IDS, load_decision_dates, load_series,
)
from .features import build_feature_panel
from .metrics import (
    build_report, compare_matching_direction, evaluate_predictions,
)
from .walk_forward import run_linear_walk_forward


def run_linear(
    input_db: Path = DEFAULT_DB,
    decision_panel_db: Path = DEFAULT_DECISION_DB,
    output_dir: Path = DEFAULT_OUTPUT,
    report_path: Path = DEFAULT_REPORT,
) -> dict[str, Path]:
    metadata, series = load_series(input_db)
    decision_dates = load_decision_dates(decision_panel_db, metadata)
    panel, registry = build_feature_panel(series, decision_dates)

    predictions, folds, feature_audit = run_linear_walk_forward(panel, registry)
    metrics = evaluate_predictions(predictions)
    matching_path = output_dir.parent / "h6_baselines" / "matching_oos_predictions.csv"
    matching_comparison = compare_matching_direction(predictions, matching_path)

    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "predictions": output_dir / "linear_oos_predictions.csv",
        "metrics": output_dir / "linear_metrics.csv",
        "matching_comparison": output_dir / "matching_direction_comparison.csv",
        "folds": output_dir / "fold_status.csv",
        "feature_audit": output_dir / "feature_availability.csv",
        "feature_registry": output_dir / "feature_registry.csv",
        "metadata": output_dir / "run_metadata.json",
        "report": report_path,
    }
    predictions.to_csv(paths["predictions"], index=False)
    metrics.to_csv(paths["metrics"], index=False)
    matching_comparison.to_csv(paths["matching_comparison"], index=False)
    folds.to_csv(paths["folds"], index=False)
    feature_audit.to_csv(paths["feature_audit"], index=False)
    registry.to_csv(paths["feature_registry"], index=False)

    run_metadata = {
        "stage": "H6_PHASE2_ELASTIC_NET",
        "processing_version": metadata.get("processing_version"),
        "source_inventory_fingerprint": metadata.get("source_inventory_fingerprint"),
        "sample_upper_bound_inclusive": metadata.get("sample_upper_bound_inclusive"),
        "targets": list(TARGET_IDS),
        "horizons": list(HORIZONS),
        "decision_date_count": int(len(decision_dates)),
        "panel_rows": int(len(panel)),
        "prediction_rows": int(len(predictions)),
        "registered_features": int(len(registry)),
        "fold_records": int(len(folds)),
        "matching_file_available": bool(matching_path.exists()),
        "feature_availability": {
            "per_feature_minimum": 0.80,
            "complete_case_minimum": 0.80,
            "imputation": "NONE",
        },
        "hyperparameter_grid": [
            {"config_id": "A", "C": 0.1, "l1_ratio": 0.5},
            {"config_id": "B", "C": 1.0, "l1_ratio": 0.5},
            {"config_id": "C", "C": 10.0, "l1_ratio": 0.5},
            {"config_id": "D", "C": 1.0, "l1_ratio": 0.1},
            {"config_id": "E", "C": 1.0, "l1_ratio": 0.9},
        ],
        "inner_validation": "3 chronological expanding splits, horizon purged, mean log loss with one-standard-error anchor preference",
        "seed": 29,
        "max_iter": 2500,
        "tol": 1e-3,
        "parallelism": 1,
        "inference": "DESCRIPTIVE_ONLY",
    }
    paths["metadata"].write_text(
        json.dumps(run_metadata, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    build_report(
        report_path, run_metadata, metrics, matching_comparison, folds, feature_audit
    )
    return paths
