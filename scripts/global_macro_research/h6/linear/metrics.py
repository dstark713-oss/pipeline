from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


def _probability_metrics(y: np.ndarray, probabilities: np.ndarray) -> dict:
    p = np.clip(np.asarray(probabilities, dtype=float), 1e-12, 1.0)
    p = p / p.sum(axis=1, keepdims=True)
    y = np.asarray(y, dtype=int)
    chosen = p[np.arange(len(y)), y]
    one_hot = np.eye(p.shape[1], dtype=float)[y]
    brier = (
        np.mean((p[:, 1] - (y == 1)) ** 2)
        if p.shape[1] == 2
        else np.mean(np.sum((p - one_hot) ** 2, axis=1))
    )
    return {
        "n": int(len(y)),
        "log_loss": float(-np.mean(np.log(chosen))),
        "brier": float(brier),
        "accuracy": float(np.mean(np.argmax(p, axis=1) == y)),
    }


def evaluate_predictions(predictions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    if predictions.empty:
        return pd.DataFrame()
    keys = ["instrument_id", "horizon", "target_type"]
    for key, group in predictions.groupby(keys, sort=True):
        n_classes = 2 if key[2] == "binary" else 5
        y = group.actual_class.to_numpy(dtype=int)
        model_p = group[[f"p_model_{i}" for i in range(n_classes)]].to_numpy(dtype=float)
        climate_p = group[[f"p_climatology_{i}" for i in range(n_classes)]].to_numpy(dtype=float)
        model = _probability_metrics(y, model_p)
        climate = _probability_metrics(y, climate_p)
        rows.append({
            "instrument_id": key[0], "horizon": int(key[1]), "target_type": key[2],
            "n_oos": model["n"],
            "model_log_loss": model["log_loss"],
            "climatology_log_loss": climate["log_loss"],
            "log_loss_improvement": climate["log_loss"] - model["log_loss"],
            "model_brier": model["brier"],
            "climatology_brier": climate["brier"],
            "model_accuracy": model["accuracy"],
            "climatology_accuracy": climate["accuracy"],
            "mean_feature_count": float(group.feature_count.mean()),
            "mean_train_n": float(group.train_n.mean()),
            "mean_oos_feature_coverage": float(group.oos_feature_coverage.mean()),
            "final_fit_convergence_warnings": int(group.convergence_warnings.sum()),
            "inner_fit_convergence_warnings": int(group.inner_convergence_warnings.sum()),
            "convergence_warnings_total": int(
                group.convergence_warnings.sum() + group.inner_convergence_warnings.sum()
            ),
        })
        for cls in range(n_classes):
            rows[-1][f"support_class_{cls}"] = int(np.sum(y == cls))
    return pd.DataFrame(rows)


def compare_matching_direction(
    predictions: pd.DataFrame, matching_path: Path
) -> pd.DataFrame:
    """Compare binary probabilities only; quintile definitions differ by train sample."""
    if predictions.empty or not matching_path.exists():
        return pd.DataFrame([{
            "status": "MATCHING_FILE_NOT_FOUND" if not matching_path.exists() else "NO_LINEAR_PREDICTIONS"
        }])
    matching = pd.read_csv(matching_path, parse_dates=["decision_date"])
    linear = predictions.loc[predictions.target_type.eq("binary")].copy()
    joined = linear.merge(
        matching[[
            "instrument_id", "horizon", "decision_date", "actual_direction",
            "predicted_p_up",
        ]],
        on=["instrument_id", "horizon", "decision_date"],
        how="inner",
        suffixes=("_linear", "_matching"),
    )
    rows = []
    if not np.array_equal(
        joined.actual_class.to_numpy(dtype=int),
        joined.actual_direction.to_numpy(dtype=int),
    ):
        raise AssertionError("Matching and Linear binary direction labels disagree on shared dates")
    for (ticker, horizon), group in joined.groupby(["instrument_id", "horizon"], sort=True):
        y = group.actual_class.to_numpy(dtype=int)
        linear_p = np.clip(group.p_model_1.to_numpy(dtype=float), 1e-12, 1 - 1e-12)
        match_p = np.clip(group.predicted_p_up.to_numpy(dtype=float), 1e-12, 1 - 1e-12)
        climate_p = np.clip(group.p_climatology_1.to_numpy(dtype=float), 1e-12, 1 - 1e-12)
        rows.append({
            "instrument_id": ticker, "horizon": int(horizon), "n_matched_dates": int(len(group)),
            "linear_log_loss": float(-np.mean(y * np.log(linear_p) + (1-y) * np.log(1-linear_p))),
            "matching_log_loss": float(-np.mean(y * np.log(match_p) + (1-y) * np.log(1-match_p))),
            "climatology_log_loss": float(-np.mean(y * np.log(climate_p) + (1-y) * np.log(1-climate_p))),
            "linear_brier": float(np.mean((linear_p-y)**2)),
            "matching_brier": float(np.mean((match_p-y)**2)),
            "climatology_brier": float(np.mean((climate_p-y)**2)),
        })
    return pd.DataFrame(rows)


def build_report(
    path: Path,
    metadata: dict,
    metrics: pd.DataFrame,
    matching_comparison: pd.DataFrame,
    folds: pd.DataFrame,
    feature_audit: pd.DataFrame,
) -> None:
    lines = [
        "# H6 Phase 2 — Elastic Net linear layer",
        "",
        "**Execution report:** generated locally by the H6 Phase 2 runner. This report is descriptive and does not assign a survival verdict.",
        "",
        "## Run summary",
        "",
        f"- Processing version: {metadata.get('processing_version')}",
        f"- Panel rows: {metadata.get('panel_rows', 0):,}",
        f"- Prediction rows: {metadata.get('prediction_rows', 0):,}",
        f"- Fold records: {len(folds):,}",
        f"- Registered features: {metadata.get('registered_features', 0):,}",
        "",
        "## OOS metrics versus train-fold climatology",
        "",
        "```text",
        metrics.to_string(index=False) if not metrics.empty else "No metric rows.",
        "```",
        "",
        "## Binary comparison with Phase 1 Matching on exact shared dates",
        "",
        "```text",
        matching_comparison.to_string(index=False) if not matching_comparison.empty else "No overlapping comparison rows.",
        "```",
        "",
        "## Fold status",
        "",
        "```text",
        folds.groupby(["fold_status"], dropna=False).size().rename("folds").to_string()
        if not folds.empty else "No folds.",
        "```",
        "",
        "## Hyperparameter selection",
        "",
        "```text",
        folds.groupby(["target_type", "selected_config"], dropna=False).size().rename("folds").to_string()
        if not folds.empty and {"target_type", "selected_config"}.issubset(folds.columns)
        else "No fold selections.",
        "```",
        "",
        "## Feature coverage",
        "",
        f"- Feature audit rows: {len(feature_audit):,}.",
        f"- Retained feature audit rows: {int(feature_audit.retained.sum()) if not feature_audit.empty else 0:,}.",
        "```text",
        feature_audit.groupby(["instrument_id", "retained"])["train_feature_coverage"].agg(
            ["count", "mean", "min"]
        ).to_string()
        if not feature_audit.empty else "No feature audit rows.",
        "```",
        "",
        "## Interpretation boundary",
        "",
        "Train-fold climatology is a feature-free class-frequency reference, not a trained model. Matching comparisons use binary direction only because Phase 1 and Phase 2 quintile cutoffs are estimated on different feature-eligible training samples. Metrics are descriptive; no inference, multiplicity correction, portfolio metrics or Selector promotion are produced here.",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
