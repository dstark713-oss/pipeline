# scripts/experiments/stock_picking/model_training.py
from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import average_precision_score, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURE_FAMILIES = {
    "past_returns": (
        "feature_ret_block_0_5_rank", "feature_ret_block_5_20_rank",
        "feature_ret_block_20_60_rank", "feature_ret_block_60_120_rank",
        "feature_ret_block_120_240_rank",
    ),
    "cross_security": (
        "feature_beta_120_rank", "feature_residual_0_20_rank",
        "feature_residual_20_240_rank",
    ),
    "risk_control": ("feature_sigma_60_rank",),
    "pit_liquidity": ("feature_pit_liquidity_rank",),
}
TARGETS = {
    "A": ("target_relative_return", "regression"),
    "B": ("target_future_percentile", "regression"),
    "C": ("target_future_top20", "classification"),
}
SEED = 20261204


def feature_specifications():
    """Family-only tests are deliberately ordered before combined-pool tests."""
    specs = []
    family_names = tuple(FEATURE_FAMILIES)
    for family, columns in FEATURE_FAMILIES.items():
        specs.append({
            "feature_spec": f"family_only__{family}", "spec_type": "family_only",
            "families": (family,), "features": columns,
            "algorithms": ("ridge", "hist_gradient_boosting"),
        })
    all_features = tuple(c for cols in FEATURE_FAMILIES.values() for c in cols)
    specs.append({
        "feature_spec": "combined_all", "spec_type": "combined",
        "families": family_names, "features": all_features,
        "algorithms": ("ridge", "hist_gradient_boosting"),
    })
    for excluded in family_names:
        included = tuple(name for name in family_names if name != excluded)
        specs.append({
            "feature_spec": f"ablation_without__{excluded}", "spec_type": "family_ablation",
            "families": included, "excluded_family": excluded,
            "features": tuple(c for name in included for c in FEATURE_FAMILIES[name]),
            "algorithms": ("ridge", "hist_gradient_boosting"),
        })
    for left, right in combinations(family_names, 2):
        specs.append({
            "feature_spec": f"interaction__{left}__{right}",
            "spec_type": "two_family_interaction", "families": (left, right),
            "features": FEATURE_FAMILIES[left] + FEATURE_FAMILIES[right],
            "algorithms": ("hist_gradient_boosting",),
        })
    return specs


def _make_model(algorithm: str, task_kind: str):
    if algorithm == "ridge":
        if task_kind == "classification":
            return make_pipeline(
                StandardScaler(),
                LogisticRegression(C=0.1, max_iter=500, solver="lbfgs", random_state=SEED),
            )
        return make_pipeline(StandardScaler(), Ridge(alpha=1000.0))
    if algorithm == "hist_gradient_boosting":
        common = dict(
            learning_rate=0.05, max_iter=100, max_leaf_nodes=15,
            min_samples_leaf=30, l2_regularization=1.0, random_state=SEED,
        )
        return (
            HistGradientBoostingClassifier(**common)
            if task_kind == "classification"
            else HistGradientBoostingRegressor(**common)
        )
    raise ValueError(f"Unknown algorithm: {algorithm}")


def _predict(model, task_kind: str, x_test):
    if task_kind == "classification":
        probabilities = model.predict_proba(x_test)
        classes = list(model.classes_)
        return probabilities[:, classes.index(1)] if 1 in classes else np.zeros(len(x_test))
    return np.asarray(model.predict(x_test), dtype="float64")


def _daily_metric_record(date, y_true, prediction, task_kind):
    y = np.asarray(y_true, dtype="float64")
    pred = np.asarray(prediction, dtype="float64")
    valid = np.isfinite(y) & np.isfinite(pred)
    y, pred = y[valid], pred[valid]
    if len(y) < 5:
        return None
    record = {
        "formation_date": pd.Timestamp(date), "n_test": int(len(y)),
        "target_mean": float(np.mean(y)),
        "spearman": float(pd.Series(y).corr(pd.Series(pred), method="spearman"))
        if np.unique(pred).size > 1 and np.unique(y).size > 1 else np.nan,
    }
    top_n = min(10, len(y))
    top_idx = np.argsort(-pred, kind="mergesort")[:top_n]
    record["top10_mean_target"] = float(np.mean(y[top_idx]))
    record["top10_lift_over_cohort"] = record["top10_mean_target"] - record["target_mean"]
    if task_kind == "classification":
        y_binary = y.astype("int64")
        clipped = np.clip(pred, 1e-6, 1.0 - 1e-6)
        record["top10_precision"] = float(np.mean(y_binary[top_idx]))
        record["average_precision"] = (
            float(average_precision_score(y_binary, clipped)) if y_binary.sum() else np.nan
        )
        record["roc_auc"] = (
            float(roc_auc_score(y_binary, clipped)) if np.unique(y_binary).size == 2 else np.nan
        )
        record["log_loss"] = float(log_loss(y_binary, clipped, labels=[0, 1]))
    else:
        record.update(top10_precision=np.nan, average_precision=np.nan,
                      roc_auc=np.nan, log_loss=np.nan)
    return record


