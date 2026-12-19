from __future__ import annotations

import json
import time

import numpy as np
import pandas as pd

from .availability import select_fold_features
from .data import HORIZONS, TARGET_IDS
from .features import materialize_fold_interactions
from .model import (
    climatology_probabilities,
    fit_predict,
    make_labels,
    select_hyperparameters,
)


def run_linear_walk_forward(
    panel: pd.DataFrame, registry: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    predictions: list[dict] = []
    folds: list[dict] = []
    feature_audit: list[dict] = []
    started = time.perf_counter()
    total_outer_folds = 0
    for target_id in TARGET_IDS:
        target_rows = panel.loc[panel.instrument_id.eq(target_id)]
        for target_horizon in HORIZONS:
            target_col = f"future_return_h{target_horizon}"
            end_col = f"target_end_close_date_h{target_horizon}"
            valid_mask = (
                np.isfinite(target_rows[target_col].to_numpy(dtype=float))
                & target_rows[end_col].notna().to_numpy()
            )
            eligible = target_rows.loc[valid_mask].drop_duplicates(
                "source_close_date", keep="first"
            )
            total_outer_folds += int(eligible.decision_date.dt.to_period("M").nunique())
    completed_outer_folds = 0
    print(
        f"[H6] Walk-forward started: {total_outer_folds} outer folds planned "
        f"across {len(TARGET_IDS)} instruments x {len(HORIZONS)} horizons.",
        flush=True,
    )

    for ticker in TARGET_IDS:
        candidate_features = registry.loc[
            registry.instrument_id.eq(ticker), "feature_name"
        ].astype(str).tolist()
        interaction_sources = [
            name[len("l2_interaction_"):]
            for name in candidate_features if name.startswith("l2_interaction_")
        ]
        component_columns = [
            column
            for source_id in interaction_sources
            for column in (
                f"__l2_interaction_{source_id}_own_abs",
                f"__l2_interaction_{source_id}_external",
            )
        ]
        precomputed_features = [
            name for name in candidate_features
            if not name.startswith("l2_interaction_")
        ]
        required_columns = [
            "instrument_id", "decision_date", "source_close_date",
            *precomputed_features, *component_columns,
            *[f"future_return_h{h}" for h in HORIZONS],
            *[f"target_end_close_date_h{h}" for h in HORIZONS],
        ]
        ticker_panel = panel.loc[
            panel.instrument_id.eq(ticker), required_columns
        ].sort_values("decision_date").copy()
        for horizon in HORIZONS:
            target_col = f"future_return_h{horizon}"
            end_col = f"target_end_close_date_h{horizon}"
            valid = (
                np.isfinite(ticker_panel[target_col].to_numpy(dtype=float))
                & ticker_panel[end_col].notna().to_numpy()
            )
            usable = ticker_panel.loc[valid].copy()
            if usable.empty:
                continue
            # Match Phase 1's stale-close control: one decision per target source close.
            usable = usable.sort_values("decision_date").drop_duplicates(
                "source_close_date", keep="first"
            )
            usable["fold_month"] = usable.decision_date.dt.to_period("M")

            months = sorted(usable.fold_month.unique())
            for month in months:
                completed_outer_folds += 1
                elapsed = time.perf_counter() - started
                rate = elapsed / max(completed_outer_folds - 1, 1)
                remaining = max(total_outer_folds - completed_outer_folds, 0) * rate
                print(
                    f"[H6] Outer fold {completed_outer_folds}/{total_outer_folds} "
                    f"| {ticker} H{horizon} {month} "
                    f"| elapsed {elapsed / 60:.1f}m "
                    f"| rough ETA {remaining / 60:.1f}m",
                    flush=True,
                )
                test = usable.loc[usable.fold_month.eq(month)].copy()
                cutoff = test.decision_date.min()
                train = usable.loc[
                    usable.decision_date.lt(cutoff) & usable[end_col].lt(cutoff)
                ].copy()
                fold_base = {
                    "instrument_id": ticker,
                    "horizon": horizon,
                    "fold_month": str(month),
                    "fold_start": cutoff,
                    "train_rows_before_filter": int(len(train)),
                    "oos_candidate_rows": int(len(test)),
                }
                if len(train) < 252:
                    folds.append({**fold_base, "fold_status": "INSUFFICIENT_TRAIN_HISTORY"})
                    continue

                train_model, test_model, interaction_thresholds = materialize_fold_interactions(
                    train, test, candidate_features
                )
                availability = select_fold_features(train_model, candidate_features)
                for name, coverage in availability.feature_coverage.items():
                    feature_audit.append({
                        **fold_base, "feature_name": name,
                        "train_feature_coverage": coverage,
                        "retained": name in availability.retained_features,
                    })
                if not availability.available:
                    folds.append({
                        **fold_base, "fold_status": availability.reason,
                        "retained_feature_count": len(availability.retained_features),
                        "complete_row_coverage": availability.complete_row_coverage,
                    })
                    continue

                train_complete = train_model.loc[availability.train_mask].copy()
                retained = list(availability.retained_features)
                x_train = train_complete.loc[:, retained].to_numpy(dtype=float)
                y_return = train_complete[target_col].to_numpy(dtype=float)
                y_return_all = train[target_col].to_numpy(dtype=float)
                test_x_all = test_model.loc[:, retained].to_numpy(dtype=float)
                test_complete_mask = np.isfinite(test_x_all).all(axis=1)
                test_complete = test_model.loc[test_complete_mask].copy()
                x_test = test_x_all[test_complete_mask]
                if test_complete.empty:
                    folds.append({
                        **fold_base, "fold_status": "NO_COMPLETE_OOS_ROWS",
                        "retained_feature_count": len(retained),
                        "complete_row_coverage": availability.complete_row_coverage,
                        "oos_feature_coverage": 0.0,
                    })
                    continue

                for target_type in ("binary", "quintile"):
                    y_train_all, cutoffs = make_labels(y_return_all, target_type)
                    y_train, _ = make_labels(y_return, target_type, cutoffs)
                    n_classes = 2 if target_type == "binary" else 5
                    if len(np.unique(y_train)) < 2:
                        folds.append({
                            **fold_base, "target_type": target_type,
                            "fold_status": "TRAINING_HAS_FEWER_THAN_TWO_CLASSES",
                            "retained_feature_count": len(retained),
                        })
                        continue

                    def report_inner_progress(done: int, total: int, config_id: str) -> None:
                        print(
                            f"[H6]   {ticker} H{horizon} {month} {target_type}: "
                            f"inner fits {done}/{total} (config {config_id})",
                            flush=True,
                        )

                    params, tuning = select_hyperparameters(
                        train, candidate_features, horizon, target_type,
                        progress_callback=report_inner_progress,
                    )
                    try:
                        probs, convergence_count = fit_predict(
                            x_train, y_train, x_test, params, n_classes
                        )
                    except (ValueError, FloatingPointError) as exc:
                        folds.append({
                            **fold_base, "target_type": target_type,
                            "fold_status": f"MODEL_FIT_FAILED:{type(exc).__name__}",
                            "retained_feature_count": len(retained),
                        })
                        continue

                    y_test_return = test_complete[target_col].to_numpy(dtype=float)
                    y_test, _ = make_labels(y_test_return, target_type, cutoffs)
                    climate = climatology_probabilities(y_train_all, n_classes)
                    climate_matrix = np.repeat(climate.reshape(1, -1), len(y_test), axis=0)
                    for i, row in enumerate(test_complete.to_dict("records")):
                        record = {
                            "instrument_id": ticker,
                            "horizon": horizon,
                            "target_type": target_type,
                            "decision_date": row["decision_date"],
                            "source_close_date": row["source_close_date"],
                            "target_end_close_date": row[end_col],
                            "actual_return": float(row[target_col]),
                            "actual_class": int(y_test[i]),
                            "predicted_class": int(np.argmax(probs[i])),
                            "train_n": int(len(train_complete)),
                            "train_rows_before_filter": int(len(train)),
                            "feature_count": int(len(retained)),
                            "retained_features": ";".join(retained),
                            "complete_row_coverage": availability.complete_row_coverage,
                            "oos_feature_coverage": float(test_complete_mask.mean()),
                            "selected_config": params["config_id"],
                            "selected_C": float(params["C"]),
                            "selected_l1_ratio": float(params["l1_ratio"]),
                            "interaction_thresholds": json.dumps(interaction_thresholds, sort_keys=True),
                            "inner_tuning_status": tuning["tuning_status"],
                            "inner_splits": int(tuning["inner_splits"]),
                            "inner_log_loss": float(tuning["inner_log_loss"]),
                            "inner_standard_error_best": float(tuning.get("inner_standard_error_best", np.nan)),
                            "inner_anchor_within_one_se": bool(tuning.get("inner_anchor_within_one_se", False)),
                            "inner_config_scores": json.dumps(
                                {
                                    key: (float(value) if np.isfinite(value) else None)
                                    for key, value in tuning.get("inner_scores", {}).items()
                                },
                                sort_keys=True,
                            ),
                            "inner_convergence_warnings": int(tuning["inner_convergence_warnings"]),
                            "convergence_warnings": int(convergence_count),
                            "fold_month": str(month),
                            "train_max_target_end_date": train_complete[end_col].max(),
                        }
                        for cls in range(n_classes):
                            record[f"p_model_{cls}"] = float(probs[i, cls])
                            record[f"p_climatology_{cls}"] = float(climate_matrix[i, cls])
                        predictions.append(record)

                    folds.append({
                        **fold_base,
                        "target_type": target_type,
                        "fold_status": "OK",
                        "retained_feature_count": len(retained),
                        "complete_row_coverage": availability.complete_row_coverage,
                        "oos_feature_coverage": float(test_complete_mask.mean()),
                        "train_n": len(train_complete),
                        "oos_pred_n": len(test_complete),
                        "selected_config": params["config_id"],
                        "selected_C": params["C"],
                        "selected_l1_ratio": params["l1_ratio"],
                        "interaction_thresholds": json.dumps(interaction_thresholds, sort_keys=True),
                        "tuning_status": tuning["tuning_status"],
                        "inner_log_loss": tuning["inner_log_loss"],
                        "inner_standard_error_best": tuning.get("inner_standard_error_best", np.nan),
                        "inner_anchor_within_one_se": tuning.get("inner_anchor_within_one_se", False),
                        "inner_config_scores": json.dumps(
                            {
                                key: (float(value) if np.isfinite(value) else None)
                                for key, value in tuning.get("inner_scores", {}).items()
                            },
                            sort_keys=True,
                        ),
                        "inner_convergence_warnings": tuning["inner_convergence_warnings"],
                        "convergence_warnings": convergence_count,
                    })

    pred = pd.DataFrame(predictions)
    fold_df = pd.DataFrame(folds)
    audit_df = pd.DataFrame(feature_audit)
    if not pred.empty:
        for col in ("decision_date", "source_close_date", "target_end_close_date", "train_max_target_end_date"):
            pred[col] = pd.to_datetime(pred[col])
        if not (pred.train_max_target_end_date < pred.decision_date).all():
            raise AssertionError("Training label leakage: train target reaches OOS decision date")
        pred = pred.sort_values(
            ["instrument_id", "horizon", "target_type", "decision_date"]
        ).reset_index(drop=True)
    elapsed = time.perf_counter() - started
    print(
        f"[H6] Walk-forward complete: {completed_outer_folds}/{total_outer_folds} "
        f"outer folds in {elapsed / 60:.1f}m; "
        f"{len(pred)} prediction rows.",
        flush=True,
    )
    return pred, fold_df, audit_df
