# scripts/experiments/stock_picking/cli/train_models.py
from __future__ import annotations

import json
from datetime import datetime, timezone

import pandas as pd

from ..config import FEATURE_OUTPUT_DIR, OUTPUT_DIR
from ..model_training import run_model_experiment, summarize_model_metrics


def main() -> None:
    root = OUTPUT_DIR.parent
    split_dir = root / "splits"
    model_dir = root / "models"
    feature_path = FEATURE_OUTPUT_DIR / "level1_features.parquet"
    target_path = OUTPUT_DIR / "level1_targets.parquet"
    manifest_path = split_dir / "session_manifest.parquet"
    windows_path = split_dir / "fold_windows.parquet"
    required = (feature_path, target_path, manifest_path, windows_path)
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError("Missing Level 1 artifacts: " + ", ".join(missing))

    print("Loading existing Stage 1–3 Parquet artifacts...", flush=True)
    features = pd.read_parquet(feature_path)
    targets = pd.read_parquet(target_path)
    manifest = pd.read_parquet(manifest_path)
    windows = pd.read_parquet(windows_path)
    metrics, predictions = run_model_experiment(features, targets, manifest, windows)
    summary = summarize_model_metrics(metrics)

    model_dir.mkdir(parents=True, exist_ok=True)
    metrics_path = model_dir / "daily_model_metrics.parquet"
    summary_path = model_dir / "model_summary.parquet"
    predictions_path = model_dir / "combined_model_predictions.parquet"
    metadata_path = model_dir / "run_metadata.json"
    metrics.to_parquet(metrics_path, index=False, compression="zstd")
    summary.to_parquet(summary_path, index=False, compression="zstd")
    if not predictions.empty:
        predictions.to_parquet(predictions_path, index=False, compression="zstd")

    metadata = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "stage": "Level 1 Stage 4 — Model Training & Incremental Feature Value",
        "source_artifacts": [str(path) for path in required],
        "feature_target_join_rows_before_complete_case_filter": int(
            len(features.merge(
                targets[["formation_date", "secid", "horizon"]],
                on=["formation_date", "secid"], how="inner"
            ))
        ),
        "daily_metric_rows": len(metrics), "summary_rows": len(summary),
        "combined_prediction_rows": len(predictions),
        "folds": sorted(metrics["fold_id"].unique().tolist()),
        "horizons": sorted(metrics["horizon"].unique().tolist()),
        "targets": sorted(metrics["target"].unique().tolist()),
        "feature_families": ["past_returns", "cross_security", "risk_control", "pit_liquidity"],
        "outputs": [str(metrics_path), str(summary_path), str(predictions_path), str(metadata_path)],
        "notes": [
            "Family-only tests run before combined-pool, ablation and pairwise interaction tests.",
            "All specifications use the same complete-case PIT cohort per target and horizon.",
            "No imputation, standalone feature-IC gate, portfolio optimization or significance claim.",
            "Frozen RS 240/60 is an external benchmark, not an automatic model input.",
            "Stage 3 final block is a frozen evaluation block, not pristine independent confirmation.",
            "Only combined-model security-level predictions are persisted; family tests persist date-level metrics.",
        ],
    }
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(metadata, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