def _build_model_frame(features, targets, manifest):
    feature_columns = [c for cols in FEATURE_FAMILIES.values() for c in cols]
    reference_column = "reference_rs_240_60_rank"
    missing = set(["formation_date", "secid", *feature_columns, reference_column]) - set(features.columns)
    if missing:
        raise ValueError(f"Feature artifact missing columns: {sorted(missing)}")
    target_columns = [
        "formation_date", "secid", "horizon", "target_relative_return",
        "target_future_percentile", "target_future_top20",
    ]
    missing_targets = set(target_columns) - set(targets.columns)
    if missing_targets:
        raise ValueError(f"Target artifact missing columns: {sorted(missing_targets)}")
    if {"session_index", "session_date", "block"} - set(manifest.columns):
        raise ValueError("Temporal manifest requires session_index, session_date and block.")

    f = features[["formation_date", "secid", *feature_columns, reference_column]].copy()
    t = targets[target_columns].copy()
    for part in (f, t):
        part["formation_date"] = pd.to_datetime(part["formation_date"])
        part["secid"] = part["secid"].astype(str).str.upper()
    if f.duplicated(["formation_date", "secid"]).any():
        raise ValueError("Feature artifact contains duplicate formation-date/security keys.")
    if t.duplicated(["formation_date", "secid", "horizon"]).any():
        raise ValueError("Target artifact contains duplicate formation-date/security/horizon keys.")

    m = manifest[["session_index", "session_date", "block"]].copy()
    m["session_date"] = pd.to_datetime(m["session_date"])
    if m["session_date"].duplicated().any():
        raise ValueError("Temporal manifest contains duplicate session dates.")
    date_map = m.set_index("session_date")["session_index"]
    block_map = m.set_index("session_date")["block"]
    merged = t.merge(f, on=["formation_date", "secid"], how="inner", validate="many_to_one")
    merged["session_index"] = merged["formation_date"].map(date_map)
    merged["block"] = merged["formation_date"].map(block_map)
    if merged["session_index"].isna().any() or merged["block"].isna().any():
        raise ValueError("Some feature/target dates are absent from temporal manifest.")
    merged["session_index"] = merged["session_index"].astype("int64")
    merged[feature_columns + [reference_column]] = merged[feature_columns + [reference_column]].replace(
        [np.inf, -np.inf], np.nan
    )
    # A common complete-case cohort also keeps the external RS reference matched.
    merged = merged.dropna(subset=feature_columns + [reference_column]).copy()
    return merged, feature_columns


