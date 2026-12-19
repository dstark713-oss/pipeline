from __future__ import annotations

import warnings
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

from .availability import select_fold_features
from .data import SEED
from .features import materialize_fold_interactions

PARAMETER_GRID = (
    {"config_id": "A", "C": 0.1, "l1_ratio": 0.5},
    {"config_id": "B", "C": 1.0, "l1_ratio": 0.5},
    {"config_id": "C", "C": 10.0, "l1_ratio": 0.5},
    {"config_id": "D", "C": 1.0, "l1_ratio": 0.1},
    {"config_id": "E", "C": 1.0, "l1_ratio": 0.9},
)
ANCHOR = PARAMETER_GRID[1]
MIN_INNER_TRAIN_ROWS = 252
MAX_ITER = 2500
TOL = 1e-3


@dataclass(frozen=True)
class Scaler:
    center: np.ndarray
    scale: np.ndarray


def fit_robust_scaler(x: np.ndarray) -> Scaler:
    center = np.median(x, axis=0)
    q25, q75 = np.quantile(x, [0.25, 0.75], axis=0)
    scale = q75 - q25
    fallback = np.std(x, axis=0, ddof=1) if len(x) > 1 else np.ones(x.shape[1])
    scale = np.where(scale > 1e-12, scale, fallback)
    scale = np.where(np.isfinite(scale) & (scale > 1e-12), scale, 1.0)
    return Scaler(center=center, scale=scale)


def transform(x: np.ndarray, scaler: Scaler) -> np.ndarray:
    return (np.asarray(x, dtype=float) - scaler.center) / scaler.scale


def make_labels(
    returns: np.ndarray, target_type: str, cutoffs: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray | None]:
    values = np.asarray(returns, dtype=float)
    if target_type == "binary":
        return (values > 0.0).astype(int), None
    if target_type != "quintile":
        raise ValueError(f"Unknown target_type: {target_type}")
    if cutoffs is None:
        cutoffs = np.quantile(values, [0.2, 0.4, 0.6, 0.8])
    return np.searchsorted(cutoffs, values, side="right").astype(int), np.asarray(cutoffs)


def _new_model(params: dict) -> LogisticRegression:
    return LogisticRegression(
        penalty="elasticnet",
        solver="saga",
        C=float(params["C"]),
        l1_ratio=float(params["l1_ratio"]),
        class_weight=None,
        random_state=SEED,
        max_iter=MAX_ITER,
        tol=TOL,
    )


def _fit_predict_scaled(
    xtr: np.ndarray,
    y_train: np.ndarray,
    xte: np.ndarray,
    params: dict,
    n_classes: int,
) -> tuple[np.ndarray, int]:
    if len(np.unique(y_train)) < 2:
        raise ValueError("TRAINING_HAS_FEWER_THAN_TWO_CLASSES")
    model = _new_model(params)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        model.fit(xtr, y_train)
    convergence_count = sum(
        issubclass(w.category, ConvergenceWarning) for w in caught
    )
    raw = model.predict_proba(xte)
    aligned = np.zeros((len(xte), n_classes), dtype=float)
    for col, class_id in enumerate(model.classes_):
        aligned[:, int(class_id)] = raw[:, col]
    row_sum = aligned.sum(axis=1, keepdims=True)
    aligned = np.divide(
        aligned, row_sum,
        out=np.full_like(aligned, 1.0 / n_classes),
        where=row_sum > 0,
    )
    return aligned, convergence_count


def fit_predict(
    x_train: np.ndarray,
    y_train: np.ndarray,
    x_test: np.ndarray,
    params: dict,
    n_classes: int,
) -> tuple[np.ndarray, int]:
    scaler = fit_robust_scaler(x_train)
    return _fit_predict_scaled(
        transform(x_train, scaler), y_train, transform(x_test, scaler),
        params, n_classes,
    )


def _inner_splits(train: pd.DataFrame, horizon: int) -> list[tuple[np.ndarray, np.ndarray]]:
    months = np.asarray(sorted(train["decision_date"].dt.to_period("M").unique()))
    month_values = train.decision_date.dt.to_period("M")
    month_counts = train.groupby(month_values).size().reindex(months).to_numpy()
    initial_month_count = int(
        np.searchsorted(np.cumsum(month_counts), MIN_INNER_TRAIN_ROWS, side="left") + 1
    )
    # Reserve enough earliest months to reach 252 rows, then split the remainder
    # into three chronological validation blocks.
    if len(months) - initial_month_count < 3:
        return []
    validation_chunks = np.array_split(months[initial_month_count:], 3)
    if any(len(chunk) == 0 for chunk in validation_chunks):
        return []
    splits = []
    end_col = f"target_end_close_date_h{horizon}"
    for validation_months in validation_chunks:
        validation_start = train.loc[
            month_values.isin(validation_months), "decision_date"
        ].min()
        train_mask = (
            train.decision_date.lt(validation_start)
            & train[end_col].lt(validation_start)
        ).to_numpy()
        validation_mask = month_values.isin(validation_months).to_numpy()
        if int(train_mask.sum()) < MIN_INNER_TRAIN_ROWS or not validation_mask.any():
            return []
        splits.append((train_mask, validation_mask))
    return splits


