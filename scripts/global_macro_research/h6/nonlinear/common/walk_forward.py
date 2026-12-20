from __future__ import annotations

import json
import time

import numpy as np
import pandas as pd

from ...linear.availability import select_fold_features
from ...linear.data import HORIZONS, TARGET_IDS
from ...linear.features import materialize_fold_interactions
from ...linear.model import make_labels, climatology_probabilities
from ..boosting.model import fit_predict as fit_boosting
from ..tree.model import fit_predict as fit_tree
from .feature_registry import features_for_target

MODEL_FITS = {
    "decision_tree": fit_tree,
    "hist_gradient_boosting": fit_boosting,
}


def run_walk_forward(panel: pd.DataFrame):
    predictions, folds, audits = [], [], []
    started = time.perf_counter()
    tasks = 0
    for ticker in TARGET_IDS:
        rows = panel.loc[panel.instrument_id.eq(ticker)]
        for horizon in HORIZONS:
            target_col = f"future_return_h{horizon}"
            end_col = f"target_end_close_date_h{horizon}"
            valid = np.isfinite(rows[target_col].to_numpy(float)) & rows[end_col].notna().to_numpy()
            usable = rows.loc[valid].drop_duplicates("source_close_date", keep="first")
            tasks += int(usable.decision_date.dt.to_period("M").nunique())
    completed = 0
    print(f"[H6-P3] Planned outer folds: {tasks}", flush=True)

    for ticker in TARGET_IDS:
        candidate = features_for_target(ticker)
        interaction_sources = [
            name.removeprefix("l2_interaction_")
            for name in candidate
            if name.startswith("l2_interaction_")
        ]
        materialized_features = [
            name for name in candidate
            if not name.startswith("l2_interaction_")
        ]
        interaction_components = [
            column
            for source in interaction_sources
            for column in (
                f"__l2_interaction_{source}_own_abs",
                f"__l2_interaction_{source}_external",
            )
        ]
        required = [
            "instrument_id", "decision_date", "source_close_date",
            *materialized_features, *interaction_components,
            *[f"future_return_h{h}" for h in HORIZONS],
            *[f"target_end_close_date_h{h}" for h in HORIZONS],
        ]
        ticker_panel = panel.loc[panel.instrument_id.eq(ticker), required].sort_values("decision_date")
        for horizon in HORIZONS:
            target_col, end_col = f"future_return_h{horizon}", f"target_end_close_date_h{horizon}"
            valid = np.isfinite(ticker_panel[target_col].to_numpy(float)) & ticker_panel[end_col].notna().to_numpy()
            usable = ticker_panel.loc[valid].drop_duplicates("source_close_date", keep="first").copy()
            usable["fold_month"] = usable.decision_date.dt.to_period("M")
            for month in sorted(usable.fold_month.unique()):
                completed += 1
                elapsed = time.perf_counter() - started
                eta = elapsed / completed * max(tasks - completed, 0)
                print(f"[H6-P3] Fold {completed}/{tasks} {ticker} H{horizon} {month} "
                      f"elapsed={elapsed/60:.1f}m ETA~{eta/60:.1f}m", flush=True)
                test = usable.loc[usable.fold_month.eq(month)].copy()
                cutoff = test.decision_date.min()
                train = usable.loc[usable.decision_date.lt(cutoff) & usable[end_col].lt(cutoff)].copy()
                base = {"instrument_id": ticker, "horizon": horizon, "fold_month": str(month),
                        "fold_start": cutoff, "train_rows_before_filter": len(train),
                        "oos_candidate_rows": len(test)}
                if len(train) < 252:
                    for target_type in ("binary", "quintile"):
                        for model_name in MODEL_FITS:
                            folds.append({**base, "target_type": target_type, "model": model_name,
                                          "fold_status": "INSUFFICIENT_TRAIN_HISTORY"})
                    continue

                train, test, thresholds = materialize_fold_interactions(train, test, candidate)
                avail = select_fold_features(train, candidate)
                for name, coverage in avail.feature_coverage.items():
                    audits.append({**base, "feature_name": name, "train_feature_coverage": coverage,
                                   "retained": name in avail.retained_features})
                if not avail.available:
                    for target_type in ("binary", "quintile"):
                        for model_name in MODEL_FITS:
                            folds.append({**base, "target_type": target_type, "model": model_name,
                                          "fold_status": avail.reason,
                                          "complete_row_coverage": avail.complete_row_coverage})
                    continue

                train_complete = train.loc[avail.train_mask]
                retained = list(avail.retained_features)
                x_train = train_complete[retained].to_numpy(float)
                x_test_all = test[retained].to_numpy(float)
                test_mask = np.isfinite(x_test_all).all(axis=1)
                test_complete = test.loc[test_mask].copy()
                x_test = x_test_all[test_mask]
                if test_complete.empty:
                    for target_type in ("binary", "quintile"):
                        for model_name in MODEL_FITS:
                            folds.append({**base, "target_type": target_type, "model": model_name,
                                          "fold_status": "NO_COMPLETE_OOS_ROWS",
                                          "complete_row_coverage": avail.complete_row_coverage})
                    continue

                train_all_returns = train[target_col].to_numpy(float)
                train_model_returns = train_complete[target_col].to_numpy(float)
                for target_type in ("binary", "quintile"):
                    y_all, cutoffs = make_labels(train_all_returns, target_type)
                    y_train, _ = make_labels(train_model_returns, target_type, cutoffs)
                    n_classes = 2 if target_type == "binary" else 5
                    if len(np.unique(y_train)) < 2:
                        for model_name in MODEL_FITS:
                            folds.append({**base, "target_type": target_type, "model": model_name,
                                          "fold_status": "TRAINING_HAS_FEWER_THAN_TWO_CLASSES"})
                        continue
                    y_oos, _ = make_labels(test_complete[target_col].to_numpy(float), target_type, cutoffs)
                    climate = climatology_probabilities(y_all, n_classes)
                    for model_name, fit_fn in MODEL_FITS.items():
                        try:
                            probs, fitted = fit_fn(x_train, y_train, x_test, n_classes)
                        except Exception as exc:
                            folds.append({**base, "target_type": target_type, "model": model_name,
                                          "fold_status": f"MODEL_FIT_FAILED:{type(exc).__name__}"})
                            continue
                        for i, row in enumerate(test_complete.to_dict("records")):
                            rec = {
                                "instrument_id": ticker, "horizon": horizon, "target_type": target_type,
                                "model": model_name, "decision_date": row["decision_date"],
                                "source_close_date": row["source_close_date"],
                                "target_end_close_date": row[end_col],
                                "actual_return": float(row[target_col]), "actual_class": int(y_oos[i]),
                                "predicted_class": int(np.argmax(probs[i])), "train_n": len(train_complete),
                                "train_rows_before_filter": len(train), "feature_count": len(retained),
                                "retained_features": ";".join(retained),
                                "complete_row_coverage": avail.complete_row_coverage,
                                "oos_feature_coverage": float(test_mask.mean()),
                                "interaction_thresholds": json.dumps(thresholds, sort_keys=True),
                                "train_max_target_end_date": train_complete[end_col].max(),
                            }
                            for cls in range(n_classes):
                                rec[f"p_model_{cls}"] = float(probs[i, cls])
                                rec[f"p_climatology_{cls}"] = float(climate[cls])
                            predictions.append(rec)
                        folds.append({**base, "target_type": target_type, "model": model_name,
                                      "fold_status": "OK", "retained_feature_count": len(retained),
                                      "complete_row_coverage": avail.complete_row_coverage,
                                      "oos_feature_coverage": float(test_mask.mean()),
                                      "train_n": len(train_complete), "oos_pred_n": len(test_complete)})
    pred = pd.DataFrame(predictions)
    fold_df, audit_df = pd.DataFrame(folds), pd.DataFrame(audits)
    if not pred.empty:
        for col in ("decision_date", "source_close_date", "target_end_close_date", "train_max_target_end_date"):
            pred[col] = pd.to_datetime(pred[col])
        if not (pred.train_max_target_end_date < pred.decision_date).all():
            raise AssertionError("H6 P3 train-label leakage detected")
        pred = pred.sort_values(["model", "instrument_id", "horizon", "target_type", "decision_date"])
    print(f"[H6-P3] Completed {completed}/{tasks} folds, {len(pred)} prediction rows "
          f"in {(time.perf_counter()-started)/60:.1f}m", flush=True)
    return pred, fold_df, audit_df