def run_model_experiment(features, targets, manifest, fold_windows, progress=True):
    """Run family-only, combined, ablation and bounded nonlinear pair tests."""
    frame, _ = _build_model_frame(features, targets, manifest)
    specs = feature_specifications()
    metric_rows, prediction_frames = [], []
    windows = fold_windows.copy()
    required = {
        "fold_id", "fold_type", "horizon", "train_end_index_exclusive",
        "test_start_index", "test_end_index_exclusive",
    }
    if required - set(windows.columns):
        raise ValueError(f"Fold windows missing columns: {sorted(required - set(windows.columns))}")

    task_counter = 0
    for window in windows.sort_values(["fold_id", "horizon"]).itertuples(index=False):
        horizon = int(window.horizon)
        for target_code, (target_column, task_kind) in TARGETS.items():
            task_counter += 1
            if progress:
                print(
                    f"[{task_counter}] fold={window.fold_id} horizon={horizon} target={target_code}",
                    flush=True,
                )
            data = frame[frame["horizon"].eq(horizon)].dropna(subset=[target_column])
            train_end = int(window.train_end_index_exclusive)
            test_start, test_end = int(window.test_start_index), int(window.test_end_index_exclusive)
            if train_end > test_start:
                raise ValueError("Training labels are not fully matured before test formation dates.")
            train = data[data["session_index"] < train_end]
            test = data[data["session_index"].ge(test_start) & data["session_index"].lt(test_end)]
            if len(train) < 100 or test.empty:
                continue
            if task_kind == "classification" and train[target_column].nunique() < 2:
                continue

            # No-skill constant baseline and frozen RS score are references, not ML inputs.
            train_mean = float(train[target_column].mean())
            for date, group in test.groupby("formation_date", sort=True):
                y_date = group[target_column].to_numpy(dtype="float64")
                constant = np.full(len(group), train_mean, dtype="float64")
                base_metrics = _daily_metric_record(date, y_date, constant, task_kind)
                if base_metrics is not None:
                    base_metrics["spearman"] = np.nan
                    base_metrics["top10_mean_target"] = float(np.mean(y_date))
                    base_metrics["top10_lift_over_cohort"] = 0.0
                    if task_kind == "classification":
                        base_metrics["top10_precision"] = float(np.mean(y_date))
                    metric_rows.append({
                        "fold_id": window.fold_id, "fold_type": window.fold_type,
                        "block": str(group["block"].iloc[0]), "horizon": horizon,
                        "target": target_code, "target_column": target_column,
                        "task_kind": task_kind, "algorithm": "constant_baseline",
                        "feature_spec": "constant_baseline", "spec_type": "baseline",
                        "families": "", "excluded_family": "", "feature_count": 0,
                        "n_train": len(train), **base_metrics,
                    })

                rs_scores = group["reference_rs_240_60_rank"].to_numpy(dtype="float64")
                rs_metrics = _daily_metric_record(date, y_date, rs_scores, "regression")
                if rs_metrics is not None and task_kind == "classification":
                    y_binary = y_date.astype("int64")
                    rs_metrics["top10_precision"] = float(np.mean(
                        y_binary[np.argsort(-rs_scores, kind="mergesort")[:min(10, len(y_binary))]]
                    ))
                    rs_metrics["average_precision"] = (
                        float(average_precision_score(y_binary, rs_scores))
                        if y_binary.sum() else np.nan
                    )
                    rs_metrics["roc_auc"] = (
                        float(roc_auc_score(y_binary, rs_scores))
                        if np.unique(y_binary).size == 2 else np.nan
                    )
                    rs_metrics["log_loss"] = np.nan
                if rs_metrics is not None:
                    metric_rows.append({
                        "fold_id": window.fold_id, "fold_type": window.fold_type,
                        "block": str(group["block"].iloc[0]), "horizon": horizon,
                        "target": target_code, "target_column": target_column,
                        "task_kind": task_kind, "algorithm": "external_reference",
                        "feature_spec": "frozen_rs_240_60", "spec_type": "external_baseline",
                        "families": "", "excluded_family": "", "feature_count": 0,
                        "n_train": len(train), **rs_metrics,
                    })

            for spec_number, spec in enumerate(specs, start=1):
                if progress:
                    print(
                        f"  spec {spec_number}/{len(specs)}: {spec['feature_spec']}",
                        flush=True,
                    )
                x_cols = list(spec["features"])
                x_train = train[x_cols].to_numpy(dtype="float64")
                x_test = test[x_cols].to_numpy(dtype="float64")
                y_train = train[target_column].to_numpy(dtype="float64")
                y_test = test[target_column].to_numpy(dtype="float64")
                for algorithm in spec["algorithms"]:
                    model = _make_model(algorithm, task_kind)
                    model.fit(
                        x_train,
                        y_train.astype("int64") if task_kind == "classification" else y_train,
                    )
                    predictions = _predict(model, task_kind, x_test)
                    test_work = test[["formation_date", "secid", "block"]].copy()
                    test_work["_y"] = y_test
                    test_work["_prediction"] = predictions
                    for date, group in test_work.groupby("formation_date", sort=True):
                        metrics = _daily_metric_record(
                            date, group["_y"].to_numpy(), group["_prediction"].to_numpy(), task_kind
                        )
                        if metrics is None:
                            continue
                        metric_rows.append({
                            "fold_id": window.fold_id, "fold_type": window.fold_type,
                            "block": str(group["block"].iloc[0]), "horizon": horizon,
                            "target": target_code, "target_column": target_column,
                            "task_kind": task_kind, "algorithm": algorithm,
                            "feature_spec": spec["feature_spec"], "spec_type": spec["spec_type"],
                            "families": "|".join(spec["families"]),
                            "excluded_family": spec.get("excluded_family", ""),
                            "feature_count": len(x_cols), "n_train": len(train), **metrics,
                        })
                    if spec["feature_spec"] == "combined_all":
                        pred_frame = test[["formation_date", "secid"]].copy()
                        pred_frame["horizon"] = horizon
                        pred_frame["target"] = target_code
                        pred_frame["fold_id"] = window.fold_id
                        pred_frame["fold_type"] = window.fold_type
                        pred_frame["algorithm"] = algorithm
                        pred_frame["target_value"] = y_test
                        pred_frame["prediction"] = predictions
                        prediction_frames.append(pred_frame)

    metrics_frame = pd.DataFrame(metric_rows)
    predictions_frame = (
        pd.concat(prediction_frames, ignore_index=True)
        if prediction_frames else pd.DataFrame()
    )
    if metrics_frame.empty:
        raise ValueError("No model metrics were produced; inspect target coverage and fold windows.")
    return metrics_frame, predictions_frame


def summarize_model_metrics(daily_metrics):
    metrics = [
        "spearman", "top10_mean_target", "top10_lift_over_cohort",
        "top10_precision", "average_precision", "roc_auc", "log_loss",
    ]
    keys = [
        "fold_id", "fold_type", "block", "horizon", "target", "algorithm",
        "feature_spec", "spec_type", "families", "excluded_family", "feature_count",
    ]
    present = [name for name in metrics if name in daily_metrics.columns]
    return (
        daily_metrics.groupby(keys, dropna=False, sort=False)
        .agg(
            dates=("formation_date", "nunique"),
            mean_n_test=("n_test", "mean"),
            **{f"mean_{name}": (name, "mean") for name in present},
            **{f"median_{name}": (name, "median") for name in present},
        )
        .reset_index()
        .sort_values(["fold_id", "horizon", "target", "algorithm", "spec_type", "feature_spec"])
        .reset_index(drop=True)
    )