def select_hyperparameters(
    train: pd.DataFrame,
    feature_columns: list[str],
    horizon: int,
    target_type: str,
    progress_callback: Callable[[int, int, str], None] | None = None,
) -> tuple[dict, dict]:
    """Three purged chronological validation splits; no OOS rows are accessed."""
    splits = _inner_splits(train, horizon)
    if len(splits) != 3:
        return dict(ANCHOR), {
            "tuning_status": "ANCHOR_NO_THREE_VALID_INNER_SPLITS",
            "inner_splits": len(splits),
            "inner_log_loss": np.nan,
            "inner_convergence_warnings": 0,
        }

    prepared = []
    for train_mask, validation_mask in splits:
        inner_train = train.loc[train_mask].copy()
        inner_val = train.loc[validation_mask].copy()
        end_col = f"target_end_close_date_h{horizon}"
        target_col = f"future_return_h{horizon}"
        validation_start = inner_val.decision_date.min()
        inner_train = inner_train.loc[inner_train[end_col].lt(validation_start)]
        inner_train, inner_val, _ = materialize_fold_interactions(
            inner_train, inner_val, feature_columns
        )
        # Define quintile cutoffs on all eligible inner-training labels, before
        # feature-availability filtering, so the target scale is not feature-selected.
        inner_train_all_returns = inner_train[target_col].to_numpy(dtype=float)
        _, inner_cutoffs = make_labels(inner_train_all_returns, target_type)
        availability = select_fold_features(inner_train, feature_columns)
        if not availability.available:
            return dict(ANCHOR), {
                "tuning_status": "ANCHOR_INNER_AVAILABILITY_GATE",
                "inner_splits": len(splits),
                "inner_log_loss": np.nan,
                "inner_convergence_warnings": 0,
            }
        inner_train = inner_train.loc[availability.train_mask].copy()
        retained = list(availability.retained_features)
        val_x = inner_val.loc[:, retained].to_numpy(dtype=float)
        val_mask = np.isfinite(val_x).all(axis=1)
        inner_val = inner_val.loc[val_mask].copy()
        val_x = val_x[val_mask]
        if len(inner_val) == 0:
            return dict(ANCHOR), {
                "tuning_status": "ANCHOR_EMPTY_INNER_VALIDATION",
                "inner_splits": len(splits),
                "inner_log_loss": np.nan,
                "inner_convergence_warnings": 0,
            }
        y_train_raw = inner_train[target_col].to_numpy(dtype=float)
        y_val_raw = inner_val[target_col].to_numpy(dtype=float)
        y_train, _ = make_labels(y_train_raw, target_type, inner_cutoffs)
        y_val, _ = make_labels(y_val_raw, target_type, inner_cutoffs)
        raw_x_train = inner_train.loc[:, retained].to_numpy(dtype=float)
        # Scaling is independent of Elastic Net hyperparameters. Fit it once per
        # inner split, not once for each of the five configurations.
        scaler = fit_robust_scaler(raw_x_train)
        prepared.append((
            transform(raw_x_train, scaler),
            y_train,
            transform(val_x, scaler),
            y_val,
            len(np.unique(y_train)),
        ))

    n_classes = 2 if target_type == "binary" else 5
    scores = []
    split_losses_by_config = []
    warning_totals = []
    total_fits = len(PARAMETER_GRID) * len(prepared)
    completed_fits = 0
    for params in PARAMETER_GRID:
        losses = []
        warnings_total = 0
        valid = True
        for xtr, ytr, xval, yval, n_unique in prepared:
            if n_unique < 2:
                valid = False
                break
            try:
                probs, warning_count = _fit_predict_scaled(
                    xtr, ytr, xval, params, n_classes
                )
                warnings_total += warning_count
            except (ValueError, FloatingPointError):
                valid = False
                break
            p = np.clip(probs[np.arange(len(yval)), yval], 1e-12, 1.0)
            losses.append(float(-np.mean(np.log(p))))
            completed_fits += 1
            if progress_callback is not None:
                progress_callback(completed_fits, total_fits, params["config_id"])
        scores.append(float(np.mean(losses)) if valid and len(losses) == 3 else np.inf)
        split_losses_by_config.append(losses if valid and len(losses) == 3 else [])
        warning_totals.append(warnings_total)

    best_score = min(scores)
    if not np.isfinite(best_score):
        return dict(ANCHOR), {
            "tuning_status": "ANCHOR_ALL_CONFIGS_FAILED",
            "inner_splits": 3,
            "inner_log_loss": np.nan,
            "inner_convergence_warnings": int(sum(warning_totals)),
        }
    best_idx = int(np.argmin(scores))
    best_split_losses = np.asarray(split_losses_by_config[best_idx], dtype=float)
    best_standard_error = float(
        np.std(best_split_losses, ddof=1) / np.sqrt(len(best_split_losses))
    )
    anchor_within_one_se = scores[1] <= best_score + best_standard_error
    if anchor_within_one_se:
        selected_idx = 1
        status = "TUNED_ANCHOR_WITHIN_ONE_SE" if best_idx != 1 else "TUNED_ANCHOR_BEST"
    else:
        selected_idx = best_idx
        status = "TUNED_ALTERNATIVE_CLEARLY_BETTER"
    return dict(PARAMETER_GRID[selected_idx]), {
        "tuning_status": status,
        "inner_splits": 3,
        "inner_log_loss": float(scores[selected_idx]),
        "inner_convergence_warnings": int(warning_totals[selected_idx]),
        "inner_standard_error_best": best_standard_error,
        "inner_anchor_within_one_se": bool(anchor_within_one_se),
        "inner_scores": {p["config_id"]: float(s) for p, s in zip(PARAMETER_GRID, scores)},
    }


def climatology_probabilities(y_train: np.ndarray, n_classes: int) -> np.ndarray:
    counts = np.bincount(np.asarray(y_train, dtype=int), minlength=n_classes).astype(float)
    if counts.sum() == 0:
        return np.full(n_classes, 1.0 / n_classes)
    return counts / counts.sum()
